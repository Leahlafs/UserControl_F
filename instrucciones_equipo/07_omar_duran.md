# Instrucciones · Omar Durán

| Dato | Valor |
|---|---|
| Rol | Documentación |
| Rama | `docs/documentacion` |
| Tipo de contribución | Revisión, ajuste y publicación de la documentación académica |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
README.md
docs/arquitectura.md
docs/desarrollo_evolutivo.md
docs/autoria_y_contribuciones.md
```

## 2. Revisar y verificar sus archivos

1. Siga el `README.md` como si fuera una persona nueva: ¿puede instalar y ejecutar el
   proyecto solo con esas instrucciones?

   ```powershell
   cd $HOME\Desktop\UserControl
   .\iniciar.bat pruebas
   .\iniciar.bat
   ```

2. Compruebe que todos los enlaces del README abren el documento correcto (en GitHub,
   después de la integración).
3. `docs/arquitectura.md`: compare la tabla de rutas y el modelo de datos con `app.py` y
   `database.py`.
4. `docs/desarrollo_evolutivo.md`: complete la sección 6 (lecciones) con las conclusiones
   **reales** del equipo cuando termine la iteración.
5. `docs/autoria_y_contribuciones.md`: confirme con cada integrante su descripción de aporte
   y complete la sección 4 con los aportes propios reales y los enlaces a los Pull Requests.

## 3. Comandos Git exactos

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b docs/documentacion

$ORIGEN = "$HOME\Desktop\UserControl"
New-Item -ItemType Directory -Force docs | Out-Null
Copy-Item "$ORIGEN\README.md" -Destination .
Copy-Item "$ORIGEN\docs\arquitectura.md", "$ORIGEN\docs\desarrollo_evolutivo.md", "$ORIGEN\docs\autoria_y_contribuciones.md" -Destination docs\

git status
git add README.md docs/arquitectura.md docs/desarrollo_evolutivo.md docs/autoria_y_contribuciones.md
git diff --cached --stat
git commit -m "docs: agregar README y documentación académica" -m "Documentos generados con asistencia de IA (Claude). Aporte de Omar Durán: revisión, ajuste y publicación de la documentación."
git push -u origin docs/documentacion
```

`git diff --cached --stat` debe mostrar **4 archivos**.

## 4. Mensaje de commit

```
docs: agregar README y documentación académica

Documentos generados con asistencia de IA (Claude). Aporte de Omar Durán: revisión, ajuste y publicación de la documentación.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `docs/documentacion`
- **Título:** `docs: agregar README y documentación académica`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- README.md: descripción, instalación, ejecución, pruebas, estructura, equipo y autoría.
- docs/arquitectura.md: capas, rutas, modelo de datos y seguridad.
- docs/desarrollo_evolutivo.md: método evolutivo, iteraciones y plan de la v2.0.
- docs/autoria_y_contribuciones.md: distinción entre código generado con IA y aportes del equipo.

## Autoría
Documentos generados con asistencia de IA. Mi aporte: revisión, verificación contra el código y publicación.

## Verificación realizada
- [ ] Seguí el README y la aplicación funcionó.
- [ ] Rutas y modelo de datos coinciden con el código.
- Cambios propios realizados: (describir o "ninguno")
```
