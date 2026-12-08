"""
Pruebas de inicio y cierre de sesión, configuración inicial y CSRF (v2.0).

Casos (ver docs/plan_pruebas.md):
  CP-11 Inicio de sesión
  CP-12 Cierre de sesión
  CP-13 Configuración inicial del primer administrador
"""

import database
from conftest import CLAVES


# ---------------------------------------------------------------- CP-13 configuración inicial
def test_cp13_sin_administrador_redirige_a_configuracion_inicial(client_vacio):
    for ruta in ("/", "/login", "/usuarios"):
        respuesta = client_vacio.get(ruta)
        assert respuesta.status_code == 302, ruta
        assert respuesta.headers["Location"].endswith("/configuracion-inicial")


def test_cp13_crea_primer_administrador_e_inicia_sesion(client_vacio, post, db_path):
    respuesta = post(client_vacio, "/configuracion-inicial", {
        "nombre": "Admin Inicial (ficticio)", "correo": "inicial@example.com",
        "password": "Inicial12345", "confirmar_password": "Inicial12345",
    })
    assert respuesta.status_code == 302
    usuario = database.obtener_usuario_por_correo("inicial@example.com", db_path)
    assert usuario["rol"] == database.ROL_ADMIN
    assert client_vacio.get("/").status_code == 200  # ya tiene sesión


def test_cp13_configuracion_inicial_valida_datos(client_vacio, post, db_path):
    respuesta = post(client_vacio, "/configuracion-inicial", {
        "nombre": "Admin", "correo": "no-es-correo", "password": "123", "confirmar_password": "123",
    })
    assert respuesta.status_code == 400
    assert database.contar_usuarios(db_path) == 0


def test_cp13_configuracion_inicial_no_disponible_si_hay_admin(client):
    respuesta = client.get("/configuracion-inicial")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/login")


# ---------------------------------------------------------------- CP-11 inicio de sesión
def test_cp11_paginas_protegidas_redirigen_al_login(client):
    for ruta in ("/", "/usuarios", "/usuarios/nuevo", "/roles"):
        respuesta = client.get(ruta)
        assert respuesta.status_code == 302, ruta
        assert "/login" in respuesta.headers["Location"]


def test_cp11_login_correcto(client, post, db_path):
    respuesta = post(client, "/login", {"correo": "admin@example.com", "password": "Admin12345"})
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/")
    html = client.get("/").get_data(as_text=True)
    assert "Admin Prueba" in html
    assert database.obtener_usuario_por_correo("admin@example.com", db_path)["ultimo_acceso"]


def test_cp11_login_ignora_mayusculas_del_correo(client, post):
    respuesta = post(client, "/login", {"correo": "  ADMIN@Example.com ", "password": "Admin12345"})
    assert respuesta.status_code == 302


def test_cp11_login_contrasena_incorrecta(client, post):
    respuesta = post(client, "/login", {"correo": "admin@example.com", "password": "incorrecta"})
    assert respuesta.status_code == 401
    assert "Correo o contraseña incorrectos." in respuesta.get_data(as_text=True)
    assert client.get("/").status_code == 302


def test_cp11_login_usuario_inexistente_mismo_mensaje(client, post):
    respuesta = post(client, "/login", {"correo": "nadie@example.com", "password": "Cualquiera123"})
    assert respuesta.status_code == 401
    assert "Correo o contraseña incorrectos." in respuesta.get_data(as_text=True)


def test_cp11_login_campos_vacios(client, post):
    respuesta = post(client, "/login", {"correo": "", "password": ""})
    assert respuesta.status_code == 401
    assert "Escriba su correo y su contraseña." in respuesta.get_data(as_text=True)


def test_cp11_login_redirige_a_la_pagina_solicitada(client, post):
    respuesta = post(client, "/login", {"correo": "admin@example.com", "password": "Admin12345", "next": "/roles"})
    assert respuesta.headers["Location"].endswith("/roles")


def test_cp11_login_no_permite_redireccion_externa(client, post):
    for destino in ("https://sitio-externo.example", "//sitio-externo.example"):
        respuesta = post(client, "/login", {"correo": "admin@example.com", "password": "Admin12345", "next": destino})
        assert "sitio-externo" not in respuesta.headers["Location"]
        post(client, "/logout")


# ---------------------------------------------------------------- CP-12 cierre de sesión
def test_cp12_logout_cierra_la_sesion(admin, post):
    respuesta = post(admin, "/logout")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/login")
    assert admin.get("/").status_code == 302


def test_cp12_paginas_protegidas_no_se_guardan_en_cache(admin):
    respuesta = admin.get("/usuarios")
    assert respuesta.headers["Cache-Control"] == "no-store"
    assert respuesta.headers["X-Frame-Options"] == "DENY"


def test_cp12_logout_requiere_post(admin):
    assert admin.get("/logout").status_code == 405


# ---------------------------------------------------------------- CSRF y sesión
def test_post_sin_token_csrf_es_rechazado(client):
    correo, password, _, _ = CLAVES["admin"]
    respuesta = client.post("/login", data={"correo": correo, "password": password})
    assert respuesta.status_code == 400


def test_post_con_token_csrf_incorrecto_es_rechazado(admin, ids):
    respuesta = admin.post(f"/usuarios/{ids['consultor']}/eliminar", data={"csrf_token": "falso"})
    assert respuesta.status_code == 400


def test_sesion_se_cierra_si_el_usuario_es_desactivado(client, login, ids, db_path):
    login(client, "consultor")
    assert client.get("/").status_code == 200
    database.cambiar_estado(ids["consultor"], False, db_path)
    assert client.get("/").status_code == 302


def test_acerca_es_publica(client):
    respuesta = client.get("/acerca")
    assert respuesta.status_code == 200
    assert "Universidad Federico Henríquez y Carvajal" in respuesta.get_data(as_text=True)
