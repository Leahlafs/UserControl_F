"""
Pruebas de migración de una base de datos creada con la versión 1.0.

Caso (ver docs/plan_pruebas.md):
  CP-20 Actualización de la base de datos v1.0 a v2.0

La v2.0 evoluciona sobre la misma base: los usuarios registrados en la v1.0
se conservan, reciben el rol Consultor y quedan activos. Si la base contiene
correos duplicados (BUG-001), se conservan y el dashboard avisa al
administrador; no se crean nuevos duplicados.
"""

import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash

import database
from app import create_app

ESQUEMA_V1 = """
CREATE TABLE usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    correo TEXT NOT NULL,
    telefono TEXT,
    password_hash TEXT NOT NULL,
    fecha_registro TEXT NOT NULL
);
"""


def crear_base_v1(ruta, usuarios):
    conn = sqlite3.connect(ruta)
    conn.executescript(ESQUEMA_V1)
    for nombre, correo, clave in usuarios:
        conn.execute(
            "INSERT INTO usuarios (nombre, correo, telefono, password_hash, fecha_registro) VALUES (?, ?, NULL, ?, ?)",
            (nombre, correo, generate_password_hash(clave), "2026-12-01 10:00:00"),
        )
    conn.commit()
    conn.close()


def test_cp20_migracion_conserva_usuarios_v1(tmp_path):
    ruta = str(tmp_path / "v1.db")
    crear_base_v1(ruta, [("Persona Uno (ficticio)", "Uno@Example.com", "1"), ("Persona Dos (ficticio)", "dos@example.com", "ClaveDos123")])

    database.init_db(ruta)

    usuarios = database.obtener_usuarios(ruta)
    assert len(usuarios) == 2
    assert all(u["rol"] == database.ROL_CONSULTOR and u["activo"] == 1 for u in usuarios)
    uno = database.obtener_usuario_por_correo("uno@example.com", ruta)
    assert uno["correo"] == "uno@example.com"  # normalizado
    assert check_password_hash(uno["password_hash"], "1")  # la contraseña antigua sigue siendo válida
    assert database.indice_correo_unico_activo(ruta)


def test_cp20_migracion_con_duplicados_heredados(tmp_path):
    ruta = str(tmp_path / "v1_dup.db")
    crear_base_v1(ruta, [
        ("Original (ficticio)", "repetido@example.com", "Clave12345"),
        ("Duplicado (ficticio)", "repetido@example.com", "Clave12345"),
        ("Admin Migrado (ficticio)", "admin@example.com", "Admin12345"),
    ])

    app = create_app({"TESTING": True, "DATABASE": ruta, "SECRET_KEY": "x"})
    assert database.contar_usuarios(ruta) == 3
    assert not database.indice_correo_unico_activo(ruta)
    assert database.correos_duplicados(ruta) == [{"correo": "repetido@example.com", "cantidad": 2}]

    # Sin administradores: la app pide la configuración inicial.
    cliente = app.test_client()
    assert cliente.get("/").headers["Location"].endswith("/configuracion-inicial")

    # Se promueve un usuario a administrador y se verifica el aviso del dashboard.
    admin_id = database.obtener_usuario_por_correo("admin@example.com", ruta)["id"]
    rol_admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, ruta)["id"]
    database.actualizar_usuario(admin_id, "Admin Migrado (ficticio)", "admin@example.com", rol_id=rol_admin, db_path=ruta)

    with cliente.session_transaction() as s:
        s["_csrf"] = "t"
    cliente.post("/login", data={"correo": "admin@example.com", "password": "Admin12345", "csrf_token": "t"})
    html = cliente.get("/").get_data(as_text=True)
    assert "Correos duplicados heredados de la versión 1.0" in html

    # No se permiten nuevos duplicados aunque el índice aún no exista.
    with cliente.session_transaction() as s:
        token = s["_csrf"]
    respuesta = cliente.post("/usuarios/nuevo", data={
        "nombre": "Tercero", "correo": "repetido@example.com", "telefono": "",
        "password": "Clave12345", "confirmar_password": "Clave12345", "csrf_token": token,
    })
    assert respuesta.status_code == 400

    # Al corregir el duplicado, la siguiente inicialización crea el índice único.
    dup_id = [u for u in database.obtener_usuarios(ruta) if u["nombre"].startswith("Duplicado")][0]["id"]
    database.actualizar_usuario(dup_id, "Duplicado (ficticio)", "corregido@example.com", db_path=ruta)
    database.init_db(ruta)
    assert database.indice_correo_unico_activo(ruta)
