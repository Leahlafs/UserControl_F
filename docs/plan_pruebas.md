# Plan de pruebas · UserControl v2.0

| Dato | Valor |
|---|---|
| Responsable de ejecución y evidencias | Alonzo (rama `test/validacion`) |
| Versión bajo prueba | 2.0.0 |
| Herramientas | Pytest 8, navegador web (Chrome, Edge o Firefox) |
| Entorno | Local, Windows, `http://127.0.0.1:5000` |
| Datos | Exclusivamente ficticios (dominio `example.com`) |

> Plan y pruebas automatizadas redactados con asistencia de IA. **Los resultados obtenidos
> y las evidencias los produce Alonzo** al ejecutar las pruebas. Las columnas "Resultado
> obtenido" y "Estado" quedan vacías a propósito: no se completan con datos inventados.

---

## 1. Objetivo

1. Validar que BUG-001, BUG-002 y BUG-003 de la versión 1.0 están **corregidos**.
2. Verificar las funciones nuevas: sesión, edición, eliminación, búsqueda, roles y permisos,
   activación y desactivación, dashboard mejorado.
3. Confirmar que las funciones de la v1.0 siguen funcionando (pruebas de regresión).

## 2. Estrategia

- **Pruebas automatizadas** en `tests/` (Pytest). Cada prueba usa una base temporal y crea
  tres usuarios ficticios: Administrador, Supervisor y Consultor.
- **Pruebas manuales** desde la interfaz con los casos de la sección 5.
- En la v1.0, las pruebas de BUG-001 a BUG-003 estaban marcadas `xfail`. **En la v2.0 se
  retiraron esas marcas**: si una de esas pruebas falla, el error volvió a aparecer.

| Archivo | Contenido |
|---|---|
| `tests/test_registro.py` | CP-01, CP-02, CP-07, CP-08 |
| `tests/test_errores_conocidos.py` | CP-03, CP-04, CP-05 (correcciones de BUG-001 a BUG-003) |
| `tests/test_consulta.py` | CP-06, CP-09, CP-10, CP-15 |
| `tests/test_autenticacion.py` | CP-11, CP-12, CP-13 y protección CSRF |
| `tests/test_gestion_usuarios.py` | CP-14, CP-16, CP-17 |
| `tests/test_roles_permisos.py` | CP-18, CP-19 |
| `tests/test_migracion.py` | CP-20 |

## 3. Preparación del entorno

```powershell
.\iniciar.bat pruebas                              # pruebas automatizadas
.\.venv\Scripts\python.exe database.py --reset     # base vacía para pruebas manuales
.\iniciar.bat                                      # inicia la aplicación
```

**Resultado esperado de Pytest en v2.0:** todas las pruebas en `passed`, sin `failed` ni `xfailed`.

Usuarios ficticios para pruebas manuales: tras crear el administrador en la configuración
inicial, ejecutar `.\.venv\Scripts\python.exe database.py --demo` (crea un Supervisor, Consultores
y un usuario inactivo; contraseña `Demo12345`). Si la base estaba vacía, también crea
`admin@example.com` / `Admin12345`.

## 4. Datos de prueba

| Dato | Valor |
|---|---|
| Correo válido | `prueba.qa@example.com` |
| Correos inválidos | `correo-invalido`, `usuario@`, `@example.com`, `usuario@dominio`, `usuario example.com` |
| Contraseñas cortas | `1`, `abc`, `1234567` |
| Contraseña mínima válida | `12345678` |
| Contraseña válida | `ClaveSegura123` |

## 5. Casos de prueba

### 5.1 Regresión y correcciones

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-01 | Registro válido | Como administrador: **Nuevo usuario** → datos válidos → Registrar. | Redirige a Usuarios con "registrado correctamente"; el usuario aparece activo con rol Consultor (o el elegido). | | |
| CP-02 | Campos vacíos | Enviar el formulario con cada campo obligatorio vacío. | No se registra; mensaje bajo cada campo ("... es obligatorio."). | | |
| CP-03 | **BUG-001** corregido | Registrar `dup@example.com`; registrar otro usuario con `DUP@example.com`. | Segundo registro rechazado: "Este correo electrónico ya está registrado." | | |
| CP-04 | **BUG-002** corregido | Registrar con cada correo inválido de la sección 4. | Rechazado: "El formato del correo electrónico no es válido". | | |
| CP-05 | **BUG-003** corregido | Registrar con cada contraseña corta; luego con `12345678`. | Cortas rechazadas: "al menos 8 caracteres"; `12345678` aceptada. | | |
| CP-06 | Consulta de usuarios | Abrir **Usuarios** y `/api/usuarios`. | Lista completa, más reciente primero; sin contraseñas ni `password_hash`. | | |
| CP-07 | Contraseñas distintas | Contraseña `ClaveSegura123`, confirmación `OtraClave999`. | "Las contraseñas no coinciden." | | |
| CP-08 | Hash de contraseñas | Revisar `usercontrol.db` con DB Browser for SQLite. | `password_hash` empieza por `scrypt:`; la contraseña no aparece. | | |
| CP-09 | Contador y dashboard | Anotar totales; registrar, desactivar y volver al dashboard. | Total, activos, inactivos, registrados hoy y distribución por rol se actualizan. | | |
| CP-10 | Base automática | Detener la app, borrar `usercontrol.db`, iniciar. | Se crea la base con los 3 roles y se pide crear el administrador. | | |

### 5.2 Funciones nuevas de la versión 2.0

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| CP-11 | Inicio de sesión | a) Credenciales correctas. b) Contraseña incorrecta. c) Correo inexistente. d) Campos vacíos. e) Abrir `/usuarios` sin sesión. | a) Entra al dashboard. b, c) "Correo o contraseña incorrectos." d) "Escriba su correo y su contraseña." e) Redirige al login y, tras entrar, vuelve a `/usuarios`. | | |
| CP-12 | Cierre de sesión | Pulsar el icono de salida junto al nombre. | "Sesión cerrada correctamente."; el botón Atrás del navegador no permite ver páginas protegidas. | | |
| CP-13 | Configuración inicial | Con base vacía, abrir la aplicación. | Pantalla "Cree la cuenta de administrador"; valida correo y contraseña; al crear, entra al dashboard. | | |
| CP-14 | Editar usuario | Editar nombre, teléfono y rol; luego cambiar la contraseña; luego dejarla vacía. | Cambios guardados; con contraseña vacía se conserva la anterior; no se puede usar el correo de otro usuario. | | |
| CP-15 | Buscar usuarios | Buscar por parte del nombre, del correo y del teléfono; filtrar por rol y por estado; buscar un texto inexistente. | Solo aparecen coincidencias; "No se encontraron usuarios" cuando no hay resultados; **Limpiar** restablece. | | |
| CP-16 | Eliminar usuario | Pulsar la papelera → Cancelar; repetir → Eliminar. Intentar eliminarse a sí mismo. | Cancelar no borra; Eliminar borra con mensaje; la propia cuenta no muestra botón de eliminar. | | |
| CP-17 | Activar y desactivar | Desactivar un usuario; intentar iniciar sesión con él; activarlo de nuevo. | Estado "Inactivo"; login: "Su cuenta está desactivada."; al activar puede entrar. No se puede desactivar la propia cuenta ni al último administrador. | | |
| CP-18 | Permisos por rol | Iniciar sesión como Consultor y como Supervisor; abrir `/usuarios/nuevo` y `/roles`. | Consultor: solo consulta, sin botones de gestión; 403 en acciones no permitidas. Supervisor: crea, edita y activa/desactiva, pero no elimina ni gestiona roles. | | |
| CP-19 | Gestión de roles | En **Roles y permisos**: quitar "Registrar usuarios" al Supervisor; crear el rol "Auditor"; eliminarlo. | Los cambios aplican de inmediato; el rol Administrador no se puede modificar; no se eliminan roles con usuarios. | | |
| CP-20 | Migración desde v1.0 | Copiar una `usercontrol.db` creada con la v1.0 (con duplicados) e iniciar la v2.0. | Los usuarios se conservan como Consultor activos; tras crear el administrador, el dashboard avisa de los correos duplicados heredados. | | |

## 6. Criterios de aceptación de la versión 2.0

- Pytest: todas las pruebas en `passed`, ninguna en `failed`.
- CP-03, CP-04 y CP-05 confirman que BUG-001, BUG-002 y BUG-003 están corregidos.
- CP-11 a CP-20 se superan manualmente.
- Los errores nuevos que se encuentren quedan registrados en `docs/errores.md`.

## 7. Registro de ejecución

| Fecha | Ejecutado por | Versión | Tipo (manual o automatizada) | Resultado resumido | Evidencia (docs/evidencias/) |
|---|---|---|---|---|---|
| | | | | | |
