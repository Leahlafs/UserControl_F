"""
Pruebas de los errores intencionales de UserControl v1.0.

Cada prueba describe el COMPORTAMIENTO CORRECTO esperado. En la versión 1.0
están marcadas con `xfail(strict=True)` porque el error existe a propósito:

  * Resultado "XFAIL"  -> la prueba falla como se esperaba: el error está presente
                          y se reproduce (estado correcto para la v1.0).
  * Resultado "XPASS"  -> con xfail_strict=true se reporta como FALLO: indica que
                          el error dejó de reproducirse sin haberse documentado.

En la versión 2.0, una vez corregidos los errores, se eliminarán los
marcadores `xfail` y estas pruebas deberán pasar (PASSED).

Casos cubiertos (ver docs/plan_pruebas.md y docs/errores.md):
  CP-03 / BUG-001 Correos duplicados
  CP-04 / BUG-002 Correos con formato incorrecto
  CP-05 / BUG-003 Contraseñas demasiado cortas
"""

import pytest


@pytest.mark.xfail(raises=AssertionError, reason="BUG-001 (intencional v1.0): se permiten correos duplicados")
def test_cp03_bug001_no_debe_permitir_correo_duplicado(registrar, datos_validos, total):
    primero = registrar(datos_validos)
    assert primero.status_code == 302

    duplicado = dict(datos_validos, nombre="Otra Persona Ficticia")
    respuesta = registrar(duplicado)

    assert respuesta.status_code == 400
    assert total() == 1


@pytest.mark.xfail(raises=AssertionError, reason="BUG-001 (intencional v1.0): la comparación tampoco ignora mayúsculas")
def test_cp03_bug001_duplicado_con_mayusculas(registrar, datos_validos, total):
    registrar(datos_validos)
    registrar(dict(datos_validos, correo="USUARIO.PRUEBA@EXAMPLE.COM"))
    assert total() == 1


@pytest.mark.xfail(raises=AssertionError, reason="BUG-002 (intencional v1.0): se aceptan correos con formato incorrecto")
@pytest.mark.parametrize(
    "correo_invalido",
    ["correo-invalido", "usuario@", "@example.com", "usuario@dominio", "usuario example.com"],
)
def test_cp04_bug002_no_debe_permitir_correo_invalido(registrar, datos_validos, total, correo_invalido):
    datos_validos["correo"] = correo_invalido
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 400
    assert total() == 0


@pytest.mark.xfail(raises=AssertionError, reason="BUG-003 (intencional v1.0): se aceptan contraseñas demasiado cortas")
@pytest.mark.parametrize("password_corta", ["1", "abc", "1234567"])
def test_cp05_bug003_no_debe_permitir_contrasena_corta(registrar, datos_validos, total, password_corta):
    datos_validos["password"] = password_corta
    datos_validos["confirmar_password"] = password_corta
    respuesta = registrar(datos_validos)

    assert respuesta.status_code == 400
    assert total() == 0
