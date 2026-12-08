# Evidencias de pruebas

Esta carpeta se entrega **sin capturas a propósito**. Las evidencias deben ser capturas y
registros reales tomados por Alonzo (responsable de pruebas) al ejecutar el plan de
`docs/plan_pruebas.md`. No se agregan capturas hechas por otra persona ni resultados simulados.

Organice las evidencias por versión:

```
docs/evidencias/
├── v1.0/   errores reproducidos (BUG-001 a BUG-003) y pruebas de la versión 1.0
└── v2.0/   correcciones verificadas y funciones nuevas
```

## Versión 1.0 (si aún conserva la v1.0 o la etiqueta v1.0 del repositorio)

| Archivo sugerido | Contenido |
|---|---|
| `v1.0/CP-03_BUG-001_correo_duplicado.png` | Tabla con el mismo correo dos veces. |
| `v1.0/CP-04_BUG-002_correo_invalido.png` | Usuario registrado con `correo-invalido`. |
| `v1.0/CP-05_BUG-003_contrasena_corta.png` | Registro aceptado con contraseña `1`. |
| `v1.0/pytest_v1.0.txt` | Salida de Pytest de la v1.0 (con 10 `xfailed`). |

Para obtener la v1.0 desde Git: `git checkout v1.0` (y volver con `git checkout main`).

## Versión 2.0

| Archivo sugerido | Contenido |
|---|---|
| `v2.0/CP-03_BUG-001_corregido.png` | Mensaje "Este correo electrónico ya está registrado." |
| `v2.0/CP-04_BUG-002_corregido.png` | Mensaje de formato de correo no válido. |
| `v2.0/CP-05_BUG-003_corregido.png` | Mensaje "al menos 8 caracteres". |
| `v2.0/CP-11_login.png` | Inicio de sesión correcto e incorrecto. |
| `v2.0/CP-14_editar.png` | Usuario editado. |
| `v2.0/CP-15_busqueda.png` | Resultados de búsqueda y filtros. |
| `v2.0/CP-16_eliminar.png` | Diálogo de confirmación y mensaje de eliminado. |
| `v2.0/CP-17_desactivado.png` | Usuario inactivo y su intento de inicio de sesión. |
| `v2.0/CP-18_permisos.png` | Vista del Consultor y página 403. |
| `v2.0/CP-19_roles.png` | Página de roles y permisos. |
| `v2.0/pytest_v2.0.txt` | Salida completa de Pytest. |

## Cómo guardar la salida de Pytest

```powershell
New-Item -ItemType Directory -Force docs\evidencias\v2.0 | Out-Null
.\.venv\Scripts\python.exe -m pytest -v | Out-File -Encoding utf8 docs\evidencias\v2.0\pytest_v2.0.txt
```

## Reglas

- Nombrar los archivos con el código del caso de prueba (`CP-XX_...`).
- Usar solo datos ficticios.
- Registrar cada evidencia en "Registro de ejecución" de `docs/plan_pruebas.md` y enlazarla
  en el error correspondiente de `docs/errores.md`.
