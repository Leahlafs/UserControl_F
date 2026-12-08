"""
Pruebas de consulta de usuarios, contador, dashboard y base de datos.

Casos cubiertos (ver docs/plan_pruebas.md):
  CP-06 Consulta de usuarios
  CP-09 Contador de usuarios
  CP-10 Inicialización automática de la base de datos
"""

import os

import database
from app import create_app


def test_paginas_principales_responden(client):
    for ruta in ("/", "/registro", "/usuarios", "/acerca"):
        respuesta = client.get(ruta)
        assert respuesta.status_code == 200, ruta
        assert "UserControl" in respuesta.get_data(as_text=True)


def test_pagina_inexistente_devuelve_404(client):
    respuesta = client.get("/no-existe")
    assert respuesta.status_code == 404
    assert "La página solicitada no existe" in respuesta.get_data(as_text=True)


def test_cp06_listado_vacio_muestra_estado_vacio(client):
    html = client.get("/usuarios").get_data(as_text=True)
    assert "No hay usuarios registrados" in html


def test_cp06_listado_muestra_usuarios_registrados(registrar, datos_validos, client):
    registrar(datos_validos)
    segundo = dict(datos_validos, nombre="Segundo Ficticio", correo="segundo@example.com")
    registrar(segundo)

    html = client.get("/usuarios").get_data(as_text=True)
    assert "Usuario Prueba" in html
    assert "Segundo Ficticio" in html
    assert "segundo@example.com" in html
    # El más reciente aparece primero dentro de la tabla.
    tabla = html[html.index("<tbody>"):]
    assert tabla.index("Segundo Ficticio") < tabla.index("Usuario Prueba")


def test_cp06_listado_no_muestra_contrasenas_en_texto_plano(registrar, datos_validos, client):
    registrar(datos_validos)
    html = client.get("/usuarios").get_data(as_text=True)
    assert "ClaveSegura123" not in html


def test_cp06_api_usuarios_no_expone_hash(registrar, datos_validos, client):
    registrar(datos_validos)
    datos = client.get("/api/usuarios").get_json()

    assert datos["total"] == 1
    assert datos["usuarios"][0]["correo"] == "usuario.prueba@example.com"
    assert "password_hash" not in datos["usuarios"][0]


def test_cp09_contador_aumenta_con_cada_registro(registrar, datos_validos, client):
    assert client.get("/api/estadisticas").get_json()["total"] == 0

    for i in range(3):
        registrar(dict(datos_validos, correo=f"usuario{i}@example.com"))

    estadisticas = client.get("/api/estadisticas").get_json()
    assert estadisticas["total"] == 3
    assert estadisticas["registrados_hoy"] == 3
    assert estadisticas["ultimos_7_dias"] == 3
    assert len(estadisticas["actividad"]) == 7


def test_cp09_contador_no_cambia_si_el_registro_falla(registrar, datos_validos, client):
    datos_validos["nombre"] = ""
    registrar(datos_validos)
    assert client.get("/api/estadisticas").get_json()["total"] == 0


def test_cp09_dashboard_muestra_total(registrar, datos_validos, client):
    registrar(datos_validos)
    html = client.get("/").get_data(as_text=True)
    assert 'data-count-to="1"' in html
    assert "Usuario Prueba" in html


def test_cp10_base_de_datos_se_crea_automaticamente(tmp_path):
    ruta = tmp_path / "subcarpeta" / "nueva.db"
    assert not ruta.exists()

    create_app({"TESTING": True, "DATABASE": str(ruta)})

    assert ruta.exists()
    assert database.contar_usuarios(str(ruta)) == 0


def test_cp10_init_db_es_idempotente(db_path):
    database.init_db(db_path)
    database.crear_usuario("Ficticio", "f@example.com", "hash", db_path=db_path)
    database.init_db(db_path)
    assert database.contar_usuarios(db_path) == 1
    assert os.path.exists(db_path)


def test_obtener_usuario_por_id(db_path):
    database.init_db(db_path)
    nuevo_id = database.crear_usuario("Ficticio", "f@example.com", "hash", telefono="809", db_path=db_path)

    usuario = database.obtener_usuario(nuevo_id, db_path=db_path)
    assert usuario["correo"] == "f@example.com"
    assert database.obtener_usuario(9999, db_path=db_path) is None


def test_carga_de_datos_demo_usa_correos_ficticios(db_path):
    cantidad = database.cargar_datos_demo(db_path)
    usuarios = database.obtener_usuarios(db_path)

    assert cantidad == len(usuarios) == 5
    assert all(u["correo"].endswith("@example.com") for u in usuarios)
