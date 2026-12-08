# Instrucciones · Odalis

| Dato | Valor |
|---|---|
| Rol | Frontend |
| Rama | `feature/frontend` |
| Tipo de contribución | Revisión de las plantillas HTML y del comportamiento JavaScript, verificación y publicación |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
templates/base.html
templates/macros.html
templates/dashboard.html
templates/registro.html
templates/usuarios.html
templates/acerca.html
templates/404.html
static/js/main.js
```

## 2. Revisar y verificar sus archivos

```powershell
cd $HOME\Desktop\UserControl
.\iniciar.bat
```

En `http://127.0.0.1:5000` compruebe:

- [ ] Cada opción del menú lateral abre su página y queda resaltada.
- [ ] **Registrar usuario**
  - Enviar el formulario vacío muestra un mensaje bajo cada campo obligatorio.
  - Contraseñas diferentes muestran "Las contraseñas no coinciden."
  - El botón del ojo muestra y oculta la contraseña.
  - El indicador de seguridad cambia entre Débil, Regular, Buena y Fuerte.
  - **Limpiar** borra los campos y los mensajes.
- [ ] Tras un registro válido aparece un mensaje verde que se cierra solo a los 7 segundos o con la ✕.
- [ ] Los números del dashboard se animan al cargar.
- [ ] Con dos pestañas abiertas (dashboard y registro), al registrar en una, el contador de la otra se actualiza en menos de 15 segundos.
- [ ] En vista móvil (`F12` → `CTRL + SHIFT + M`) el botón ☰ abre el menú y `Esc` lo cierra.
- [ ] `http://127.0.0.1:5000/no-existe` muestra la página 404.

Confirme también que entiende por qué el campo de correo es `type="text"` y la contraseña
no tiene `minlength` (comentario en `templates/registro.html` y en la cabecera de `main.js`):
así se pueden reproducir BUG-002 y BUG-003 desde la interfaz. **No lo cambie en la v1.0.**

## 3. Comandos Git exactos

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b feature/frontend

$ORIGEN = "$HOME\Desktop\UserControl"
Copy-Item "$ORIGEN\templates" -Destination . -Recurse -Force
New-Item -ItemType Directory -Force static | Out-Null
Copy-Item "$ORIGEN\static\js" -Destination static\ -Recurse -Force

git status
git add templates static/js
git diff --cached --stat
git commit -m "feat(frontend): agregar plantillas HTML y comportamiento JavaScript" -m "Archivos generados con asistencia de IA (Claude). Aporte de Odalis: revisión de la interfaz y su comportamiento, verificación y publicación."
git push -u origin feature/frontend
```

`git diff --cached --stat` debe mostrar **8 archivos**: 7 en `templates/` y `static/js/main.js`.

## 4. Mensaje de commit

```
feat(frontend): agregar plantillas HTML y comportamiento JavaScript

Archivos generados con asistencia de IA (Claude). Aporte de Odalis: revisión de la interfaz y su comportamiento, verificación y publicación.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `feature/frontend`
- **Título:** `feat(frontend): agregar plantillas HTML y comportamiento JavaScript`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- templates/: layout con menú lateral, dashboard, registro, listado, acerca y 404.
- static/js/main.js: menú móvil, mensajes, contadores, validación en cliente y utilidades del formulario.

## Autoría
Archivos generados con asistencia de IA. Mi aporte: revisión de la interfaz y del comportamiento en el navegador.

## Verificación realizada
- [ ] Navegación y páginas.
- [ ] Validación del formulario y mensajes.
- [ ] Contador en vivo y vista móvil.
- Cambios propios realizados: (describir o "ninguno")

## Dependencias
Requiere los estilos de feature/diseno-ui y el backend de feature/backend para ejecutarse completo.
```
