"""
Configuración compartida de las pruebas de UserControl (v2.0).

Cada prueba usa una base de datos SQLite temporal y aislada: nunca se
modifica la base de datos local (usercontrol.db).

Usuarios ficticios creados en cada prueba:
  admin@example.com       Administrador   Admin12345
  supervisor@example.com  Supervisor      Super12345
  consultor@example.com   Consultor       Consul12345
"""

import pytest
from werkzeug.security import generate_password_hash

import database
from app import create_app

CLAVES = {
    "admin": ("admin@example.com", "Admin12345", database.ROL_ADMIN, "Admin Prueba"),
    "supervisor": ("supervisor@example.com", "Super12345", database.ROL_SUPERVISOR, "Supervisor Prueba"),
    "consultor": ("consultor@example.com", "Consul12345", database.ROL_CONSULTOR, "Consultor Prueba"),
}


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test_usercontrol.db")


@pytest.fixture
def app(db_path):
    return create_app({"TESTING": True, "DATABASE": db_path, "SECRET_KEY": "clave-de-pruebas"})


@pytest.fixture
def ids(app, db_path):
    """Crea los tres usuarios base y devuelve sus ids por clave."""
    resultado = {}
    for clave, (correo, password, rol, nombre) in CLAVES.items():
        rol_id = database.obtener_rol_por_nombre(rol, db_path)["id"]
        resultado[clave] = database.crear_usuario(
            nombre, correo, generate_password_hash(password), rol_id=rol_id, db_path=db_path
        )
    return resultado


@pytest.fixture
def client(app, ids):
    return app.test_client()


@pytest.fixture
def client_vacio(app):
    """Cliente sobre una base sin administradores (configuración inicial)."""
    return app.test_client()


def _token(cliente):
    with cliente.session_transaction() as sesion:
        if "_csrf" not in sesion:
            sesion["_csrf"] = "token-de-prueba"
        return sesion["_csrf"]


@pytest.fixture
def post():
    """POST con el token CSRF de la sesión del cliente."""

    def _post(cliente, url, datos=None, seguir=False):
        datos = dict(datos or {})
        datos.setdefault("csrf_token", _token(cliente))
        return cliente.post(url, data=datos, follow_redirects=seguir)

    return _post


@pytest.fixture
def login(post):
    def _login(cliente, clave="admin"):
        correo, password, _, _ = CLAVES[clave]
        respuesta = post(cliente, "/login", {"correo": correo, "password": password})
        assert respuesta.status_code == 302, "El inicio de sesión de prueba falló"
        return respuesta

    return _login


@pytest.fixture
def admin(client, login):
    """Cliente con sesión iniciada como Administrador."""
    login(client, "admin")
    return client


@pytest.fixture
def datos_validos():
    return {
        "nombre": "Usuario Prueba",
        "correo": "usuario.prueba@example.com",
        "telefono": "809-555-0199",
        "password": "ClaveSegura123",
        "confirmar_password": "ClaveSegura123",
    }


@pytest.fixture
def registrar(admin, post):
    """Registra un usuario como administrador y devuelve la respuesta."""

    def _registrar(datos, seguir=False):
        return post(admin, "/usuarios/nuevo", datos, seguir)

    return _registrar


@pytest.fixture
def total(db_path):
    return lambda: database.contar_usuarios(db_path)
