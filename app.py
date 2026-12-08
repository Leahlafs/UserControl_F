"""
UserControl - Sistema web de gestión de usuarios.

Versión 2.0
Universidad Federico Henríquez y Carvajal (UFHEC)
Práctica final - Método Evolutivo de Ingeniería de Software.
Responsable de integración en el repositorio: Oscar (rama feature/backend).

Cambios respecto a la versión 1.0
---------------------------------
Correcciones:
  BUG-001  Correos duplicados: se verifica la existencia del correo (sin
           distinguir mayúsculas) y la base de datos tiene un índice único.
  BUG-002  Formato de correo: se valida con una expresión regular.
  BUG-003  Contraseñas cortas: se exige un mínimo de 8 caracteres.
Nuevas funciones:
  Inicio y cierre de sesión, edición, eliminación y búsqueda de usuarios,
  roles y permisos, activación y desactivación de cuentas, dashboard mejorado
  y protección CSRF de los formularios.
"""

import os
import re
import secrets
from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import database

APP_NOMBRE = "UserControl"
APP_VERSION = "2.0.0"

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
LONGITUD_MIN_PASSWORD = 8
LONGITUD_MAX_PASSWORD = 128
LONGITUD_MAX_ROL = 40

# Corrección BUG-002: usuario@dominio.ext (al menos un punto y extensión de 2+ letras).
PATRON_CORREO = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
PATRON_TELEFONO = re.compile(r"^[0-9+()\-\s]{7,20}$")

# Vistas accesibles sin iniciar sesión.
VISTAS_PUBLICAS = {"login", "configuracion_inicial", "acerca", "static"}


# ----------------------------------------------------------------------
# Validación
# ----------------------------------------------------------------------
def validar_usuario(datos, db_path, modo="crear", usuario_id=None):
    """
    Valida los datos del formulario de usuario.

    modo="crear":  la contraseña es obligatoria.
    modo="editar": la contraseña es opcional (solo se cambia si se escribe).
    Devuelve {campo: mensaje}. Si está vacío, los datos son válidos.
    """
    errores = {}

    nombre = datos.get("nombre", "").strip()
    correo = datos.get("correo", "").strip()
    telefono = datos.get("telefono", "").strip()
    password = datos.get("password", "")
    confirmar = datos.get("confirmar_password", "")

    if not nombre:
        errores["nombre"] = "El nombre completo es obligatorio."
    elif len(nombre) > LONGITUD_MAX_NOMBRE:
        errores["nombre"] = f"El nombre no puede superar {LONGITUD_MAX_NOMBRE} caracteres."

    if not correo:
        errores["correo"] = "El correo electrónico es obligatorio."
    elif len(correo) > LONGITUD_MAX_CORREO:
        errores["correo"] = f"El correo no puede superar {LONGITUD_MAX_CORREO} caracteres."
    elif not PATRON_CORREO.match(correo):  # Corrección BUG-002
        errores["correo"] = "El formato del correo electrónico no es válido (ejemplo: nombre@example.com)."
    elif database.existe_correo(correo, excluir_id=usuario_id, db_path=db_path):  # Corrección BUG-001
        errores["correo"] = "Este correo electrónico ya está registrado."

    if modo == "crear" and not password:
        errores["password"] = "La contraseña es obligatoria."
    elif password and len(password) < LONGITUD_MIN_PASSWORD:  # Corrección BUG-003
        errores["password"] = f"La contraseña debe tener al menos {LONGITUD_MIN_PASSWORD} caracteres."
    elif len(password) > LONGITUD_MAX_PASSWORD:
        errores["password"] = f"La contraseña no puede superar {LONGITUD_MAX_PASSWORD} caracteres."

    if password or modo == "crear":
        if not confirmar:
            errores["confirmar_password"] = "Debe confirmar la contraseña."
        elif password and password != confirmar:
            errores["confirmar_password"] = "Las contraseñas no coinciden."

    if telefono:
        if len(telefono) > LONGITUD_MAX_TELEFONO:
            errores["telefono"] = f"El teléfono no puede superar {LONGITUD_MAX_TELEFONO} caracteres."
        elif not PATRON_TELEFONO.match(telefono):
            errores["telefono"] = "El teléfono solo puede contener números, espacios, +, - y paréntesis."

    rol_id = datos.get("rol_id")
    if rol_id not in (None, ""):
        if not str(rol_id).isdigit() or not database.obtener_rol(int(rol_id), db_path):
            errores["rol_id"] = "Seleccione un rol válido."

    return errores


def _clave_secreta():
    """Usa USERCONTROL_SECRET_KEY o una clave local persistente (instance/, ignorada por Git)."""
    clave = os.environ.get("USERCONTROL_SECRET_KEY")
    if clave:
        return clave
    ruta = os.path.join(database.BASE_DIR, "instance", "secret_key")
    try:
        with open(ruta, encoding="utf-8") as f:
            clave = f.read().strip()
    except OSError:
        clave = ""
    if not clave:
        clave = secrets.token_hex(32)
        try:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(clave)
        except OSError:
            pass
    return clave


def _destino_seguro(destino):
    """Evita redirecciones abiertas: solo rutas internas."""
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        return destino
    return None


# ----------------------------------------------------------------------
# Aplicación
# ----------------------------------------------------------------------
def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=None,
        DATABASE=os.environ.get("USERCONTROL_DB") or database.DEFAULT_DB_PATH,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        JSON_AS_ASCII=False,
    )
    if config:
        app.config.update(config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _clave_secreta()

    database.init_db(app.config["DATABASE"])

    def db():
        return app.config["DATABASE"]

    # ------------------------------------------------------------------
    # Sesión, permisos y CSRF
    # ------------------------------------------------------------------
    def token_csrf():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_urlsafe(32)
        return session["_csrf"]

    def puede(permiso):
        return bool(g.get("usuario")) and permiso in g.get("permisos", set())

    def iniciar_sesion(usuario):
        session.clear()
        session.permanent = True
        session["usuario_id"] = usuario["id"]
        token_csrf()
        database.registrar_acceso(usuario["id"], db())

    @app.before_request
    def cargar_contexto():
        g.usuario = None
        g.permisos = set()
        usuario_id = session.get("usuario_id")
        if usuario_id:
            usuario = database.obtener_usuario(usuario_id, db())
            if usuario and usuario["activo"]:
                g.usuario = usuario
                g.permisos = database.permisos_de_rol(usuario["rol_id"], db())
            else:
                # Usuario eliminado o desactivado: se cierra su sesión.
                session.pop("usuario_id", None)

        if request.method == "POST":
            enviado = request.form.get("csrf_token", "") or request.headers.get("X-CSRF-Token", "")
            esperado = session.get("_csrf", "")
            if not esperado or not secrets.compare_digest(enviado, esperado):
                abort(400, description="El formulario expiró o no es válido. Recargue la página e inténtelo de nuevo.")

        if request.endpoint == "static":
            return None
        sin_admin = database.contar_administradores_activos(db()) == 0
        if sin_admin and request.endpoint not in ("configuracion_inicial", "acerca"):
            return redirect(url_for("configuracion_inicial"))
        if g.usuario is None and request.endpoint not in VISTAS_PUBLICAS:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Debe iniciar sesión."}), 401
            if request.endpoint is not None:
                flash("Inicie sesión para continuar.", "info")
                return redirect(url_for("login", next=request.full_path.rstrip("?")))
        return None

    @app.after_request
    def cabeceras_seguridad(respuesta):
        if request.endpoint != "static":
            # Evita que el botón "Atrás" muestre páginas protegidas tras cerrar sesión.
            respuesta.headers["Cache-Control"] = "no-store"
        respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")
        respuesta.headers.setdefault("X-Frame-Options", "DENY")
        respuesta.headers.setdefault("Referrer-Policy", "same-origin")
        return respuesta

    def permiso_requerido(permiso):
        def decorador(vista):
            @wraps(vista)
            def envoltura(*args, **kwargs):
                if not puede(permiso):
                    abort(403)
                return vista(*args, **kwargs)

            return envoltura

        return decorador

    # Disponibles también dentro de las macros importadas.
    app.jinja_env.globals.update(csrf_token=token_csrf, puede=puede)

    @app.context_processor
    def variables_globales():
        return {
            "app_nombre": APP_NOMBRE,
            "app_version": APP_VERSION,
            "academico": INFO_ACADEMICA,
            "usuario_actual": g.get("usuario"),
            "total_usuarios_global": database.contar_usuarios(db()) if g.get("usuario") else 0,
            "min_password": LONGITUD_MIN_PASSWORD,
        }

    def datos_formulario():
        return {
            "nombre": request.form.get("nombre", ""),
            "correo": request.form.get("correo", ""),
            "telefono": request.form.get("telefono", ""),
            "password": request.form.get("password", ""),
            "confirmar_password": request.form.get("confirmar_password", ""),
            "rol_id": request.form.get("rol_id", ""),
        }

    def sin_contrasenas(datos):
        return {k: v for k, v in datos.items() if "password" not in k}

    # ------------------------------------------------------------------
    # Configuración inicial (primer administrador)
    # ------------------------------------------------------------------
    @app.route("/configuracion-inicial", methods=["GET", "POST"])
    def configuracion_inicial():
        if database.contar_administradores_activos(db()) > 0:
            return redirect(url_for("dashboard" if g.usuario else "login"))
        datos, errores = {}, {}
        if request.method == "POST":
            datos = datos_formulario()
            datos["rol_id"] = ""
            errores = validar_usuario(datos, db(), modo="crear")
            if not errores:
                admin = database.obtener_rol_por_nombre(database.ROL_ADMIN, db())
                nuevo_id = database.crear_usuario(
                    nombre=datos["nombre"].strip(),
                    correo=datos["correo"],
                    telefono=datos["telefono"].strip(),
                    password_hash=generate_password_hash(datos["password"]),
                    rol_id=admin["id"],
                    db_path=db(),
                )
                iniciar_sesion(database.obtener_usuario(nuevo_id, db()))
                flash("Cuenta de administrador creada. ¡Bienvenido a UserControl!", "success")
                return redirect(url_for("dashboard"))
            flash("Revise los campos marcados antes de continuar.", "error")
        return render_template(
            "configuracion_inicial.html", datos=sin_contrasenas(datos), errores=errores
        ), (400 if errores else 200)

    # ------------------------------------------------------------------
    # Inicio y cierre de sesión
    # ------------------------------------------------------------------
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.usuario:
            return redirect(url_for("dashboard"))
        destino = _destino_seguro(request.values.get("next"))
        correo = ""
        if request.method == "POST":
            correo = request.form.get("correo", "").strip()
            password = request.form.get("password", "")
            usuario = database.obtener_usuario_por_correo(correo, db()) if correo else None
            if not correo or not password:
                flash("Escriba su correo y su contraseña.", "error")
            elif not usuario or not check_password_hash(usuario["password_hash"], password):
                flash("Correo o contraseña incorrectos.", "error")
            elif not usuario["activo"]:
                flash("Su cuenta está desactivada. Contacte a un administrador.", "error")
            else:
                iniciar_sesion(usuario)
                flash(f"Bienvenido, {usuario['nombre']}.", "success")
                return redirect(destino or url_for("dashboard"))
            return render_template("login.html", correo=correo, destino=destino), 401
        return render_template("login.html", correo=correo, destino=destino)

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        flash("Sesión cerrada correctamente.", "success")
        return redirect(url_for("login"))

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    @app.route("/")
    def dashboard():
        estadisticas = database.obtener_estadisticas(db())
        recientes = database.obtener_usuarios(db(), limite=5) if puede("usuarios.ver") else []
        duplicados = database.correos_duplicados(db()) if puede("usuarios.editar") else []
        return render_template(
            "dashboard.html",
            pagina="dashboard",
            estadisticas=estadisticas,
            recientes=recientes,
            duplicados=duplicados,
        )

    # ------------------------------------------------------------------
    # Usuarios: listado y búsqueda
    # ------------------------------------------------------------------
    @app.route("/usuarios")
    @permiso_requerido("usuarios.ver")
    def usuarios():
        filtros = {
            "q": request.args.get("q", "").strip()[:100],
            "rol": request.args.get("rol", ""),
            "estado": request.args.get("estado", ""),
        }
        rol_id = int(filtros["rol"]) if filtros["rol"].isdigit() else None
        estado = filtros["estado"] if filtros["estado"] in ("activos", "inactivos") else None
        lista = database.obtener_usuarios(db(), busqueda=filtros["q"] or None, rol_id=rol_id, estado=estado)
        return render_template(
            "usuarios.html",
            pagina="usuarios",
            usuarios=lista,
            filtros=filtros,
            filtrando=bool(filtros["q"] or rol_id or estado),
            roles=database.obtener_roles(db()),
            total=database.contar_usuarios(db()),
        )

    # ------------------------------------------------------------------
    # Usuarios: crear
    # ------------------------------------------------------------------
    @app.route("/usuarios/nuevo", methods=["GET", "POST"])
    @permiso_requerido("usuarios.crear")
    def usuario_nuevo():
        roles = database.obtener_roles(db())
        rol_defecto = database.obtener_rol_por_nombre(database.ROL_POR_DEFECTO, db())
        if request.method == "GET":
            return render_template(
                "usuario_form.html", pagina="nuevo", modo="crear", datos={"rol_id": rol_defecto["id"]},
                errores={}, roles=roles, usuario=None,
            )
        datos = datos_formulario()
        if not puede("roles.gestionar"):
            datos["rol_id"] = str(rol_defecto["id"])  # sin permiso, siempre el rol por defecto
        errores = validar_usuario(datos, db(), modo="crear")
        if errores:
            flash("Revise los campos marcados antes de continuar.", "error")
            return render_template(
                "usuario_form.html", pagina="nuevo", modo="crear", datos=sin_contrasenas(datos),
                errores=errores, roles=roles, usuario=None,
            ), 400
        database.crear_usuario(
            nombre=datos["nombre"].strip(),
            correo=datos["correo"],
            telefono=datos["telefono"].strip(),
            password_hash=generate_password_hash(datos["password"]),
            rol_id=int(datos["rol_id"]) if datos["rol_id"] else rol_defecto["id"],
            db_path=db(),
        )
        flash(f"Usuario «{datos['nombre'].strip()}» registrado correctamente.", "success")
        return redirect(url_for("usuarios"))

    @app.route("/registro")
    def registro():
        """Ruta de la v1.0, conservada por compatibilidad."""
        return redirect(url_for("usuario_nuevo"))

    # ------------------------------------------------------------------
    # Usuarios: editar
    # ------------------------------------------------------------------
    @app.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
    @permiso_requerido("usuarios.editar")
    def usuario_editar(usuario_id):
        usuario = database.obtener_usuario(usuario_id, db()) or abort(404)
        roles = database.obtener_roles(db())
        if request.method == "GET":
            return render_template(
                "usuario_form.html", pagina="usuarios", modo="editar", datos=usuario,
                errores={}, roles=roles, usuario=usuario,
            )
        datos = datos_formulario()
        if not puede("roles.gestionar"):
            datos["rol_id"] = str(usuario["rol_id"])
        errores = validar_usuario(datos, db(), modo="editar", usuario_id=usuario_id)

        # No se puede dejar el sistema sin administradores activos.
        rol_nuevo = database.obtener_rol(int(datos["rol_id"]), db()) if datos["rol_id"].isdigit() else None
        deja_de_ser_admin = (
            usuario["rol"] == database.ROL_ADMIN and rol_nuevo and rol_nuevo["nombre"] != database.ROL_ADMIN
        )
        if deja_de_ser_admin and usuario["activo"] and database.contar_administradores_activos(db(), excluir_id=usuario_id) == 0:
            errores["rol_id"] = "Debe existir al menos un administrador activo."

        if errores:
            flash("Revise los campos marcados antes de continuar.", "error")
            return render_template(
                "usuario_form.html", pagina="usuarios", modo="editar", datos=sin_contrasenas(datos),
                errores=errores, roles=roles, usuario=usuario,
            ), 400
        database.actualizar_usuario(
            usuario_id,
            nombre=datos["nombre"].strip(),
            correo=datos["correo"],
            telefono=datos["telefono"].strip(),
            rol_id=int(datos["rol_id"]) if datos["rol_id"] else None,
            password_hash=generate_password_hash(datos["password"]) if datos["password"] else None,
            db_path=db(),
        )
        flash(f"Usuario «{datos['nombre'].strip()}» actualizado correctamente.", "success")
        return redirect(url_for("usuarios"))

    # ------------------------------------------------------------------
    # Usuarios: activar / desactivar
    # ------------------------------------------------------------------
    @app.route("/usuarios/<int:usuario_id>/estado", methods=["POST"])
    @permiso_requerido("usuarios.estado")
    def usuario_estado(usuario_id):
        usuario = database.obtener_usuario(usuario_id, db()) or abort(404)
        destino = _destino_seguro(request.form.get("next")) or url_for("usuarios")
        activar = not usuario["activo"]
        if not activar and usuario_id == g.usuario["id"]:
            flash("No puede desactivar su propia cuenta.", "error")
        elif (
            not activar
            and usuario["rol"] == database.ROL_ADMIN
            and database.contar_administradores_activos(db(), excluir_id=usuario_id) == 0
        ):
            flash("No puede desactivar al último administrador activo.", "error")
        else:
            database.cambiar_estado(usuario_id, activar, db())
            flash(f"Usuario «{usuario['nombre']}» {'activado' if activar else 'desactivado'}.", "success")
        return redirect(destino)

    # ------------------------------------------------------------------
    # Usuarios: eliminar
    # ------------------------------------------------------------------
    @app.route("/usuarios/<int:usuario_id>/eliminar", methods=["POST"])
    @permiso_requerido("usuarios.eliminar")
    def usuario_eliminar(usuario_id):
        usuario = database.obtener_usuario(usuario_id, db()) or abort(404)
        if usuario_id == g.usuario["id"]:
            flash("No puede eliminar su propia cuenta.", "error")
        elif usuario["rol"] == database.ROL_ADMIN and usuario["activo"] and database.contar_administradores_activos(db(), excluir_id=usuario_id) == 0:
            flash("No puede eliminar al último administrador activo.", "error")
        else:
            database.eliminar_usuario(usuario_id, db())
            flash(f"Usuario «{usuario['nombre']}» eliminado.", "success")
        return redirect(_destino_seguro(request.form.get("next")) or url_for("usuarios"))

    # ------------------------------------------------------------------
    # Roles y permisos
    # ------------------------------------------------------------------
    @app.route("/roles", methods=["GET", "POST"])
    @permiso_requerido("roles.gestionar")
    def roles():
        errores, datos = {}, {}
        if request.method == "POST":
            datos = {"nombre": request.form.get("nombre", "").strip(), "descripcion": request.form.get("descripcion", "").strip()}
            if not datos["nombre"]:
                errores["nombre"] = "El nombre del rol es obligatorio."
            elif len(datos["nombre"]) > LONGITUD_MAX_ROL:
                errores["nombre"] = f"El nombre no puede superar {LONGITUD_MAX_ROL} caracteres."
            elif database.obtener_rol_por_nombre(datos["nombre"], db()):
                errores["nombre"] = "Ya existe un rol con ese nombre."
            if not errores:
                database.crear_rol(datos["nombre"], datos["descripcion"], request.form.getlist("permisos"), db())
                flash(f"Rol «{datos['nombre']}» creado.", "success")
                return redirect(url_for("roles"))
            flash("Revise los datos del nuevo rol.", "error")
        return render_template(
            "roles.html", pagina="roles", roles=database.obtener_roles(db()),
            permisos=database.obtener_permisos(db()), errores=errores, datos=datos,
        ), (400 if errores else 200)

    @app.route("/roles/<int:rol_id>/permisos", methods=["POST"])
    @permiso_requerido("roles.gestionar")
    def rol_permisos(rol_id):
        rol = database.obtener_rol(rol_id, db()) or abort(404)
        if database.actualizar_permisos_rol(rol_id, request.form.getlist("permisos"), db()):
            flash(f"Permisos del rol «{rol['nombre']}» actualizados.", "success")
        else:
            flash(f"El rol «{rol['nombre']}» es del sistema y conserva todos los permisos.", "error")
        return redirect(url_for("roles"))

    @app.route("/roles/<int:rol_id>/eliminar", methods=["POST"])
    @permiso_requerido("roles.gestionar")
    def rol_eliminar(rol_id):
        rol = database.obtener_rol(rol_id, db()) or abort(404)
        if database.eliminar_rol(rol_id, db()):
            flash(f"Rol «{rol['nombre']}» eliminado.", "success")
        else:
            flash("Solo se pueden eliminar roles que no sean del sistema y no tengan usuarios asignados.", "error")
        return redirect(url_for("roles"))

    # ------------------------------------------------------------------
    # Información del proyecto
    # ------------------------------------------------------------------
    @app.route("/acerca")
    def acerca():
        return render_template("acerca.html", pagina="acerca")

    # ------------------------------------------------------------------
    # API JSON
    # ------------------------------------------------------------------
    @app.route("/api/estadisticas")
    def api_estadisticas():
        datos = database.obtener_estadisticas(db())
        datos.pop("ultimos_accesos", None)
        return jsonify(datos)

    @app.route("/api/usuarios")
    @permiso_requerido("usuarios.ver")
    def api_usuarios():
        lista = database.obtener_usuarios(db(), busqueda=request.args.get("q") or None)
        for usuario in lista:
            usuario.pop("password_hash", None)  # nunca se expone el hash
            usuario["activo"] = bool(usuario["activo"])
        return jsonify({"total": len(lista), "usuarios": lista})

    # ------------------------------------------------------------------
    # Errores
    # ------------------------------------------------------------------
    @app.errorhandler(400)
    def solicitud_invalida(error):
        return render_template("error.html", pagina=None, codigo=400, titulo="Solicitud no válida",
                               mensaje=getattr(error, "description", "")), 400

    @app.errorhandler(403)
    def prohibido(_error):
        return render_template("error.html", pagina=None, codigo=403, titulo="Acceso denegado",
                               mensaje="Su rol no tiene permiso para realizar esta acción."), 403

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("error.html", pagina=None, codigo=404, titulo="La página solicitada no existe",
                               mensaje="Verifique la dirección o regrese al panel principal."), 404

    return app


if __name__ == "__main__":
    aplicacion = create_app()
    host = os.environ.get("USERCONTROL_HOST", "127.0.0.1")
    puerto = int(os.environ.get("USERCONTROL_PORT", "5000"))
    print(f"\n  {APP_NOMBRE} v{APP_VERSION} disponible en http://{host}:{puerto}\n")
    aplicacion.run(host=host, port=puerto, debug=os.environ.get("USERCONTROL_DEBUG") == "1")
