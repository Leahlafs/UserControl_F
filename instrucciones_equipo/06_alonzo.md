# Instrucciones · Alonzo

| Dato | Valor |
|---|---|
| Rol | Pruebas y validación (QA) |
| Rama | `test/validacion` |
| Tipo de contribución | Ejecución de pruebas, **recolección de evidencias propias** y registro de errores |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
tests/conftest.py
tests/test_registro.py
tests/test_consulta.py
tests/test_errores_conocidos.py
pytest.ini
docs/plan_pruebas.md
docs/errores.md
docs/evidencias/README.md
docs/evidencias/<sus capturas y registros reales>
```

## 2. Ejecutar las pruebas y recopilar evidencias

Su aporte principal es **producir las evidencias usted mismo**. No use capturas de otra
persona ni escriba resultados que no haya obtenido.

### 2.1 Pruebas automatizadas

```powershell
cd $HOME\Desktop\UserControl
.\iniciar.bat pruebas
.\.venv\Scripts\python.exe -m pytest -v | Out-File -Encoding utf8 docs\evidencias\pytest_v1.0.txt
```

- [ ] Resultado esperado: sin `FAILED` y con **10 `xfailed`** (casos de BUG-001, BUG-002 y BUG-003).
- [ ] Haga una captura de pantalla de la terminal con el resumen final.

### 2.2 Pruebas manuales

```powershell
.\.venv\Scripts\python.exe database.py --reset     # empezar con la base vacía
.\iniciar.bat
```

Ejecute los casos **CP-01 a CP-10** de `docs/plan_pruebas.md`. Para cada uno:

1. Siga los pasos con datos ficticios.
2. Tome la captura (`Win + Shift + S`) y guárdela en `docs\evidencias\` con el nombre sugerido
   en `docs/evidencias/README.md` (por ejemplo `CP-03_BUG-001_correo_duplicado.png`).
3. Complete en `docs/plan_pruebas.md` las filas **Resultado obtenido** y **Estado**
   (Aprobado / Falla reproducida / Fallido).
4. Agregue una fila en **Registro de ejecución** (fecha, su nombre, tipo, resultado, archivo).

### 2.3 Registro de errores

En `docs/errores.md`, para BUG-001, BUG-002 y BUG-003 complete:

- **Detectado por:** su nombre.
- **Fecha de verificación:** la fecha real.
- **Evidencia:** enlace a su captura, por ejemplo `[captura](evidencias/CP-03_BUG-001_correo_duplicado.png)`.

Si encuentra otro error no previsto, regístrelo con la plantilla al final de `docs/errores.md`.

## 3. Comandos Git exactos

Haga esto **después** de reunir sus evidencias y completar los documentos en la carpeta
`UserControl`.

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b test/validacion

$ORIGEN = "$HOME\Desktop\UserControl"
New-Item -ItemType Directory -Force tests, docs\evidencias | Out-Null
Copy-Item "$ORIGEN\tests\*.py" -Destination tests\
Copy-Item "$ORIGEN\pytest.ini" -Destination .
Copy-Item "$ORIGEN\docs\plan_pruebas.md", "$ORIGEN\docs\errores.md" -Destination docs\
Copy-Item "$ORIGEN\docs\evidencias\*" -Destination docs\evidencias\ -Recurse

git status
git add tests pytest.ini docs/plan_pruebas.md docs/errores.md docs/evidencias
git diff --cached --stat
git commit -m "test: agregar pruebas automatizadas, plan de pruebas y registro de errores" -m "Pruebas y plantillas generadas con asistencia de IA (Claude). Aporte de Alonzo: ejecución de las pruebas, evidencias propias y registro de resultados."
git push -u origin test/validacion
```

Revise que `git diff --cached --stat` **no** incluya `__pycache__` ni `.pytest_cache`
(el `.gitignore` los excluye).

## 4. Mensaje de commit

```
test: agregar pruebas automatizadas, plan de pruebas y registro de errores

Pruebas y plantillas generadas con asistencia de IA (Claude). Aporte de Alonzo: ejecución de las pruebas, evidencias propias y registro de resultados.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `test/validacion`
- **Título:** `test: agregar pruebas automatizadas, plan de pruebas y registro de errores`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- tests/ y pytest.ini: pruebas automatizadas (registro, campos vacíos, consulta, contador, hash, base de datos y errores conocidos).
- docs/plan_pruebas.md con resultados obtenidos.
- docs/errores.md con BUG-001, BUG-002 y BUG-003 verificados.
- docs/evidencias/: capturas y salida de pytest tomadas por mí.

## Autoría
Pruebas y plantillas generadas con asistencia de IA. Mi aporte: ejecución, evidencias y registro de resultados.

## Resultado de la ejecución
- Pytest: (copiar aquí la última línea real del resumen)
- Casos manuales aprobados: (lista)
- Errores reproducidos: (lista)
```
