"""
Pruebas automatizadas del registro de usuarios (UserControl v1.0).

Casos cubiertos (ver docs/plan_pruebas.md):
  CP-01 Registro válido
  CP-02 Campos vacíos
  CP-07 Contraseñas que no coinciden
  CP-08 Contraseña almacenada mediante hash
"""

import pytest

import database


def test_cp01_registro_valido_guarda_usuario(registrar, datos_validos, total, db_path):
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/usuarios")
    assert total() == 1

    usuario = database.obtener_usuarios(db_path)[0]
    assert usuario["nombre"] == "Usuario Prueba"
    assert usuario["correo"] == "usuario.prueba@example.com"
    assert usuario["telefono"] == "809-555-0199"
    assert usuario["fecha_registro"]


def test_cp01_registro_valido_muestra_mensaje_de_exito(registrar, datos_validos):
    respuesta = registrar(datos_validos, seguir=True)
    html = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 200
    assert "registrado correctamente" in html
    assert "usuario.prueba@example.com" in html


def test_cp01_registro_sin_telefono_es_valido(registrar, datos_validos, total, db_path):
    datos_validos["telefono"] = ""
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 302
    assert total() == 1
    assert database.obtener_usuarios(db_path)[0]["telefono"] is None


def test_registro_elimina_espacios_sobrantes(registrar, datos_validos, db_path):
    datos_validos["nombre"] = "   Usuario Prueba   "
    datos_validos["correo"] = "  usuario.prueba@example.com "
    registrar(datos_validos)

    usuario = database.obtener_usuarios(db_path)[0]
    assert usuario["nombre"] == "Usuario Prueba"
    assert usuario["correo"] == "usuario.prueba@example.com"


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
    assert total() == 0


def test_cp02_campos_solo_con_espacios_son_rechazados(registrar, datos_validos, total):
    datos_validos["nombre"] = "     "
    datos_validos["correo"] = "   "
    respuesta = registrar(datos_validos)
    html = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 400
    assert "El nombre completo es obligatorio." in html
    assert "El correo electrónico es obligatorio." in html
    assert total() == 0


def test_cp02_formulario_completamente_vacio(registrar, total):
    respuesta = registrar({})
    html = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 400
    for mensaje in (
        "El nombre completo es obligatorio.",
        "El correo electrónico es obligatorio.",
        "La contraseña es obligatoria.",
        "Debe confirmar la contraseña.",
    ):
        assert mensaje in html
    assert total() == 0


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
    assert total() == 0


def test_cp08_contrasena_se_almacena_con_hash(registrar, datos_validos, db_path):
    from werkzeug.security import check_password_hash

    registrar(datos_validos)
    usuario = database.obtener_usuarios(db_path)[0]

    assert usuario["password_hash"] != "ClaveSegura123"
    assert "ClaveSegura123" not in usuario["password_hash"]
    assert check_password_hash(usuario["password_hash"], "ClaveSegura123")
    assert not check_password_hash(usuario["password_hash"], "otra")


def test_nombre_demasiado_largo_es_rechazado(registrar, datos_validos, total):
    datos_validos["nombre"] = "A" * 101
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 400
    assert total() == 0


def test_contenido_html_es_escapado(registrar, datos_validos, client):
    datos_validos["nombre"] = "<script>alert(1)</script>"
    registrar(datos_validos)
    html = client.get("/usuarios").get_data(as_text=True)

    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
