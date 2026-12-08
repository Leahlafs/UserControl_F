"""
Pruebas de edición, eliminación y activación/desactivación de usuarios (v2.0).

Casos (ver docs/plan_pruebas.md):
  CP-14 Editar usuario
  CP-16 Eliminar usuario
  CP-17 Activar y desactivar usuario
"""

from werkzeug.security import check_password_hash

import database


def datos_edicion(**cambios):
    datos = {
        "nombre": "Consultor Editado", "correo": "consultor@example.com", "telefono": "809-555-1234",
        "password": "", "confirmar_password": "", "rol_id": "",
    }
    datos.update(cambios)
    return datos


# ---------------------------------------------------------------- CP-14 editar
def test_cp14_formulario_de_edicion_muestra_datos(admin, ids):
    html = admin.get(f"/usuarios/{ids['consultor']}/editar").get_data(as_text=True)
    assert 'value="Consultor Prueba"' in html
    assert 'value="consultor@example.com"' in html


def test_cp14_editar_datos_basicos(admin, post, ids, db_path):
    respuesta = post(admin, f"/usuarios/{ids['consultor']}/editar", datos_edicion())
    assert respuesta.status_code == 302
    usuario = database.obtener_usuario(ids["consultor"], db_path)
    assert usuario["nombre"] == "Consultor Editado"
    assert usuario["telefono"] == "809-555-1234"
    assert usuario["fecha_actualizacion"]


def test_cp14_editar_sin_contrasena_conserva_la_anterior(admin, post, ids, db_path):
    post(admin, f"/usuarios/{ids['consultor']}/editar", datos_edicion())
    assert check_password_hash(database.obtener_usuario(ids["consultor"], db_path)["password_hash"], "Consul12345")


def test_cp14_editar_cambia_contrasena(admin, post, ids, db_path):
    post(admin, f"/usuarios/{ids['consultor']}/editar", datos_edicion(password="NuevaClave99", confirmar_password="NuevaClave99"))
    assert check_password_hash(database.obtener_usuario(ids["consultor"], db_path)["password_hash"], "NuevaClave99")


def test_cp14_editar_cambia_rol(admin, post, ids, db_path):
    supervisor = database.obtener_rol_por_nombre(database.ROL_SUPERVISOR, db_path)
    post(admin, f"/usuarios/{ids['consultor']}/editar", datos_edicion(rol_id=str(supervisor["id"])))
    assert database.obtener_usuario(ids["consultor"], db_path)["rol"] == database.ROL_SUPERVISOR


def test_cp14_editar_conserva_su_propio_correo(admin, post, ids):
    respuesta = post(admin, f"/usuarios/{ids['consultor']}/editar", datos_edicion(correo="CONSULTOR@example.com"))
    assert respuesta.status_code == 302


def test_cp14_editar_usuario_inexistente(admin):
    assert admin.get("/usuarios/9999/editar").status_code == 404


def test_cp14_no_se_puede_quitar_el_rol_al_ultimo_administrador(admin, post, ids, db_path):
    consultor = database.obtener_rol_por_nombre(database.ROL_CONSULTOR, db_path)
    respuesta = post(admin, f"/usuarios/{ids['admin']}/editar", {
        "nombre": "Admin Prueba", "correo": "admin@example.com", "telefono": "",
        "password": "", "confirmar_password": "", "rol_id": str(consultor["id"]),
    })
    assert respuesta.status_code == 400
    assert "Debe existir al menos un administrador activo." in respuesta.get_data(as_text=True)
    assert database.obtener_usuario(ids["admin"], db_path)["rol"] == database.ROL_ADMIN


# ---------------------------------------------------------------- CP-16 eliminar
def test_cp16_eliminar_usuario(admin, post, ids, db_path):
    respuesta = post(admin, f"/usuarios/{ids['consultor']}/eliminar", seguir=True)
    assert "eliminado" in respuesta.get_data(as_text=True)
    assert database.obtener_usuario(ids["consultor"], db_path) is None


def test_cp16_no_puede_eliminarse_a_si_mismo(admin, post, ids, db_path):
    respuesta = post(admin, f"/usuarios/{ids['admin']}/eliminar", seguir=True)
    assert "No puede eliminar su propia cuenta." in respuesta.get_data(as_text=True)
    assert database.obtener_usuario(ids["admin"], db_path) is not None


def test_cp16_eliminar_requiere_post(admin, ids):
    assert admin.get(f"/usuarios/{ids['consultor']}/eliminar").status_code == 405


def test_cp16_eliminar_inexistente(admin, post):
    assert post(admin, "/usuarios/9999/eliminar").status_code == 404


# ---------------------------------------------------------------- CP-17 activar / desactivar
def test_cp17_desactivar_y_activar(admin, post, ids, db_path):
    post(admin, f"/usuarios/{ids['consultor']}/estado")
    assert database.obtener_usuario(ids["consultor"], db_path)["activo"] == 0

    post(admin, f"/usuarios/{ids['consultor']}/estado")
    assert database.obtener_usuario(ids["consultor"], db_path)["activo"] == 1


def test_cp17_usuario_desactivado_no_puede_iniciar_sesion(admin, client, post, ids, app):
    post(admin, f"/usuarios/{ids['consultor']}/estado")
    otro = app.test_client()
    respuesta = post(otro, "/login", {"correo": "consultor@example.com", "password": "Consul12345"})
    assert respuesta.status_code == 401
    assert "Su cuenta está desactivada." in respuesta.get_data(as_text=True)


def test_cp17_no_puede_desactivarse_a_si_mismo(admin, post, ids, db_path):
    respuesta = post(admin, f"/usuarios/{ids['admin']}/estado", seguir=True)
    assert "No puede desactivar su propia cuenta." in respuesta.get_data(as_text=True)
    assert database.obtener_usuario(ids["admin"], db_path)["activo"] == 1


def test_cp17_no_se_desactiva_al_ultimo_administrador(client, login, post, ids, db_path):
    # El supervisor tiene permiso usuarios.estado, pero no puede dejar el sistema sin administradores.
    login(client, "supervisor")
    respuesta = post(client, f"/usuarios/{ids['admin']}/estado", seguir=True)
    assert "No puede desactivar al último administrador activo." in respuesta.get_data(as_text=True)
    assert database.obtener_usuario(ids["admin"], db_path)["activo"] == 1


def test_cp17_con_dos_administradores_si_se_puede_desactivar_uno(app, admin, post, ids, db_path):
    from werkzeug.security import generate_password_hash

    rol_admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, db_path)["id"]
    segundo = database.crear_usuario(
        "Admin Dos", "admin2@example.com", generate_password_hash("Admin2Clave"), rol_id=rol_admin, db_path=db_path
    )
    post(admin, f"/usuarios/{segundo}/estado")
    assert database.obtener_usuario(segundo, db_path)["activo"] == 0
    assert database.contar_administradores_activos(db_path) == 1
