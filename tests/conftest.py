"""
Configuración compartida de las pruebas de UserControl.

Cada prueba usa una base de datos SQLite temporal y aislada, de modo que
nunca se modifica la base de datos local del usuario (usercontrol.db).
"""

import pytest

import database
from app import create_app


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test_usercontrol.db")


@pytest.fixture
def app(db_path):
    aplicacion = create_app({"TESTING": True, "DATABASE": db_path, "SECRET_KEY": "clave-de-pruebas"})
    yield aplicacion


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def datos_validos():
    """Datos ficticios de un registro correcto."""
    return {
        "nombre": "Usuario Prueba",
        "correo": "usuario.prueba@example.com",
        "telefono": "809-555-0199",
        "password": "ClaveSegura123",
        "confirmar_password": "ClaveSegura123",
    }


@pytest.fixture
def registrar(client):
    """Envía el formulario de registro y devuelve la respuesta."""

    def _registrar(datos, seguir=False):
        return client.post("/registro", data=datos, follow_redirects=seguir)

    return _registrar


@pytest.fixture
def total(db_path):
    """Devuelve la cantidad de usuarios almacenados en la base de prueba."""
    return lambda: database.contar_usuarios(db_path)
