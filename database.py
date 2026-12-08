"""
UserControl - Capa de acceso a datos (SQLite).

Versión 2.0
Responsable de integración en el repositorio: Oscar (rama feature/backend).

Novedades de la versión 2.0:
  * Roles y permisos (tablas roles, permisos y rol_permisos).
  * Estado de la cuenta (activo / inactivo) y último acceso.
  * Correo único sin distinguir mayúsculas (corrige BUG-001).
  * Edición, eliminación y búsqueda de usuarios.
  * Migración automática de bases de datos creadas con la versión 1.0.
"""

import argparse
import os
import sqlite3
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.environ.get("USERCONTROL_DB") or os.path.join(BASE_DIR, "usercontrol.db")

FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"

ROL_ADMIN = "Administrador"
ROL_SUPERVISOR = "Supervisor"
ROL_CONSULTOR = "Consultor"
ROL_POR_DEFECTO = ROL_CONSULTOR

# Catálogo de permisos del sistema: (código, descripción).
PERMISOS = [
    ("usuarios.ver", "Consultar y buscar usuarios"),
    ("usuarios.crear", "Registrar usuarios"),
    ("usuarios.editar", "Editar datos de usuarios"),
    ("usuarios.eliminar", "Eliminar usuarios"),
    ("usuarios.estado", "Activar y desactivar usuarios"),
    ("roles.gestionar", "Gestionar roles, permisos y asignación de roles"),
]
CODIGOS_PERMISOS = [codigo for codigo, _ in PERMISOS]

# Roles iniciales: (nombre, descripción, es_sistema, permisos).
ROLES_INICIALES = [
    (ROL_ADMIN, "Control total del sistema.", 1, CODIGOS_PERMISOS),
    (
        ROL_SUPERVISOR,
        "Gestiona usuarios sin poder eliminarlos ni cambiar roles.",
        0,
        ["usuarios.ver", "usuarios.crear", "usuarios.editar", "usuarios.estado"],
    ),
    (ROL_CONSULTOR, "Solo puede consultar información.", 0, ["usuarios.ver"]),
]

ESQUEMA = """
CREATE TABLE IF NOT EXISTS roles (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL UNIQUE,
    descripcion  TEXT,
    es_sistema   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS permisos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo       TEXT    NOT NULL UNIQUE,
    descripcion  TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS rol_permisos (
    rol_id      INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permiso_id  INTEGER NOT NULL REFERENCES permisos(id) ON DELETE CASCADE,
    PRIMARY KEY (rol_id, permiso_id)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre               TEXT    NOT NULL,
    correo               TEXT    NOT NULL,
    telefono             TEXT,
    password_hash        TEXT    NOT NULL,
    fecha_registro       TEXT    NOT NULL,
    rol_id               INTEGER REFERENCES roles(id),
    activo               INTEGER NOT NULL DEFAULT 1,
    ultimo_acceso        TEXT,
    fecha_actualizacion  TEXT
);
"""

# Columnas agregadas en la v2.0 (para migrar bases de datos de la v1.0).
COLUMNAS_V2 = [
    ("rol_id", "INTEGER REFERENCES roles(id)"),
    ("activo", "INTEGER NOT NULL DEFAULT 1"),
    ("ultimo_acceso", "TEXT"),
    ("fecha_actualizacion", "TEXT"),
]

INDICE_CORREO_UNICO = "idx_usuarios_correo_unico"

COLUMNAS_USUARIO = (
    "u.id, u.nombre, u.correo, u.telefono, u.password_hash, u.fecha_registro, "
    "u.rol_id, u.activo, u.ultimo_acceso, u.fecha_actualizacion, r.nombre AS rol"
)


def ahora():
    return datetime.now().strftime(FORMATO_FECHA)


def normalizar_correo(correo):
    """Los correos se guardan sin espacios y en minúsculas."""
    return (correo or "").strip().lower()


def get_connection(db_path=None):
    """Abre una conexión SQLite con claves foráneas activas y filas por nombre."""
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ----------------------------------------------------------------------
# Inicialización y migración
# ----------------------------------------------------------------------
def init_db(db_path=None):
    """Crea o actualiza el esquema. Es seguro ejecutarla varias veces."""
    ruta = db_path or DEFAULT_DB_PATH
    os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
    with get_connection(ruta) as conn:
        conn.executescript(ESQUEMA)
        _migrar_columnas(conn)
        _sembrar_roles_y_permisos(conn)
        rol_defecto = conn.execute(
            "SELECT id FROM roles WHERE nombre = ?", (ROL_POR_DEFECTO,)
        ).fetchone()["id"]
        conn.execute("UPDATE usuarios SET rol_id = ? WHERE rol_id IS NULL", (rol_defecto,))
        conn.execute("UPDATE usuarios SET activo = 1 WHERE activo IS NULL")
        _crear_indice_correo_unico(conn)
    return ruta


def _migrar_columnas(conn):
    existentes = {fila["name"] for fila in conn.execute("PRAGMA table_info(usuarios)")}
    for nombre, definicion in COLUMNAS_V2:
        if nombre not in existentes:
            conn.execute(f"ALTER TABLE usuarios ADD COLUMN {nombre} {definicion}")


def _sembrar_roles_y_permisos(conn):
    for codigo, descripcion in PERMISOS:
        conn.execute(
            "INSERT OR IGNORE INTO permisos (codigo, descripcion) VALUES (?, ?)", (codigo, descripcion)
        )
    for nombre, descripcion, es_sistema, permisos in ROLES_INICIALES:
        existe = conn.execute("SELECT id FROM roles WHERE nombre = ?", (nombre,)).fetchone()
        if existe:
            continue
        rol_id = conn.execute(
            "INSERT INTO roles (nombre, descripcion, es_sistema) VALUES (?, ?, ?)",
            (nombre, descripcion, es_sistema),
        ).lastrowid
        _asignar_permisos(conn, rol_id, permisos)
    # El rol de sistema (Administrador) conserva siempre todos los permisos.
    for fila in conn.execute("SELECT id FROM roles WHERE es_sistema = 1").fetchall():
        _asignar_permisos(conn, fila["id"], CODIGOS_PERMISOS)


def _asignar_permisos(conn, rol_id, codigos):
    conn.execute("DELETE FROM rol_permisos WHERE rol_id = ?", (rol_id,))
    for codigo in codigos:
        conn.execute(
            "INSERT OR IGNORE INTO rol_permisos (rol_id, permiso_id) "
            "SELECT ?, id FROM permisos WHERE codigo = ?",
            (rol_id, codigo),
        )


def _crear_indice_correo_unico(conn):
    """
    Corrige BUG-001 a nivel de base de datos. Si una base de la v1.0 contiene
    correos duplicados, el índice no puede crearse: se conservan los datos,
    la aplicación sigue impidiendo nuevos duplicados y el dashboard avisa al
    administrador para que los corrija.
    """
    conn.execute(
        "UPDATE usuarios SET correo = lower(trim(correo)) WHERE correo <> lower(trim(correo)) "
        "AND NOT EXISTS (SELECT 1 FROM usuarios u2 WHERE u2.id <> usuarios.id "
        "AND lower(trim(u2.correo)) = lower(trim(usuarios.correo)))"
    )
    if not _correos_duplicados(conn):
        conn.execute(
            f"CREATE UNIQUE INDEX IF NOT EXISTS {INDICE_CORREO_UNICO} ON usuarios (lower(correo))"
        )


def _correos_duplicados(conn):
    filas = conn.execute(
        "SELECT lower(trim(correo)) AS correo, COUNT(*) AS cantidad FROM usuarios "
        "GROUP BY lower(trim(correo)) HAVING COUNT(*) > 1 ORDER BY correo"
    ).fetchall()
    return [dict(f) for f in filas]


def correos_duplicados(db_path=None):
    """Correos repetidos heredados de la v1.0 (BUG-001)."""
    with get_connection(db_path) as conn:
        return _correos_duplicados(conn)


def indice_correo_unico_activo(db_path=None):
    with get_connection(db_path) as conn:
        return (
            conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'index' AND name = ?", (INDICE_CORREO_UNICO,)
            ).fetchone()
            is not None
        )


# ----------------------------------------------------------------------
# Usuarios
# ----------------------------------------------------------------------
def crear_usuario(nombre, correo, password_hash, telefono=None, rol_id=None, activo=True, db_path=None):
    """Inserta un usuario y devuelve su identificador."""
    with get_connection(db_path) as conn:
        if rol_id is None:
            rol_id = conn.execute(
                "SELECT id FROM roles WHERE nombre = ?", (ROL_POR_DEFECTO,)
            ).fetchone()["id"]
        cursor = conn.execute(
            "INSERT INTO usuarios (nombre, correo, telefono, password_hash, fecha_registro, rol_id, activo) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (nombre, normalizar_correo(correo), telefono or None, password_hash, ahora(), rol_id, 1 if activo else 0),
        )
        return cursor.lastrowid


def obtener_usuarios(db_path=None, limite=None, busqueda=None, rol_id=None, estado=None):
    """
    Lista usuarios del más reciente al más antiguo.

    busqueda: texto a buscar en nombre, correo o teléfono.
    rol_id:   filtra por rol.
    estado:   "activos" o "inactivos".
    """
    condiciones, parametros = [], []
    if busqueda:
        patron = f"%{busqueda.strip().lower()}%"
        condiciones.append(
            "(lower(u.nombre) LIKE ? OR lower(u.correo) LIKE ? OR lower(ifnull(u.telefono, '')) LIKE ?)"
        )
        parametros += [patron, patron, patron]
    if rol_id:
        condiciones.append("u.rol_id = ?")
        parametros.append(int(rol_id))
    if estado == "activos":
        condiciones.append("u.activo = 1")
    elif estado == "inactivos":
        condiciones.append("u.activo = 0")

    consulta = f"SELECT {COLUMNAS_USUARIO} FROM usuarios u LEFT JOIN roles r ON r.id = u.rol_id"
    if condiciones:
        consulta += " WHERE " + " AND ".join(condiciones)
    consulta += " ORDER BY u.id DESC"
    if limite is not None:
        consulta += " LIMIT ?"
        parametros.append(int(limite))

    with get_connection(db_path) as conn:
        return [dict(fila) for fila in conn.execute(consulta, parametros).fetchall()]


def obtener_usuario(usuario_id, db_path=None):
    with get_connection(db_path) as conn:
        fila = conn.execute(
            f"SELECT {COLUMNAS_USUARIO} FROM usuarios u LEFT JOIN roles r ON r.id = u.rol_id WHERE u.id = ?",
            (usuario_id,),
        ).fetchone()
        return dict(fila) if fila else None


def obtener_usuario_por_correo(correo, db_path=None):
    with get_connection(db_path) as conn:
        fila = conn.execute(
            f"SELECT {COLUMNAS_USUARIO} FROM usuarios u LEFT JOIN roles r ON r.id = u.rol_id "
            "WHERE lower(u.correo) = ? ORDER BY u.id LIMIT 1",
            (normalizar_correo(correo),),
        ).fetchone()
        return dict(fila) if fila else None


def existe_correo(correo, excluir_id=None, db_path=None):
    """True si el correo ya pertenece a otro usuario (sin distinguir mayúsculas)."""
    consulta = "SELECT 1 FROM usuarios WHERE lower(trim(correo)) = ?"
    parametros = [normalizar_correo(correo)]
    if excluir_id is not None:
        consulta += " AND id <> ?"
        parametros.append(int(excluir_id))
    with get_connection(db_path) as conn:
        return conn.execute(consulta, parametros).fetchone() is not None


def actualizar_usuario(usuario_id, nombre, correo, telefono=None, rol_id=None, password_hash=None, db_path=None):
    campos = ["nombre = ?", "correo = ?", "telefono = ?", "fecha_actualizacion = ?"]
    parametros = [nombre, normalizar_correo(correo), telefono or None, ahora()]
    if rol_id is not None:
        campos.append("rol_id = ?")
        parametros.append(int(rol_id))
    if password_hash:
        campos.append("password_hash = ?")
        parametros.append(password_hash)
    parametros.append(int(usuario_id))
    with get_connection(db_path) as conn:
        return conn.execute(f"UPDATE usuarios SET {', '.join(campos)} WHERE id = ?", parametros).rowcount


def eliminar_usuario(usuario_id, db_path=None):
    with get_connection(db_path) as conn:
        return conn.execute("DELETE FROM usuarios WHERE id = ?", (int(usuario_id),)).rowcount


def cambiar_estado(usuario_id, activo, db_path=None):
    with get_connection(db_path) as conn:
        return conn.execute(
            "UPDATE usuarios SET activo = ?, fecha_actualizacion = ? WHERE id = ?",
            (1 if activo else 0, ahora(), int(usuario_id)),
        ).rowcount


def registrar_acceso(usuario_id, db_path=None):
    with get_connection(db_path) as conn:
        conn.execute("UPDATE usuarios SET ultimo_acceso = ? WHERE id = ?", (ahora(), int(usuario_id)))


def contar_usuarios(db_path=None):
    with get_connection(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def contar_administradores_activos(db_path=None, excluir_id=None):
    consulta = (
        "SELECT COUNT(*) FROM usuarios u JOIN roles r ON r.id = u.rol_id "
        "WHERE r.nombre = ? AND u.activo = 1"
    )
    parametros = [ROL_ADMIN]
    if excluir_id is not None:
        consulta += " AND u.id <> ?"
        parametros.append(int(excluir_id))
    with get_connection(db_path) as conn:
        return conn.execute(consulta, parametros).fetchone()[0]


# ----------------------------------------------------------------------
# Roles y permisos
# ----------------------------------------------------------------------
def obtener_permisos(db_path=None):
    with get_connection(db_path) as conn:
        return [dict(f) for f in conn.execute("SELECT id, codigo, descripcion FROM permisos ORDER BY id")]


def permisos_de_rol(rol_id, db_path=None):
    if rol_id is None:
        return set()
    with get_connection(db_path) as conn:
        filas = conn.execute(
            "SELECT p.codigo FROM rol_permisos rp JOIN permisos p ON p.id = rp.permiso_id WHERE rp.rol_id = ?",
            (int(rol_id),),
        ).fetchall()
        return {f["codigo"] for f in filas}


def obtener_roles(db_path=None):
    """Roles con su cantidad de usuarios y su lista de permisos."""
    with get_connection(db_path) as conn:
        roles = [
            dict(f)
            for f in conn.execute(
                "SELECT r.id, r.nombre, r.descripcion, r.es_sistema, "
                "(SELECT COUNT(*) FROM usuarios u WHERE u.rol_id = r.id) AS usuarios "
                "FROM roles r ORDER BY r.es_sistema DESC, r.id"
            )
        ]
    for rol in roles:
        rol["permisos"] = sorted(permisos_de_rol(rol["id"], db_path))
    return roles


def obtener_rol(rol_id, db_path=None):
    with get_connection(db_path) as conn:
        fila = conn.execute(
            "SELECT id, nombre, descripcion, es_sistema FROM roles WHERE id = ?", (int(rol_id),)
        ).fetchone()
        return dict(fila) if fila else None


def obtener_rol_por_nombre(nombre, db_path=None):
    with get_connection(db_path) as conn:
        fila = conn.execute(
            "SELECT id, nombre, descripcion, es_sistema FROM roles WHERE lower(nombre) = lower(?)",
            (nombre.strip(),),
        ).fetchone()
        return dict(fila) if fila else None


def crear_rol(nombre, descripcion="", permisos=(), db_path=None):
    with get_connection(db_path) as conn:
        rol_id = conn.execute(
            "INSERT INTO roles (nombre, descripcion, es_sistema) VALUES (?, ?, 0)",
            (nombre.strip(), (descripcion or "").strip()),
        ).lastrowid
        _asignar_permisos(conn, rol_id, [p for p in permisos if p in CODIGOS_PERMISOS])
        return rol_id


def actualizar_permisos_rol(rol_id, codigos, db_path=None):
    """Reemplaza los permisos de un rol. Los roles de sistema no se modifican."""
    rol = obtener_rol(rol_id, db_path)
    if not rol or rol["es_sistema"]:
        return False
    with get_connection(db_path) as conn:
        _asignar_permisos(conn, rol_id, [c for c in codigos if c in CODIGOS_PERMISOS])
    return True


def eliminar_rol(rol_id, db_path=None):
    """Elimina un rol que no sea de sistema ni tenga usuarios asignados."""
    rol = obtener_rol(rol_id, db_path)
    if not rol or rol["es_sistema"]:
        return False
    with get_connection(db_path) as conn:
        if conn.execute("SELECT COUNT(*) FROM usuarios WHERE rol_id = ?", (int(rol_id),)).fetchone()[0]:
            return False
        conn.execute("DELETE FROM roles WHERE id = ?", (int(rol_id),))
    return True


# ----------------------------------------------------------------------
# Estadísticas del dashboard
# ----------------------------------------------------------------------
def obtener_estadisticas(db_path=None):
    hoy = datetime.now().date()
    inicio_semana = hoy - timedelta(days=6)

    with get_connection(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        activos = conn.execute("SELECT COUNT(*) FROM usuarios WHERE activo = 1").fetchone()[0]
        registrados_hoy = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE substr(fecha_registro, 1, 10) = ?", (hoy.isoformat(),)
        ).fetchone()[0]
        accesos_hoy = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE substr(ultimo_acceso, 1, 10) = ?", (hoy.isoformat(),)
        ).fetchone()[0]
        filas_semana = conn.execute(
            "SELECT substr(fecha_registro, 1, 10) AS dia, COUNT(*) AS cantidad FROM usuarios "
            "WHERE substr(fecha_registro, 1, 10) >= ? GROUP BY dia",
            (inicio_semana.isoformat(),),
        ).fetchall()
        con_telefono = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE telefono IS NOT NULL AND telefono <> ''"
        ).fetchone()[0]
        por_rol = [
            dict(f)
            for f in conn.execute(
                "SELECT r.nombre AS rol, COUNT(u.id) AS cantidad FROM roles r "
                "LEFT JOIN usuarios u ON u.rol_id = r.id GROUP BY r.id ORDER BY r.es_sistema DESC, r.id"
            )
        ]
        ultimos_accesos = [
            dict(f)
            for f in conn.execute(
                "SELECT u.id, u.nombre, u.correo, u.ultimo_acceso, r.nombre AS rol FROM usuarios u "
                "LEFT JOIN roles r ON r.id = u.rol_id WHERE u.ultimo_acceso IS NOT NULL "
                "ORDER BY u.ultimo_acceso DESC LIMIT 5"
            )
        ]

    por_dia = {fila["dia"]: fila["cantidad"] for fila in filas_semana}
    dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    actividad = []
    for i in range(7):
        dia = inicio_semana + timedelta(days=i)
        actividad.append(
            {"fecha": dia.isoformat(), "etiqueta": dias_semana[dia.weekday()], "cantidad": por_dia.get(dia.isoformat(), 0)}
        )
    maximo = max([d["cantidad"] for d in actividad] + [1])
    for d in actividad:
        d["porcentaje"] = round(d["cantidad"] * 100 / maximo)
    for r in por_rol:
        r["porcentaje"] = round(r["cantidad"] * 100 / total) if total else 0

    return {
        "total": total,
        "activos": activos,
        "inactivos": total - activos,
        "porcentaje_activos": round(activos * 100 / total) if total else 0,
        "registrados_hoy": registrados_hoy,
        "accesos_hoy": accesos_hoy,
        "ultimos_7_dias": sum(d["cantidad"] for d in actividad),
        "con_telefono": con_telefono,
        "actividad": actividad,
        "por_rol": por_rol,
        "ultimos_accesos": ultimos_accesos,
    }


# ----------------------------------------------------------------------
# Datos de demostración (100 % ficticios, dominio reservado example.com)
# ----------------------------------------------------------------------
USUARIOS_DEMO = [
    ("Administrador Demo (ficticio)", "admin@example.com", "809-555-0100", ROL_ADMIN, True, "Admin12345"),
    ("Ana Pérez (ficticio)", "ana.perez@example.com", "809-555-0101", ROL_SUPERVISOR, True, "Demo12345"),
    ("Carlos Gómez (ficticio)", "carlos.gomez@example.com", "809-555-0102", ROL_CONSULTOR, True, "Demo12345"),
    ("María Rodríguez (ficticio)", "maria.rodriguez@example.com", None, ROL_CONSULTOR, True, "Demo12345"),
    ("Luis Martínez (ficticio)", "luis.martinez@example.com", "829-555-0104", ROL_SUPERVISOR, False, "Demo12345"),
    ("Sofía Herrera (ficticio)", "sofia.herrera@example.com", "849-555-0105", ROL_CONSULTOR, True, "Demo12345"),
]


def cargar_datos_demo(db_path=None):
    """Inserta usuarios ficticios que aún no existan. Devuelve la cantidad insertada."""
    from werkzeug.security import generate_password_hash

    init_db(db_path)
    insertados = 0
    for nombre, correo, telefono, rol, activo, clave in USUARIOS_DEMO:
        if existe_correo(correo, db_path=db_path):
            continue
        crear_usuario(
            nombre,
            correo,
            generate_password_hash(clave),
            telefono=telefono,
            rol_id=obtener_rol_por_nombre(rol, db_path)["id"],
            activo=activo,
            db_path=db_path,
        )
        insertados += 1
    return insertados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Utilidades de base de datos de UserControl")
    parser.add_argument("--demo", action="store_true", help="Carga usuarios ficticios de ejemplo")
    parser.add_argument("--reset", action="store_true", help="Elimina la base de datos local y la recrea vacía")
    args = parser.parse_args()

    if args.reset and os.path.exists(DEFAULT_DB_PATH):
        os.remove(DEFAULT_DB_PATH)
        print("Base de datos local eliminada.")
    ruta = init_db()
    print(f"Base de datos lista en: {ruta}")
    if args.demo:
        print(f"Usuarios ficticios insertados: {cargar_datos_demo()}")
        print("Acceso de demostración: admin@example.com / Admin12345 (solo entorno local)")
    for dup in correos_duplicados():
        print(f"AVISO: correo duplicado heredado de la v1.0: {dup['correo']} ({dup['cantidad']} usuarios)")
