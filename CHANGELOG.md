# Historial de cambios · UserControl

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
[versionado semántico](https://semver.org/lang/es/).

## [Sin publicar]

### Planificado para 2.0.0 (pendiente de autorización de la líder del proyecto)
- Corrección de BUG-001, BUG-002 y BUG-003.
- Inicio y cierre de sesión.
- Edición, eliminación y búsqueda de usuarios.
- Roles y permisos; activación y desactivación de usuarios.
- Dashboard mejorado.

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
