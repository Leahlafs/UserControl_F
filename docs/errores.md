# Registro de errores · UserControl

| Dato | Valor |
|---|---|
| Responsable del registro | Alonzo (rama `test/validacion`) |
| Versión donde se detectaron | 1.0.0 |
| Versión que los corrige | 2.0.0 |

> Los tres errores fueron **intencionales** en la versión 1.0, con fines académicos, y se
> corrigieron en la versión 2.0. Los tres se reprodujeron en la v1.0 (etiqueta `v1.0`) y se
> verificaron corregidos en la v2.0 (etiqueta `v2.0`) el 2026-12-08. Evidencias en `docs/evidencias/`.

## Resumen

| ID | Título | Severidad | Estado v1.0 | Estado v2.0 |
|---|---|---|---|---|
| BUG-001 | Se permiten correos duplicados | Alta | Abierto (intencional) | **Cerrado** (verificado 2026-12-08) |
| BUG-002 | Se permiten correos con formato incorrecto | Media | Abierto (intencional) | **Cerrado** (verificado 2026-12-08) |
| BUG-003 | Se permiten contraseñas demasiado cortas | Alta | Abierto (intencional) | **Cerrado** (verificado 2026-12-08) |

Si alguna de estas pruebas vuelve a fallar, reabrir el error y registrar la nueva evidencia.

---

## BUG-001 · Se permiten correos duplicados

| Campo | Detalle |
|---|---|
| Módulo | Registro y edición de usuarios (`app.py` → `validar_usuario`, `database.py`) |
| Severidad / Prioridad | Alta / Alta |
| Caso de prueba | CP-03 · `tests/test_errores_conocidos.py::test_cp03_*` |
| Detectado por | Leydi Ana Frias (reproducido en v1.0) |
| Fecha de detección (v1.0) | 2026-12-08 |

**Pasos para reproducir (v1.0):** registrar dos usuarios con `duplicado@example.com`.
**Resultado en v1.0:** ambos registros se guardaban.

**Causa:** no se consultaba si el correo existía y la columna `correo` no tenía restricción única.

**Corrección aplicada (v2.0):**
1. `validar_usuario` llama a `database.existe_correo()`, que compara sin distinguir
   mayúsculas ni espacios. También se aplica al editar (no se puede tomar el correo de otro usuario).
2. Los correos se guardan normalizados en minúsculas.
3. La base de datos crea el índice único `idx_usuarios_correo_unico` sobre `lower(correo)`.
4. Si una base de la v1.0 ya contiene duplicados, se conservan, el dashboard los muestra
   al administrador y el índice se crea automáticamente cuando se corrigen.

**Verificación de la corrección (v2.0):** repetir los pasos; el segundo registro debe mostrar
"Este correo electrónico ya está registrado." Probar también con mayúsculas
(`DUPLICADO@EXAMPLE.COM`).

| Verificado por | Fecha | Resultado | Evidencia |
|---|---|---|---|
| Leydi Ana Frias | 2026-12-08 | Corregido: `ANA.PEREZ@example.com` se rechaza con "Este correo electrónico ya está registrado."; Pytest CP-03 en `passed`. | [evidencias/v1.0/CP-03_BUG-001_correo_duplicado.png](evidencias/v1.0/CP-03_BUG-001_correo_duplicado.png), [evidencias/v2.0/CP-03_BUG-001_corregido.png](evidencias/v2.0/CP-03_BUG-001_corregido.png) |

---

## BUG-002 · Se permiten correos con formato incorrecto

| Campo | Detalle |
|---|---|
| Módulo | `app.py` → `validar_usuario`, `templates/usuario_form.html`, `static/js/main.js` |
| Severidad / Prioridad | Media / Alta |
| Caso de prueba | CP-04 · `tests/test_errores_conocidos.py::test_cp04_*` |
| Detectado por | Leydi Ana Frias (reproducido en v1.0) |
| Fecha de detección (v1.0) | 2026-12-08 |

**Pasos para reproducir (v1.0):** registrar un usuario con el correo `correo-invalido`.
**Resultado en v1.0:** el usuario se registraba.

**Causa:** el servidor solo verificaba que el correo no estuviera vacío; el campo HTML era
`type="text"` y el JavaScript no validaba el formato.

**Corrección aplicada (v2.0):**
1. Servidor: expresión regular `PATRON_CORREO` (exige `usuario@dominio.ext`).
2. Cliente: el campo es `type="email"` con validación JavaScript equivalente (`data-email`).
   La validación del servidor es la definitiva: funciona aunque se desactive JavaScript.

**Verificación de la corrección (v2.0):** probar `correo-invalido`, `usuario@`, `@example.com`,
`usuario@dominio` y `usuario example.com`; todos deben rechazarse con "El formato del correo
electrónico no es válido".

| Verificado por | Fecha | Resultado | Evidencia |
|---|---|---|---|
| Leydi Ana Frias | 2026-12-08 | Corregido: `correo-invalido` se rechaza con el mensaje de formato; Pytest CP-04 (5 correos) en `passed`. | [evidencias/v1.0/CP-04_BUG-002_correo_invalido_aceptado.png](evidencias/v1.0/CP-04_BUG-002_correo_invalido_aceptado.png), [evidencias/v2.0/CP-04_BUG-002_corregido.png](evidencias/v2.0/CP-04_BUG-002_corregido.png) |

---

## BUG-003 · Se permiten contraseñas demasiado cortas

| Campo | Detalle |
|---|---|
| Módulo | `app.py` → `validar_usuario`, `static/js/main.js` |
| Severidad / Prioridad | Alta / Alta |
| Caso de prueba | CP-05 · `tests/test_errores_conocidos.py::test_cp05_*` |
| Detectado por | Leydi Ana Frias (reproducido en v1.0) |
| Fecha de detección (v1.0) | 2026-12-08 |

**Pasos para reproducir (v1.0):** registrar un usuario con la contraseña `1`.
**Resultado en v1.0:** el usuario se registraba.

**Causa:** no existía una regla de longitud mínima.

**Corrección aplicada (v2.0):**
1. Servidor: mínimo `LONGITUD_MIN_PASSWORD = 8` caracteres (y máximo 128), al crear, al
   editar con nueva contraseña y en la configuración inicial.
2. Cliente: validación `data-minlength` y el indicador muestra "Muy corta".

**Verificación de la corrección (v2.0):** probar `1`, `abc` y `1234567` (rechazadas) y
`12345678` (aceptada).

| Verificado por | Fecha | Resultado | Evidencia |
|---|---|---|---|
| Leydi Ana Frias | 2026-12-08 | Corregido: `1` se rechaza ("al menos 8 caracteres") y `12345678` se acepta; Pytest CP-05 en `passed`. | [evidencias/v1.0/CP-05_BUG-003_contrasena_corta_aceptada.png](evidencias/v1.0/CP-05_BUG-003_contrasena_corta_aceptada.png), [evidencias/v2.0/CP-05_BUG-003_corregido.png](evidencias/v2.0/CP-05_BUG-003_corregido.png) |

---

## Plantilla para nuevos errores

```markdown
## BUG-00X · Título breve

| Campo | Detalle |
|---|---|
| Módulo | |
| Versión | |
| Severidad / Prioridad | |
| Caso de prueba | |
| Detectado por | |
| Fecha | |

**Pasos para reproducir**
1.

**Resultado esperado:**
**Resultado actual:**
**Evidencia:**
```
