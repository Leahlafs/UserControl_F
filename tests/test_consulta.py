"""
Pruebas de consulta, búsqueda, contador, dashboard y base de datos (v2.0).

Casos (ver docs/plan_pruebas.md):
  CP-06 Consulta de usuarios
  CP-09 Contador de usuarios y dashboard
  CP-10 Inicialización automática de la base de datos
  CP-15 Búsqueda y filtros
"""

import os

import database
from app import create_app

BASE = 3


def test_paginas_principales_responden_con_sesion(admin):
    for ruta in ("/", "/usuarios", "/usuarios/nuevo", "/roles", "/acerca"):
        respuesta = admin.get(ruta)
        assert respuesta.status_code == 200, ruta
        assert "UserControl" in respuesta.get_data(as_text=True)


def test_pagina_inexistente_devuelve_404(admin):
    respuesta = admin.get("/no-existe")
    assert respuesta.status_code == 404
    assert "La página solicitada no existe" in respuesta.get_data(as_text=True)


def test_cp06_listado_muestra_usuarios_registrados(registrar, datos_validos, admin):
    registrar(datos_validos)
    registrar(dict(datos_validos, nombre="Segundo Ficticio", correo="segundo@example.com"))

    html = admin.get("/usuarios").get_data(as_text=True)
    tabla = html[html.index("<tbody>"):]
    assert "Usuario Prueba" in tabla and "Segundo Ficticio" in tabla
    assert tabla.index("Segundo Ficticio") < tabla.index("Usuario Prueba")  # más reciente primero


def test_cp06_listado_no_muestra_contrasenas_ni_hash(registrar, datos_validos, admin, db_path):
    registrar(datos_validos)
    html = admin.get("/usuarios").get_data(as_text=True)
    hash_guardado = database.obtener_usuario_por_correo(datos_validos["correo"], db_path)["password_hash"]
    assert "ClaveSegura123" not in html
    assert hash_guardado not in html


def test_cp06_api_usuarios_no_expone_hash(registrar, datos_validos, admin):
    registrar(datos_validos)
    datos = admin.get("/api/usuarios").get_json()
    assert datos["total"] == BASE + 1
    assert all("password_hash" not in u for u in datos["usuarios"])
    assert {u["rol"] for u in datos["usuarios"]} >= {"Administrador", "Consultor"}


def test_cp06_api_requiere_sesion(client):
    respuesta = client.get("/api/usuarios")
    assert respuesta.status_code == 401
    assert client.get("/api/estadisticas").status_code == 401


# ---------------------------------------------------------------- CP-15 búsqueda
def test_cp15_busqueda_por_nombre_correo_y_telefono(registrar, datos_validos, admin):
    registrar(datos_validos)
    registrar(dict(datos_validos, nombre="Marta Ficticia", correo="marta@example.com", telefono="829-555-7777"))

    for termino, esperado, ausente in (
        ("marta", "Marta Ficticia", "Usuario Prueba"),
        ("USUARIO.PRUEBA", "Usuario Prueba", "Marta Ficticia"),
        ("7777", "Marta Ficticia", "Usuario Prueba"),
    ):
        html = admin.get(f"/usuarios?q={termino}").get_data(as_text=True)
        tabla = html[html.index("<tbody>"):]
        assert esperado in tabla, termino
        assert ausente not in tabla, termino


def test_cp15_busqueda_sin_resultados(admin):
    html = admin.get("/usuarios?q=no-existe-nadie").get_data(as_text=True)
    assert "No se encontraron usuarios" in html


def test_cp15_filtro_por_rol_y_estado(admin, post, ids, db_path):
    supervisor = database.obtener_rol_por_nombre(database.ROL_SUPERVISOR, db_path)
    html = admin.get(f"/usuarios?rol={supervisor['id']}").get_data(as_text=True)
    tabla = html[html.index("<tbody>"):]
    assert "Supervisor Prueba" in tabla and "Consultor Prueba" not in tabla

    post(admin, f"/usuarios/{ids['consultor']}/estado")
    html = admin.get("/usuarios?estado=inactivos").get_data(as_text=True)
    tabla = html[html.index("<tbody>"):]
    assert "Consultor Prueba" in tabla and "Admin Prueba" not in tabla


def test_cp15_busqueda_con_caracteres_especiales_es_segura(admin):
    respuesta = admin.get("/usuarios?q=%27%20OR%201%3D1%20--")
    assert respuesta.status_code == 200
    assert "No se encontraron usuarios" in respuesta.get_data(as_text=True)


# ---------------------------------------------------------------- CP-09 contador
def test_cp09_contador_y_estadisticas(registrar, datos_validos, admin):
    inicial = admin.get("/api/estadisticas").get_json()
    assert inicial["total"] == BASE

    for i in range(3):
        registrar(dict(datos_validos, correo=f"usuario{i}@example.com"))

    datos = admin.get("/api/estadisticas").get_json()
    assert datos["total"] == BASE + 3
    assert datos["activos"] == BASE + 3
    assert datos["inactivos"] == 0
    assert datos["registrados_hoy"] == BASE + 3
    assert datos["accesos_hoy"] >= 1  # el administrador inició sesión
    assert len(datos["actividad"]) == 7
    assert sum(r["cantidad"] for r in datos["por_rol"]) == BASE + 3


def test_cp09_contador_no_cambia_si_el_registro_falla(registrar, datos_validos, admin):
    datos_validos["nombre"] = ""
    registrar(datos_validos)
    assert admin.get("/api/estadisticas").get_json()["total"] == BASE


def test_cp09_dashboard_mejorado(admin):
    html = admin.get("/").get_data(as_text=True)
    for texto in ("Usuarios activos", "Usuarios inactivos", "Accesos hoy", "Usuarios por rol", "Últimos accesos"):
        assert texto in html
    assert 'data-count-to="3"' in html


# ---------------------------------------------------------------- CP-10 base de datos
def test_cp10_base_de_datos_se_crea_automaticamente(tmp_path):
    ruta = tmp_path / "subcarpeta" / "nueva.db"
    create_app({"TESTING": True, "DATABASE": str(ruta), "SECRET_KEY": "x"})
    assert ruta.exists()
    assert database.contar_usuarios(str(ruta)) == 0
    assert {r["nombre"] for r in database.obtener_roles(str(ruta))} == {"Administrador", "Supervisor", "Consultor"}


def test_cp10_init_db_es_idempotente(db_path):
    database.init_db(db_path)
    database.crear_usuario("Ficticio", "f@example.com", "hash", db_path=db_path)
    database.init_db(db_path)
    database.init_db(db_path)
    assert database.contar_usuarios(db_path) == 1
    assert len(database.obtener_roles(db_path)) == 3
    assert os.path.exists(db_path)


def test_carga_de_datos_demo_es_ficticia_e_idempotente(db_path):
    primera = database.cargar_datos_demo(db_path)
    segunda = database.cargar_datos_demo(db_path)
    usuarios = database.obtener_usuarios(db_path)
    assert primera == len(database.USUARIOS_DEMO) and segunda == 0
    assert all(u["correo"].endswith("@example.com") for u in usuarios)
    assert any(u["rol"] == "Administrador" for u in usuarios)
