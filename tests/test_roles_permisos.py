"""
Pruebas de roles y permisos (v2.0).

Casos (ver docs/plan_pruebas.md):
  CP-18 Permisos por rol
  CP-19 Gestión de roles y permisos
"""

import pytest

import database


# ---------------------------------------------------------------- CP-18 permisos por rol
@pytest.mark.parametrize(
    "clave, ruta, esperado",
    [
        ("consultor", "/usuarios", 200),
        ("consultor", "/usuarios/nuevo", 403),
        ("consultor", "/roles", 403),
        ("supervisor", "/usuarios/nuevo", 200),
        ("supervisor", "/roles", 403),
        ("admin", "/roles", 200),
    ],
)
def test_cp18_acceso_por_rol(client, login, clave, ruta, esperado):
    login(client, clave)
    assert client.get(ruta).status_code == esperado


def test_cp18_consultor_no_ve_acciones_de_gestion(client, login):
    login(client, "consultor")
    html = client.get("/usuarios").get_data(as_text=True)
    assert "Nuevo usuario" not in html
    assert "/eliminar" not in html
    assert "/editar" not in html
    assert "Roles y permisos" not in html


def test_cp18_consultor_no_puede_eliminar_por_post(client, login, post, ids, db_path):
    login(client, "consultor")
    assert post(client, f"/usuarios/{ids['supervisor']}/eliminar").status_code == 403
    assert database.obtener_usuario(ids["supervisor"], db_path) is not None


def test_cp18_supervisor_puede_desactivar_pero_no_eliminar(client, login, post, ids, db_path):
    login(client, "supervisor")
    post(client, f"/usuarios/{ids['consultor']}/estado")
    assert database.obtener_usuario(ids["consultor"], db_path)["activo"] == 0
    assert post(client, f"/usuarios/{ids['consultor']}/eliminar").status_code == 403


def test_cp18_supervisor_no_puede_asignar_roles(client, login, post, ids, db_path):
    login(client, "supervisor")
    rol_admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, db_path)["id"]
    post(client, "/usuarios/nuevo", {
        "nombre": "Intento Escalada", "correo": "escalada@example.com", "telefono": "",
        "password": "Escalada123", "confirmar_password": "Escalada123", "rol_id": str(rol_admin),
    })
    assert database.obtener_usuario_por_correo("escalada@example.com", db_path)["rol"] == database.ROL_CONSULTOR

    post(client, f"/usuarios/{ids['consultor']}/editar", {
        "nombre": "Consultor Prueba", "correo": "consultor@example.com", "telefono": "",
        "password": "", "confirmar_password": "", "rol_id": str(rol_admin),
    })
    assert database.obtener_usuario(ids["consultor"], db_path)["rol"] == database.ROL_CONSULTOR


# ---------------------------------------------------------------- CP-19 gestión de roles
def test_cp19_quitar_permiso_a_un_rol_surte_efecto(admin, client, login, post, app, db_path):
    supervisor = database.obtener_rol_por_nombre(database.ROL_SUPERVISOR, db_path)
    post(admin, f"/roles/{supervisor['id']}/permisos", {"permisos": ["usuarios.ver"]})
    assert database.permisos_de_rol(supervisor["id"], db_path) == {"usuarios.ver"}

    otro = app.test_client()
    login(otro, "supervisor")
    assert otro.get("/usuarios/nuevo").status_code == 403


def test_cp19_rol_administrador_no_se_modifica(admin, post, db_path):
    rol_admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, db_path)
    respuesta = post(admin, f"/roles/{rol_admin['id']}/permisos", {"permisos": []}, seguir=True)
    assert "conserva todos los permisos" in respuesta.get_data(as_text=True)
    assert database.permisos_de_rol(rol_admin["id"], db_path) == set(database.CODIGOS_PERMISOS)


def test_cp19_crear_rol_personalizado(admin, post, db_path):
    respuesta = post(admin, "/roles", {"nombre": "Auditor", "descripcion": "Solo lectura", "permisos": ["usuarios.ver"]})
    assert respuesta.status_code == 302
    rol = database.obtener_rol_por_nombre("Auditor", db_path)
    assert database.permisos_de_rol(rol["id"], db_path) == {"usuarios.ver"}


def test_cp19_no_se_crean_roles_duplicados_ni_vacios(admin, post):
    assert post(admin, "/roles", {"nombre": "supervisor"}).status_code == 400
    assert post(admin, "/roles", {"nombre": "  "}).status_code == 400


def test_cp19_permisos_desconocidos_se_ignoran(admin, post, db_path):
    post(admin, "/roles", {"nombre": "Prueba", "permisos": ["usuarios.ver", "sistema.destruir"]})
    rol = database.obtener_rol_por_nombre("Prueba", db_path)
    assert database.permisos_de_rol(rol["id"], db_path) == {"usuarios.ver"}


def test_cp19_eliminar_rol_sin_usuarios(admin, post, db_path):
    rol_id = database.crear_rol("Temporal", db_path=db_path)
    post(admin, f"/roles/{rol_id}/eliminar")
    assert database.obtener_rol(rol_id, db_path) is None


def test_cp19_no_se_elimina_rol_con_usuarios_ni_de_sistema(admin, post, db_path):
    consultor = database.obtener_rol_por_nombre(database.ROL_CONSULTOR, db_path)
    rol_admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, db_path)
    post(admin, f"/roles/{consultor['id']}/eliminar")
    post(admin, f"/roles/{rol_admin['id']}/eliminar")
    assert database.obtener_rol(consultor["id"], db_path)
    assert database.obtener_rol(rol_admin["id"], db_path)
