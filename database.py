"""
UserControl - Capa de acceso a datos (SQLite).

Versión 1.0
Responsable de integración en el repositorio: Oscar (rama feature/backend).

Este módulo encapsula todas las operaciones con la base de datos SQLite:
creación automática del esquema, inserción y consulta de usuarios y
cálculo de estadísticas para el dashboard.

NOTA ACADÉMICA (v1.0): la tabla `usuarios` NO define la columna `correo`
como UNIQUE. Esta omisión forma parte del error intencional BUG-001
(se permiten correos duplicados) y será corregida en la versión 2.0.
"""

import argparse
import os
import sqlite3
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "usercontrol.db")

FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT    NOT NULL,
    correo          TEXT    NOT NULL,          -- BUG-001 (intencional): sin restricción UNIQUE
    telefono        TEXT,
    password_hash   TEXT    NOT NULL,
    fecha_registro  TEXT    NOT NULL
);
"""


def get_connection(db_path=None):
    """Abre una conexión SQLite que devuelve filas accesibles por nombre."""
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    """Crea el archivo de base de datos y la tabla si todavía no existen."""
    ruta = db_path or DEFAULT_DB_PATH
    carpeta = os.path.dirname(os.path.abspath(ruta))
    os.makedirs(carpeta, exist_ok=True)
    with get_connection(ruta) as conn:
        conn.executescript(ESQUEMA)
    return ruta


def crear_usuario(nombre, correo, password_hash, telefono=None, db_path=None):
    """Inserta un usuario y devuelve su identificador."""
    fecha = datetime.now().strftime(FORMATO_FECHA)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "INSERT INTO usuarios (nombre, correo, telefono, password_hash, fecha_registro) "
            "VALUES (?, ?, ?, ?, ?)",
            (nombre, correo, telefono or None, password_hash, fecha),
        )
        return cursor.lastrowid


def obtener_usuarios(db_path=None, limite=None):
    """Devuelve la lista de usuarios, del más reciente al más antiguo."""
    consulta = (
        "SELECT id, nombre, correo, telefono, password_hash, fecha_registro "
        "FROM usuarios ORDER BY id DESC"
    )
    parametros = ()
    if limite is not None:
        consulta += " LIMIT ?"
        parametros = (int(limite),)
    with get_connection(db_path) as conn:
        return [dict(fila) for fila in conn.execute(consulta, parametros).fetchall()]


def obtener_usuario(usuario_id, db_path=None):
    """Devuelve un usuario por su id o None si no existe."""
    with get_connection(db_path) as conn:
        fila = conn.execute(
            "SELECT id, nombre, correo, telefono, password_hash, fecha_registro "
            "FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
        return dict(fila) if fila else None


def contar_usuarios(db_path=None):
    """Cantidad total de usuarios registrados."""
    with get_connection(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def obtener_estadisticas(db_path=None):
    """Calcula las métricas que se muestran en el dashboard."""
    hoy = datetime.now().date()
    inicio_semana = hoy - timedelta(days=6)

    with get_connection(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        registrados_hoy = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE substr(fecha_registro, 1, 10) = ?",
            (hoy.isoformat(),),
        ).fetchone()[0]
        filas_semana = conn.execute(
            "SELECT substr(fecha_registro, 1, 10) AS dia, COUNT(*) AS cantidad "
            "FROM usuarios WHERE substr(fecha_registro, 1, 10) >= ? GROUP BY dia",
            (inicio_semana.isoformat(),),
        ).fetchall()
        ultimo = conn.execute(
            "SELECT nombre, fecha_registro FROM usuarios ORDER BY id DESC LIMIT 1"
        ).fetchone()
        con_telefono = conn.execute(
            "SELECT COUNT(*) FROM usuarios WHERE telefono IS NOT NULL AND telefono <> ''"
        ).fetchone()[0]

    por_dia = {fila["dia"]: fila["cantidad"] for fila in filas_semana}
    dias_semana = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    actividad = []
    for i in range(7):
        dia = inicio_semana + timedelta(days=i)
        actividad.append(
            {
                "fecha": dia.isoformat(),
                "etiqueta": dias_semana[dia.weekday()],
                "cantidad": por_dia.get(dia.isoformat(), 0),
            }
        )
    maximo = max([d["cantidad"] for d in actividad] + [1])
    for d in actividad:
        d["porcentaje"] = round(d["cantidad"] * 100 / maximo)

    return {
        "total": total,
        "registrados_hoy": registrados_hoy,
        "ultimos_7_dias": sum(d["cantidad"] for d in actividad),
        "con_telefono": con_telefono,
        "ultimo_nombre": ultimo["nombre"] if ultimo else None,
        "ultima_fecha": ultimo["fecha_registro"] if ultimo else None,
        "actividad": actividad,
    }


# Datos 100 % ficticios para demostraciones locales (dominio reservado example.com).
USUARIOS_DEMO = [
    ("Ana Pérez (ficticio)", "ana.perez@example.com", "809-555-0101"),
    ("Carlos Gómez (ficticio)", "carlos.gomez@example.com", "809-555-0102"),
    ("María Rodríguez (ficticio)", "maria.rodriguez@example.com", None),
    ("Luis Martínez (ficticio)", "luis.martinez@example.com", "829-555-0104"),
    ("Sofía Herrera (ficticio)", "sofia.herrera@example.com", "849-555-0105"),
]


def cargar_datos_demo(db_path=None):
    """Inserta usuarios ficticios de ejemplo. Devuelve la cantidad insertada."""
    from werkzeug.security import generate_password_hash

    init_db(db_path)
    for nombre, correo, telefono in USUARIOS_DEMO:
        crear_usuario(
            nombre,
            correo,
            generate_password_hash("Demo12345"),
            telefono=telefono,
            db_path=db_path,
        )
    return len(USUARIOS_DEMO)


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
