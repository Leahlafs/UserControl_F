"""
UserControl - Sistema web de registro de usuarios.

Versión 1.0
Universidad Federico Henríquez y Carvajal (UFHEC)
Práctica final - Método Evolutivo de Ingeniería de Software.
Responsable de integración en el repositorio: Oscar (rama feature/backend).

------------------------------------------------------------------------
ERRORES INTENCIONALES DE LA VERSIÓN 1.0 (solo con fines académicos)
------------------------------------------------------------------------
BUG-001  Se permiten correos duplicados (no se verifica si el correo existe).
BUG-002  Se permiten correos con formato incorrecto (solo se exige que no esté vacío).
BUG-003  Se permiten contraseñas demasiado cortas (no se exige longitud mínima).

Estos errores NO deben corregirse hasta que la líder del proyecto autorice
la evolución a la versión 2.0. Ver docs/errores.md.
------------------------------------------------------------------------
"""

import os
import secrets

from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.security import generate_password_hash

import database

APP_NOMBRE = "UserControl"
APP_VERSION = "1.0.0"

INFO_ACADEMICA = {
    "universidad": "Universidad Federico Henríquez y Carvajal",
    "siglas": "UFHEC",
    "asignatura": "Ingeniería de Software",
    "tema": "Método Evolutivo de Ingeniería de Software",
    "actividad": "Práctica final",
    "lider": "Leydi Ana",
    "equipo": [
        {"nombre": "Leydi Ana", "rol": "Líder del proyecto e integración", "rama": "main"},
        {"nombre": "Dionis Ozuna", "rol": "Análisis de requisitos", "rama": "docs/requisitos"},
        {"nombre": "Tibo", "rol": "Diseño de interfaz (UI)", "rama": "feature/diseno-ui"},
        {"nombre": "Odalis", "rol": "Frontend", "rama": "feature/frontend"},
        {"nombre": "Oscar", "rol": "Backend y base de datos", "rama": "feature/backend"},
        {"nombre": "Alonzo", "rol": "Pruebas y validación (QA)", "rama": "test/validacion"},
        {"nombre": "Omar Durán", "rol": "Documentación", "rama": "docs/documentacion"},
    ],
}

LONGITUD_MAX_NOMBRE = 100
LONGITUD_MAX_CORREO = 150
LONGITUD_MAX_TELEFONO = 20


def validar_registro(datos):
    """
    Valida los datos del formulario de registro.

    Devuelve un diccionario {campo: mensaje_de_error}. Si está vacío, los
    datos se consideran válidos.
    """
    errores = {}

    nombre = datos.get("nombre", "").strip()
    correo = datos.get("correo", "").strip()
    telefono = datos.get("telefono", "").strip()
    password = datos.get("password", "")
    confirmar = datos.get("confirmar_password", "")

    # --- Campos obligatorios -------------------------------------------
    if not nombre:
        errores["nombre"] = "El nombre completo es obligatorio."
    elif len(nombre) > LONGITUD_MAX_NOMBRE:
        errores["nombre"] = f"El nombre no puede superar {LONGITUD_MAX_NOMBRE} caracteres."

    if not correo:
        errores["correo"] = "El correo electrónico es obligatorio."
    elif len(correo) > LONGITUD_MAX_CORREO:
        errores["correo"] = f"El correo no puede superar {LONGITUD_MAX_CORREO} caracteres."
    # BUG-002 (intencional, v1.0): no se valida el formato del correo.
    #   Cualquier texto no vacío, por ejemplo "correo-invalido", es aceptado.
    # BUG-001 (intencional, v1.0): no se verifica si el correo ya está registrado.

    if not password:
        errores["password"] = "La contraseña es obligatoria."
    # BUG-003 (intencional, v1.0): no se exige una longitud mínima de contraseña.
    #   Una contraseña de 1 carácter es aceptada.

    if not confirmar:
        errores["confirmar_password"] = "Debe confirmar la contraseña."
    elif password and password != confirmar:
        errores["confirmar_password"] = "Las contraseñas no coinciden."

    if telefono and len(telefono) > LONGITUD_MAX_TELEFONO:
        errores["telefono"] = f"El teléfono no puede superar {LONGITUD_MAX_TELEFONO} caracteres."

    return errores


def create_app(config=None):
    """Fábrica de la aplicación Flask."""
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("USERCONTROL_SECRET_KEY") or secrets.token_hex(32),
        DATABASE=os.environ.get("USERCONTROL_DB") or database.DEFAULT_DB_PATH,
        JSON_AS_ASCII=False,
    )
    if config:
        app.config.update(config)

    # La base de datos se inicializa automáticamente al arrancar.
    database.init_db(app.config["DATABASE"])

    def db():
        return app.config["DATABASE"]

    @app.context_processor
    def variables_globales():
        return {
            "app_nombre": APP_NOMBRE,
            "app_version": APP_VERSION,
            "academico": INFO_ACADEMICA,
            "total_usuarios_global": database.contar_usuarios(db()),
        }

    # ------------------------------------------------------------------
    # Vistas HTML
    # ------------------------------------------------------------------
    @app.route("/")
    def dashboard():
        estadisticas = database.obtener_estadisticas(db())
        recientes = database.obtener_usuarios(db(), limite=5)
        return render_template(
            "dashboard.html",
            pagina="dashboard",
            estadisticas=estadisticas,
            recientes=recientes,
        )

    @app.route("/registro", methods=["GET", "POST"])
    def registro():
        if request.method == "GET":
            return render_template("registro.html", pagina="registro", datos={}, errores={})

        datos = {
            "nombre": request.form.get("nombre", ""),
            "correo": request.form.get("correo", ""),
            "telefono": request.form.get("telefono", ""),
            "password": request.form.get("password", ""),
            "confirmar_password": request.form.get("confirmar_password", ""),
        }
        errores = validar_registro(datos)
        if errores:
            flash("Revise los campos marcados antes de continuar.", "error")
            # Nunca se devuelven las contraseñas al formulario.
            datos_seguros = {k: v for k, v in datos.items() if "password" not in k}
            return (
                render_template(
                    "registro.html",
                    pagina="registro",
                    datos=datos_seguros,
                    errores=errores,
                ),
                400,
            )

        database.crear_usuario(
            nombre=datos["nombre"].strip(),
            correo=datos["correo"].strip(),
            telefono=datos["telefono"].strip(),
            password_hash=generate_password_hash(datos["password"]),
            db_path=db(),
        )
        flash(f"Usuario «{datos['nombre'].strip()}» registrado correctamente.", "success")
        return redirect(url_for("usuarios"))

    @app.route("/usuarios")
    def usuarios():
        lista = database.obtener_usuarios(db())
        return render_template("usuarios.html", pagina="usuarios", usuarios=lista)

    @app.route("/acerca")
    def acerca():
        return render_template("acerca.html", pagina="acerca")

    # ------------------------------------------------------------------
    # API JSON (usada por static/js para refrescar el contador)
    # ------------------------------------------------------------------
    @app.route("/api/estadisticas")
    def api_estadisticas():
        return jsonify(database.obtener_estadisticas(db()))

    @app.route("/api/usuarios")
    def api_usuarios():
        lista = database.obtener_usuarios(db())
        # El hash de la contraseña nunca se expone por la API.
        for usuario in lista:
            usuario.pop("password_hash", None)
        return jsonify({"total": len(lista), "usuarios": lista})

    # ------------------------------------------------------------------
    # Errores
    # ------------------------------------------------------------------
    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("404.html", pagina=None), 404

    return app


if __name__ == "__main__":
    aplicacion = create_app()
    host = os.environ.get("USERCONTROL_HOST", "127.0.0.1")
    puerto = int(os.environ.get("USERCONTROL_PORT", "5000"))
    print(f"\n  {APP_NOMBRE} v{APP_VERSION} disponible en http://{host}:{puerto}\n")
    aplicacion.run(host=host, port=puerto, debug=os.environ.get("USERCONTROL_DEBUG") == "1")
