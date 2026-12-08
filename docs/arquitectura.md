# Arquitectura · UserControl v2.0

> Documento redactado con asistencia de IA. Publicado y revisado por Omar Durán
> (rama `docs/documentacion`).

## 1. Visión general

Aplicación web monolítica de tres capas con Flask y SQLite. La versión 2.0 conserva la
estructura de la 1.0 y añade autenticación, autorización por roles y nuevas operaciones.

```
┌─────────────────────────────────────────────────────────────────┐
│  Navegador                                                      │
│  HTML5 (templates/) · CSS3 (static/css) · JavaScript (static/js)│
└───────────────────────────────┬─────────────────────────────────┘
                                │ HTTP · cookie de sesión firmada
┌───────────────────────────────▼─────────────────────────────────┐
│  Capa de aplicación · app.py (Flask)                            │
│  before_request: sesión → usuario → permisos → CSRF             │
│  Rutas · validar_usuario() · hash · plantillas Jinja2 · API JSON│
└───────────────────────────────┬─────────────────────────────────┘
                                │ funciones Python
┌───────────────────────────────▼─────────────────────────────────┐
│  Capa de datos · database.py                                    │
│  Esquema y migración · usuarios · roles · permisos · estadísticas│
└───────────────────────────────┬─────────────────────────────────┘
                                │
                        usercontrol.db (SQLite)
```

## 2. Componentes

| Componente | Archivo(s) | Responsabilidad |
|---|---|---|
| Fábrica de la aplicación | `app.py` → `create_app()` | Configuración, inicialización de la base y registro de rutas. |
| Contexto de seguridad | `app.py` → `cargar_contexto()` | Carga el usuario en sesión, sus permisos, valida el token CSRF y redirige al login o a la configuración inicial. |
| Autorización | `app.py` → `permiso_requerido()`, `puede()` | Protege rutas y muestra u oculta acciones según el rol. |
| Validación | `app.py` → `validar_usuario()` | Obligatorios, formato de correo, unicidad, longitud de contraseña, teléfono y rol. |
| Acceso a datos | `database.py` | Esquema, migración desde v1.0, usuarios, roles, permisos, estadísticas y datos demo. |
| Plantillas | `templates/` | `base.html` (layout con sesión), `auth_base.html` (acceso), `login.html`, `configuracion_inicial.html`, `dashboard.html`, `usuarios.html`, `usuario_form.html`, `roles.html`, `acerca.html`, `error.html`, `macros.html`. |
| Estilos | `static/css/styles.css` | Identidad visual, componentes, animaciones, diseño adaptable. |
| Recursos gráficos | `static/img/` | Logotipo, favicon y sprite de iconos SVG. |
| Comportamiento | `static/js/main.js` | Menú móvil, mensajes, contadores, validación en cliente, diálogo de confirmación y filtros. |
| Pruebas | `tests/`, `pytest.ini` | Pruebas automatizadas con base temporal. |

## 3. Rutas

| Método | Ruta | Permiso | Descripción |
|---|---|---|---|
| GET, POST | `/configuracion-inicial` | Público (solo sin administradores) | Crea el primer administrador. |
| GET, POST | `/login` | Público | Inicio de sesión. |
| POST | `/logout` | Sesión | Cierre de sesión. |
| GET | `/` | Sesión | Dashboard. |
| GET | `/usuarios?q=&rol=&estado=` | `usuarios.ver` | Listado, búsqueda y filtros. |
| GET, POST | `/usuarios/nuevo` | `usuarios.crear` | Registro (asignar rol requiere `roles.gestionar`). |
| GET | `/registro` | Sesión | Redirige a `/usuarios/nuevo` (compatibilidad v1.0). |
| GET, POST | `/usuarios/<id>/editar` | `usuarios.editar` | Edición. |
| POST | `/usuarios/<id>/estado` | `usuarios.estado` | Activa o desactiva. |
| POST | `/usuarios/<id>/eliminar` | `usuarios.eliminar` | Elimina. |
| GET, POST | `/roles` | `roles.gestionar` | Lista roles y crea roles nuevos. |
| POST | `/roles/<id>/permisos` | `roles.gestionar` | Actualiza permisos de un rol. |
| POST | `/roles/<id>/eliminar` | `roles.gestionar` | Elimina un rol sin usuarios. |
| GET | `/acerca` | Público | Información académica. |
| GET | `/api/estadisticas` | Sesión | Métricas (JSON); 401 sin sesión. |
| GET | `/api/usuarios?q=` | `usuarios.ver` | Usuarios sin `password_hash` (JSON). |

Errores: 400 (CSRF o solicitud inválida), 403 (sin permiso), 404 (no existe), 405 (método no permitido).

## 4. Modelo de datos

```
roles (1) ──< usuarios          roles (1) ──< rol_permisos >── (1) permisos
```

| Tabla | Columnas principales |
|---|---|
| `usuarios` | `id`, `nombre`, `correo` (índice único sobre `lower(correo)`), `telefono`, `password_hash`, `fecha_registro`, `rol_id` → `roles.id`, `activo` (1/0), `ultimo_acceso`, `fecha_actualizacion` |
| `roles` | `id`, `nombre` (único), `descripcion`, `es_sistema` |
| `permisos` | `id`, `codigo` (único), `descripcion` |
| `rol_permisos` | `rol_id`, `permiso_id` (clave compuesta, borrado en cascada) |

### Migración desde la versión 1.0

`init_db()` es idempotente y se ejecuta al iniciar la aplicación:

1. Crea las tablas que falten.
2. Agrega a `usuarios` las columnas nuevas (`ALTER TABLE ... ADD COLUMN`).
3. Inserta los permisos y los roles iniciales.
4. Asigna el rol Consultor y el estado activo a los usuarios sin rol.
5. Normaliza los correos a minúsculas cuando no genera conflictos.
6. Crea el índice único de correo **solo si no hay duplicados**; si los hay (datos de
   BUG-001), el dashboard los muestra para que el administrador los corrija.

## 5. Flujo de una petición protegida

```
Petición → before_request
   ├─ ¿POST sin token CSRF válido? ──────────────► 400
   ├─ ¿No hay administrador activo? ─────────────► /configuracion-inicial
   ├─ ¿Sin sesión y ruta no pública? ────────────► /login?next=...  (API: 401 JSON)
   └─ Vista con @permiso_requerido
         ├─ sin permiso ──────────────────────────► 403
         └─ con permiso → validar → database → plantilla / redirección + mensaje
after_request → Cache-Control: no-store, X-Frame-Options, X-Content-Type-Options
```

## 6. Seguridad

| Medida | Implementación |
|---|---|
| Contraseñas | Hash scrypt (Werkzeug 3); mínimo 8 caracteres. |
| Sesión | Cookie firmada, `HttpOnly`, `SameSite=Lax`, 8 horas; se regenera al iniciar sesión. |
| Clave secreta | `USERCONTROL_SECRET_KEY` o archivo `instance/secret_key` generado localmente (excluido de Git). |
| CSRF | Token por sesión en todos los formularios POST; verificación con `secrets.compare_digest`. |
| Autorización | Permisos verificados en el servidor; ocultar botones es solo una ayuda visual. |
| Enumeración de cuentas | Mismo mensaje para correo inexistente y contraseña incorrecta. |
| Redirecciones | `next` solo acepta rutas internas. |
| Inyección SQL | Consultas parametrizadas. |
| XSS | Escape automático de Jinja2. |
| Caché y clickjacking | `Cache-Control: no-store`, `X-Frame-Options: DENY`. |
| Integridad | No se puede eliminar o desactivar la propia cuenta ni dejar el sistema sin administradores. |

## 7. Configuración

| Variable de entorno | Valor por defecto | Uso |
|---|---|---|
| `USERCONTROL_DB` | `usercontrol.db` en la carpeta del proyecto | Ruta de la base de datos (también la usa `database.py`). |
| `USERCONTROL_SECRET_KEY` | `instance/secret_key` | Clave para firmar la sesión. |
| `USERCONTROL_HOST` | `127.0.0.1` | Interfaz de red. |
| `USERCONTROL_PORT` | `5000` | Puerto. |
| `USERCONTROL_DEBUG` | desactivado | `1` activa el modo depuración. |
