# Historial de cambios · UserControl

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
[versionado semántico](https://semver.org/lang/es/).

## [2.0.0] - 2026-12-07

Versión desarrollada con la autorización de la líder del proyecto, sobre la misma base de
código de la versión 1.0.

### Corregido
- **BUG-001**: ya no se permiten correos duplicados. La comparación no distingue mayúsculas,
  aplica también al editar y la base de datos tiene un índice único.
- **BUG-002**: se valida el formato del correo electrónico en el servidor y en el navegador.
- **BUG-003**: la contraseña debe tener al menos 8 caracteres.

### Agregado
- Inicio y cierre de sesión con sesiones firmadas (duración de 8 horas).
- Configuración inicial: si no hay administradores, se solicita crear el primero.
- Edición de usuarios (datos, rol y contraseña opcional).
- Eliminación de usuarios con diálogo de confirmación.
- Búsqueda por nombre, correo o teléfono y filtros por rol y estado.
- Roles y permisos: Administrador (sistema), Supervisor y Consultor, roles personalizados
  y edición de permisos por rol.
- Activación y desactivación de usuarios; las cuentas inactivas no pueden iniciar sesión
  y su sesión abierta se cierra.
- Dashboard mejorado: activos, inactivos, accesos del día, distribución por rol, últimos
  accesos y aviso de correos duplicados heredados de la v1.0.
- Protección CSRF en todos los formularios.
- Páginas de error 400, 403 y 404.
- Migración automática de bases de datos de la v1.0 (los usuarios existentes pasan a
  Consultor y quedan activos).
- Pruebas automatizadas de autenticación, gestión de usuarios, roles, búsqueda y migración.

### Cambiado
- El registro de usuarios pasa a `/usuarios/nuevo` y requiere el permiso `usuarios.crear`
  (`/registro` redirige a la nueva ruta).
- Las pruebas de BUG-001 a BUG-003 ya no están marcadas como `xfail`: deben pasar.
- `database.py --demo` ya no duplica usuarios si se ejecuta varias veces e incluye un
  administrador de demostración.
- La clave de sesión se guarda en `instance/secret_key` (excluida de Git) para que las
  sesiones sobrevivan a un reinicio.

### Eliminado
- Plantillas `registro.html` y `404.html` (reemplazadas por `usuario_form.html` y `error.html`).

## [1.0.0] - 2026-12-07

### Agregado
- Dashboard con tarjetas de estadísticas, gráfico semanal, resumen del sistema y registros recientes.
- Formulario de registro de usuarios con teléfono opcional y confirmación de contraseña.
- Listado de usuarios ordenado del más reciente al más antiguo.
- Contador de usuarios con actualización automática (`/api/estadisticas`).
- Validación de campos obligatorios en cliente y servidor.
- Almacenamiento de contraseñas mediante hash (Werkzeug).
- Base de datos SQLite con inicialización automática y datos de demostración ficticios.
- Página "Acerca del proyecto" con información académica de la UFHEC.
- Interfaz adaptable con menú lateral, iconos SVG y animaciones.
- Pruebas automatizadas con Pytest, plan de pruebas y registro de errores.
- Script `iniciar.bat` para Windows.
- Documentación e instrucciones por integrante.

### Errores conocidos (intencionales)
- BUG-001: se permiten correos duplicados.
- BUG-002: se permiten correos con formato incorrecto.
- BUG-003: se permiten contraseñas demasiado cortas.
