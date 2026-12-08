# Instrucciones · Dionis Ozuna

| Dato | Valor |
|---|---|
| Rol | Análisis de requisitos |
| Rama | `docs/requisitos` |
| Tipo de contribución | Revisión, validación y publicación de la especificación de requisitos |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
docs/requisitos.md
```

## 2. Revisar y verificar su archivo

1. Abra `UserControl\docs\requisitos.md` y léalo completo.
2. Ejecute el proyecto recibido y compruebe que cada requisito RF-01 a RF-10 se cumple:

   ```powershell
   cd $HOME\Desktop\UserControl
   .\iniciar.bat
   ```

   - [ ] RF-01: el dashboard muestra las cuatro tarjetas, el gráfico y los registros recientes.
   - [ ] RF-02 y RF-10: se puede registrar un usuario ficticio, con y sin teléfono.
   - [ ] RF-03: el formulario no permite enviar campos obligatorios vacíos.
   - [ ] RF-04: avisa cuando las contraseñas no coinciden.
   - [ ] RF-05 y RF-06: el listado y el contador muestran el total correcto.
   - [ ] RF-09: la página **Acerca del proyecto** muestra la información de la UFHEC.
3. Compruebe que la sección 6 describe correctamente los tres errores intencionales.
4. Si detecta algo que corregir en el documento, hágalo y anótelo en la descripción del Pull Request.

## 3. Comandos Git exactos

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b docs/requisitos

$ORIGEN = "$HOME\Desktop\UserControl"
New-Item -ItemType Directory -Force docs | Out-Null
Copy-Item "$ORIGEN\docs\requisitos.md" -Destination docs\

git status
git add docs/requisitos.md
git diff --cached --stat
git commit -m "docs: agregar especificación de requisitos v1.0" -m "Archivos generados con asistencia de IA (Claude). Aporte de Dionis Ozuna: revisión, validación y publicación de los requisitos."
git push -u origin docs/requisitos
```

`git diff --cached --stat` debe mostrar **1 archivo**: `docs/requisitos.md`.

## 4. Mensaje de commit

```
docs: agregar especificación de requisitos v1.0

Archivos generados con asistencia de IA (Claude). Aporte de Dionis Ozuna: revisión, validación y publicación de los requisitos.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `docs/requisitos`
- **Título:** `docs: agregar especificación de requisitos v1.0`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- docs/requisitos.md: requisitos funcionales y no funcionales de la v1.0, errores intencionales, requisitos planificados para la v2.0 y trazabilidad con las pruebas.

## Autoría
Documento generado con asistencia de IA. Mi aporte: revisión y validación contra la aplicación en ejecución.

## Verificación realizada
- [ ] Revisé RF-01 a RF-10 en la aplicación.
- [ ] Revisé la descripción de BUG-001, BUG-002 y BUG-003.
- Cambios propios realizados: (describir o "ninguno")
```
