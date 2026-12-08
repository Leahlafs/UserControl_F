# Instrucciones · Tibo

| Dato | Valor |
|---|---|
| Rol | Diseño de interfaz (UI) |
| Rama | `feature/diseno-ui` |
| Tipo de contribución | Revisión del diseño visual y adaptable, verificación y publicación |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
static/css/styles.css
static/img/logo.svg
static/img/favicon.svg
static/img/iconos.svg
```

## 2. Revisar y verificar sus archivos

```powershell
cd $HOME\Desktop\UserControl
.\iniciar.bat demo        # carga usuarios ficticios para ver tablas y gráfico con datos
```

> Use `demo` solo una vez: cada ejecución vuelve a insertar los 5 usuarios ficticios (en la
> v1.0 se permiten correos duplicados). Para empezar de cero:
> `.\.venv\Scripts\python.exe database.py --reset`.

Abra `http://127.0.0.1:5000` y revise:

- [ ] Colores de marca: azul oscuro (menú lateral y hero), azul eléctrico (botones, enlace activo), blanco y gris.
- [ ] El logotipo aparece en el menú lateral y el favicon en la pestaña del navegador.
- [ ] Todos los iconos se ven (menú, tarjetas, campos del formulario).
- [ ] Animaciones suaves: entrada de tarjetas, barras del gráfico, filas de tablas, botones al pasar el mouse.
- [ ] Diseño adaptable: con `F12` → icono de dispositivo móvil (`CTRL + SHIFT + M`), pruebe 375 px, 768 px y 1440 px.
  - En móvil el menú se oculta y se abre con el botón ☰; las tarjetas pasan a una columna.
- [ ] Formulario: borde azul al enfocar un campo, borde rojo con mensaje al dejar un obligatorio vacío.

Abra `static\css\styles.css`: está organizado en 20 secciones numeradas con variables de
diseño al inicio (`:root`). Revise que entiende la paleta y los puntos de corte (1200, 1024,
900 y 640 px).

## 3. Comandos Git exactos

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b feature/diseno-ui

$ORIGEN = "$HOME\Desktop\UserControl"
New-Item -ItemType Directory -Force static | Out-Null
Copy-Item "$ORIGEN\static\css" -Destination static\ -Recurse -Force
Copy-Item "$ORIGEN\static\img" -Destination static\ -Recurse -Force

git status
git add static/css static/img
git diff --cached --stat
git commit -m "style: agregar hoja de estilos e identidad visual de UserControl" -m "Archivos generados con asistencia de IA (Claude). Aporte de Tibo: revisión del diseño visual y adaptable, verificación y publicación."
git push -u origin feature/diseno-ui
```

`git diff --cached --stat` debe mostrar **4 archivos**, todos dentro de `static/css/` y `static/img/`.

## 4. Mensaje de commit

```
style: agregar hoja de estilos e identidad visual de UserControl

Archivos generados con asistencia de IA (Claude). Aporte de Tibo: revisión del diseño visual y adaptable, verificación y publicación.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `feature/diseno-ui`
- **Título:** `style: agregar hoja de estilos e identidad visual de UserControl`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- static/css/styles.css: identidad visual, componentes, animaciones y diseño adaptable.
- static/img/: logotipo, favicon y sprite de iconos SVG.

## Autoría
Archivos generados con asistencia de IA. Mi aporte: revisión visual y de diseño adaptable.

## Verificación realizada
- [ ] Revisé la paleta de colores y la identidad visual.
- [ ] Probé el diseño en móvil, tableta y escritorio.
- [ ] Verifiqué que todos los iconos e imágenes cargan.
- Cambios propios realizados: (describir o "ninguno")
```
