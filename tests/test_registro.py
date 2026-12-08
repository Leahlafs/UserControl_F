"""
Pruebas del registro de usuarios (UserControl v2.0).

Casos (ver docs/plan_pruebas.md):
  CP-01 Registro válido
  CP-02 Campos vacíos
  CP-07 Contraseñas que no coinciden
  CP-08 Contraseña almacenada mediante hash

En la v2.0 el registro lo realiza un usuario con el permiso usuarios.crear,
en la ruta /usuarios/nuevo. La fixture `registrar` inicia sesión como
administrador. Los tres usuarios base (admin, supervisor, consultor) ya
existen, por eso el total inicial es 3.
"""

import pytest
from werkzeug.security import check_password_hash

import database

BASE = 3  # usuarios creados por la fixture `ids`


def test_cp01_registro_valido_guarda_usuario(registrar, datos_validos, total, db_path):
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/usuarios")
    assert total() == BASE + 1

    usuario = database.obtener_usuario_por_correo("usuario.prueba@example.com", db_path)
    assert usuario["nombre"] == "Usuario Prueba"
    assert usuario["telefono"] == "809-555-0199"
    assert usuario["activo"] == 1
    assert usuario["rol"] == database.ROL_CONSULTOR  # rol por defecto si no se indica


def test_cp01_registro_valido_muestra_mensaje_de_exito(registrar, datos_validos):
    html = registrar(datos_validos, seguir=True).get_data(as_text=True)
    assert "registrado correctamente" in html
    assert "usuario.prueba@example.com" in html


def test_cp01_registro_sin_telefono_es_valido(registrar, datos_validos, db_path):
    datos_validos["telefono"] = ""
    assert registrar(datos_validos).status_code == 302
    assert database.obtener_usuario_por_correo(datos_validos["correo"], db_path)["telefono"] is None


def test_cp01_administrador_puede_asignar_rol(registrar, datos_validos, db_path):
    rol = database.obtener_rol_por_nombre(database.ROL_SUPERVISOR, db_path)
    datos_validos["rol_id"] = str(rol["id"])
    registrar(datos_validos)
    assert database.obtener_usuario_por_correo(datos_validos["correo"], db_path)["rol"] == database.ROL_SUPERVISOR


def test_registro_normaliza_espacios_y_mayusculas(registrar, datos_validos, db_path):
    datos_validos["nombre"] = "   Usuario Prueba   "
    datos_validos["correo"] = "  Usuario.Prueba@Example.COM "
    registrar(datos_validos)
    usuario = database.obtener_usuario_por_correo("usuario.prueba@example.com", db_path)
    assert usuario["nombre"] == "Usuario Prueba"
    assert usuario["correo"] == "usuario.prueba@example.com"


def test_ruta_registro_v1_redirige(admin):
    respuesta = admin.get("/registro")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/usuarios/nuevo")


@pytest.mark.parametrize(
    "campo, mensaje",
    [
        ("nombre", "El nombre completo es obligatorio."),
        ("correo", "El correo electrónico es obligatorio."),
        ("password", "La contraseña es obligatoria."),
        ("confirmar_password", "Debe confirmar la contraseña."),
    ],
)
def test_cp02_campo_obligatorio_vacio_es_rechazado(registrar, datos_validos, total, campo, mensaje):
    datos_validos[campo] = ""
    respuesta = registrar(datos_validos)
    assert respuesta.status_code == 400
    assert mensaje in respuesta.get_data(as_text=True)
    assert total() == BASE


def test_cp02_campos_solo_con_espacios_son_rechazados(registrar, datos_validos, total):
    datos_validos["nombre"] = "     "
    datos_validos["correo"] = "   "
    html = registrar(datos_validos).get_data(as_text=True)
    assert "El nombre completo es obligatorio." in html
    assert "El correo electrónico es obligatorio." in html
    assert total() == BASE


def test_cp02_formulario_completamente_vacio(registrar, total):
    respuesta = registrar({})
    assert respuesta.status_code == 400
    assert total() == BASE


def test_cp02_formulario_con_error_conserva_datos_pero_no_contrasena(registrar, datos_validos):
    datos_validos["nombre"] = ""
    html = registrar(datos_validos).get_data(as_text=True)
    assert 'value="usuario.prueba@example.com"' in html
    assert "ClaveSegura123" not in html


def test_cp07_contrasenas_distintas_son_rechazadas(registrar, datos_validos, total):
    datos_validos["confirmar_password"] = "OtraClave999"
    respuesta = registrar(datos_validos)
    assert respuesta.status_code == 400
    assert "Las contraseñas no coinciden." in respuesta.get_data(as_text=True)
    assert total() == BASE


def test_cp08_contrasena_se_almacena_con_hash(registrar, datos_validos, db_path):
    registrar(datos_validos)
    usuario = database.obtener_usuario_por_correo(datos_validos["correo"], db_path)
    assert usuario["password_hash"] != "ClaveSegura123"
    assert "ClaveSegura123" not in usuario["password_hash"]
    assert check_password_hash(usuario["password_hash"], "ClaveSegura123")


@pytest.mark.parametrize("telefono", ["abc-def", "<script>", "12"])
def test_telefono_invalido_es_rechazado(registrar, datos_validos, total, telefono):
    datos_validos["telefono"] = telefono
    assert registrar(datos_validos).status_code == 400
    assert total() == BASE


def test_nombre_demasiado_largo_es_rechazado(registrar, datos_validos, total):
    datos_validos["nombre"] = "A" * 101
    assert registrar(datos_validos).status_code == 400
    assert total() == BASE


def test_contenido_html_es_escapado(registrar, datos_validos, admin):
    datos_validos["nombre"] = "<script>alert(1)</script>"
    registrar(datos_validos)
    html = admin.get("/usuarios").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
