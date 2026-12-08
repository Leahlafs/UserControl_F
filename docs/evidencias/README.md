# Evidencias de pruebas

Capturas y registros obtenidos el 2026-12-08 al ejecutar el plan de `docs/plan_pruebas.md`
sobre las etiquetas `v1.0` y `v2.0` del repositorio. Las capturas se tomaron en Microsoft Edge
con la aplicación en ejecución local y bases de datos temporales con datos ficticios.

```
docs/evidencias/
├── v1.0/   errores reproducidos (BUG-001 a BUG-003)
└── v2.0/   correcciones verificadas y funciones nuevas
```

## Versión 1.0 (etiqueta `v1.0`)

| Archivo | Contenido |
|---|---|
| `v1.0/CP-03_BUG-001_correo_duplicado.png` | Tabla con `duplicado@example.com` dos veces. |
| `v1.0/CP-04_BUG-002_correo_invalido_aceptado.png` | Usuario registrado con `correo-invalido`. |
| `v1.0/CP-05_BUG-003_contrasena_corta_aceptada.png` | Registro aceptado con contraseña `1`. |
| `v1.0/CP-03_a_CP-05_listado_v1.0.png` | Listado con los cuatro registros anteriores. |
| `v1.0/pytest_v1.0.txt` | Salida de Pytest: 28 `passed`, 10 `xfailed`. |

Para obtener la v1.0 desde Git: `git checkout v1.0` (y volver con `git checkout main`).

## Versión 2.0 (etiqueta `v2.0`)

| Archivo | Contenido |
|---|---|
| `v2.0/CP-01_CP-05_registro_valido_8_caracteres.png` | Registro aceptado con contraseña de 8 caracteres. |
| `v2.0/CP-03_BUG-001_corregido.png` | "Este correo electrónico ya está registrado." (correo en mayúsculas). |
| `v2.0/CP-04_BUG-002_corregido.png` | Mensaje de formato de correo no válido. |
| `v2.0/CP-05_BUG-003_corregido.png` | Mensaje "al menos 8 caracteres". |
| `v2.0/CP-09_dashboard.png` | Dashboard con totales y distribución por rol. |
| `v2.0/CP-11a_redireccion_al_login.png` | Acceso a `/usuarios` sin sesión redirige al login. |
| `v2.0/CP-11b_login_incorrecto.png` | "Correo o contraseña incorrectos." |
| `v2.0/CP-11c_login_correcto.png` | Entrada al dashboard tras iniciar sesión. |
| `v2.0/CP-14a_formulario_edicion.png` | Formulario de edición con el teléfono cambiado. |
| `v2.0/CP-14b_usuario_editado.png` | Mensaje de usuario actualizado. |
| `v2.0/CP-15a_busqueda_nombre.png` | Búsqueda por nombre. |
| `v2.0/CP-15b_filtro_inactivos.png` | Filtro por estado inactivo. |
| `v2.0/CP-15c_sin_resultados.png` | "No se encontraron usuarios". |
| `v2.0/CP-16a_dialogo_confirmacion.png` | Diálogo de confirmación de eliminación. |
| `v2.0/CP-16b_usuario_eliminado.png` | Mensaje de usuario eliminado. |
| `v2.0/CP-17a_usuario_desactivado.png` | Usuario en estado Inactivo. |
| `v2.0/CP-17b_login_cuenta_desactivada.png` | "Su cuenta está desactivada." al iniciar sesión. |
| `v2.0/CP-18a_vista_consultor.png` | Vista del Consultor sin botones de gestión. |
| `v2.0/CP-18b_consultor_403.png` | Página 403 al abrir `/usuarios/nuevo` como Consultor. |
| `v2.0/CP-19_roles_y_permisos.png` | Página de roles y permisos. |
| `v2.0/CP-20a_configuracion_inicial.png` | Base de la v1.0 abierta en la v2.0: se pide crear el administrador. |
| `v2.0/CP-20b_dashboard_duplicados_heredados.png` | Aviso de correos duplicados heredados de la v1.0. |
| `v2.0/CP-20c_usuarios_migrados.png` | Usuarios de la v1.0 conservados como Consultor activos. |
| `v2.0/pytest_v2.0.txt` | Salida de Pytest: 108 `passed`. |

## Cómo repetir la salida de Pytest

```powershell
New-Item -ItemType Directory -Force docs\evidencias\v2.0 | Out-Null
.\.venv\Scripts\python.exe -m pytest -v | Out-File -Encoding utf8 docs\evidencias\v2.0\pytest_v2.0.txt
```

## Reglas

- Nombrar los archivos con el código del caso de prueba (`CP-XX_...`).
- Usar solo datos ficticios.
- Registrar cada evidencia en "Registro de ejecución" de `docs/plan_pruebas.md` y enlazarla
  en el error correspondiente de `docs/errores.md`.
