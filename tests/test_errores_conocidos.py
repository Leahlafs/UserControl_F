"""
Validación de las correcciones de los errores de la versión 1.0.

En la v1.0 estas pruebas estaban marcadas con `xfail(strict=True)` porque los
errores existían a propósito. En la v2.0 los errores se corrigieron y las
marcas `xfail` se retiraron: ahora todas deben pasar (PASSED).

Casos (ver docs/plan_pruebas.md y docs/errores.md):
  CP-03 / BUG-001 Correos duplicados          -> corregido
  CP-04 / BUG-002 Correos con formato inválido -> corregido
  CP-05 / BUG-003 Contraseñas demasiado cortas -> corregido
"""

import sqlite3

import pytest

import database

BASE = 3  # usuarios creados por la fixture `ids`


# ---------------------------------------------------------------- BUG-001
def test_cp03_bug001_no_debe_permitir_correo_duplicado(registrar, datos_validos, total):
    assert registrar(datos_validos).status_code == 302

    respuesta = registrar(dict(datos_validos, nombre="Otra Persona Ficticia"))

    assert respuesta.status_code == 400
    assert "Este correo electrónico ya está registrado." in respuesta.get_data(as_text=True)
    assert total() == BASE + 1


def test_cp03_bug001_duplicado_con_mayusculas(registrar, datos_validos, total):
    registrar(datos_validos)
    respuesta = registrar(dict(datos_validos, correo="USUARIO.PRUEBA@EXAMPLE.COM"))
    assert respuesta.status_code == 400
    assert total() == BASE + 1


def test_cp03_bug001_editar_no_permite_tomar_correo_de_otro(admin, post, ids, db_path):
    respuesta = post(admin, f"/usuarios/{ids['consultor']}/editar", {
        "nombre": "Consultor Prueba", "correo": "supervisor@example.com", "telefono": "",
        "password": "", "confirmar_password": "", "rol_id": "",
    })
    assert respuesta.status_code == 400
    assert database.obtener_usuario(ids["consultor"], db_path)["correo"] == "consultor@example.com"


def test_cp03_bug001_base_de_datos_rechaza_duplicados(ids, db_path):
    """Defensa adicional: el índice único impide duplicados aunque se salte la aplicación."""
    assert database.indice_correo_unico_activo(db_path)
    with pytest.raises(sqlite3.IntegrityError):
        database.crear_usuario("Duplicado", "ADMIN@example.com", "hash", db_path=db_path)


# ---------------------------------------------------------------- BUG-002
@pytest.mark.parametrize(
    "correo_invalido",
    ["correo-invalido", "usuario@", "@example.com", "usuario@dominio", "usuario example.com"],
)
def test_cp04_bug002_no_debe_permitir_correo_invalido(registrar, datos_validos, total, correo_invalido):
    datos_validos["correo"] = correo_invalido
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 400
    assert "El formato del correo electrónico no es válido" in respuesta.get_data(as_text=True)
    assert total() == BASE


@pytest.mark.parametrize("correo_valido", ["a.b@example.com", "nombre+etiqueta@sub.example.org", "x_y-z@ufhec.edu.do"])
def test_cp04_bug002_correos_validos_se_aceptan(registrar, datos_validos, correo_valido):
    datos_validos["correo"] = correo_valido
    assert registrar(datos_validos).status_code == 302


# ---------------------------------------------------------------- BUG-003
@pytest.mark.parametrize("password_corta", ["1", "abc", "1234567"])
def test_cp05_bug003_no_debe_permitir_contrasena_corta(registrar, datos_validos, total, password_corta):
    datos_validos["password"] = password_corta
    datos_validos["confirmar_password"] = password_corta
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 400
    assert "La contraseña debe tener al menos 8 caracteres." in respuesta.get_data(as_text=True)
    assert total() == BASE


def test_cp05_bug003_ocho_caracteres_es_el_minimo_aceptado(registrar, datos_validos):
    datos_validos["password"] = datos_validos["confirmar_password"] = "12345678"
    assert registrar(datos_validos).status_code == 302


def test_cp05_bug003_editar_con_contrasena_corta_es_rechazado(admin, post, ids):
    respuesta = post(admin, f"/usuarios/{ids['consultor']}/editar", {
        "nombre": "Consultor Prueba", "correo": "consultor@example.com", "telefono": "",
        "password": "corta", "confirmar_password": "corta", "rol_id": "",
    })
    assert respuesta.status_code == 400
