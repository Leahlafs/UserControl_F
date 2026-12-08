# Instrucciones · Leydi Ana

| Dato | Valor |
|---|---|
| Rol | Líder del proyecto, configuración inicial e integración |
| Rama | `main` |
| Tipo de contribución | Definición del encargo, configuración, revisión e integración de Pull Requests |

## 1. Archivos que le corresponde subir

```
requirements.txt
.gitignore
.gitattributes
iniciar.bat
CHANGELOG.md
instrucciones_equipo/   (toda la carpeta)
```

## 2. Crear el repositorio en GitHub

1. En GitHub: **New repository**.
2. Nombre: `UserControl`. Visibilidad: la que indique el docente (privado recomendado).
3. **No** marque *Add a README*, *.gitignore* ni *license* (el repositorio debe nacer vacío).
4. Pulse **Create repository** y copie la URL (`https://github.com/<su-usuario>/UserControl.git`).
5. **Settings → Collaborators → Add people**: agregue a los seis integrantes por su usuario de GitHub.

## 3. Comandos Git exactos

```powershell
# 1) Clonar el repositorio vacío junto a la carpeta recibida
cd $HOME\Desktop
git clone https://github.com/<su-usuario>/UserControl.git UserControl-repo
cd UserControl-repo

# 2) Asegurar que la rama se llame main
git checkout -B main

# 3) Copiar SOLO sus archivos desde la carpeta del proyecto
$ORIGEN = "$HOME\Desktop\UserControl"
Copy-Item "$ORIGEN\requirements.txt", "$ORIGEN\.gitignore", "$ORIGEN\.gitattributes", "$ORIGEN\iniciar.bat", "$ORIGEN\CHANGELOG.md" -Destination .
Copy-Item "$ORIGEN\instrucciones_equipo" -Destination . -Recurse

# 4) Revisar y confirmar
git status
git add requirements.txt .gitignore .gitattributes iniciar.bat CHANGELOG.md instrucciones_equipo
git diff --cached --stat
git commit -m "chore: configuración inicial del proyecto UserControl v1.0" -m "Archivos generados con asistencia de IA (Claude). Aporte de Leydi Ana: definición del encargo, revisión, verificación y publicación."

# 5) Publicar
git push -u origin main
```

> Si `.gitattributes` no aparece al copiar, active *Ver → Elementos ocultos* en el Explorador
> o use exactamente el comando anterior (PowerShell sí copia archivos que empiezan por punto).

## 4. Mensaje de commit

```
chore: configuración inicial del proyecto UserControl v1.0

Archivos generados con asistencia de IA (Claude). Aporte de Leydi Ana: definición del encargo, revisión, verificación y publicación.
```

## 5. Pull Request

Su configuración va directamente a `main` porque inicia el repositorio. A partir de ese
momento, **nadie** (incluida usted) sube cambios directamente a `main`: todo entra por
Pull Request.

Opcional y recomendado: **Settings → Branches → Add branch protection rule** para `main`
con *Require a pull request before merging*.

## 6. Revisar e integrar los Pull Requests del equipo

Para cada Pull Request, en este orden:

1. `docs/requisitos` (Dionis)
2. `feature/diseno-ui` (Tibo)
3. `feature/frontend` (Odalis)
4. `feature/backend` (Oscar)
5. `test/validacion` (Alonzo)
6. `docs/documentacion` (Omar)

Revise:

- [ ] Pestaña **Files changed**: solo contiene los archivos asignados a esa persona.
- [ ] No incluye `.venv/`, `*.db`, `__pycache__/` ni credenciales.
- [ ] El commit está hecho desde la cuenta del integrante.
- [ ] El mensaje incluye la aclaración de autoría con IA.

Luego pulse **Merge pull request → Create a merge commit** (conserva el commit de cada
integrante) y **Confirm merge**. Si hay algo que corregir, use **Review changes → Request
changes** con un comentario.

## 7. Verificación final de main

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
.\iniciar.bat pruebas
.\iniciar.bat
```

- [ ] Las pruebas terminan sin fallos y con 10 `xfailed`.
- [ ] La aplicación abre en `http://127.0.0.1:5000` y se puede registrar y listar usuarios.
- [ ] BUG-001, BUG-002 y BUG-003 se reproducen desde la interfaz.

Etiquetar la versión:

```powershell
git tag -a v1.0.0 -m "UserControl versión 1.0.0"
git push origin v1.0.0
```

## 8. Antes de la versión 2.0

La versión 2.0 se desarrollará en este mismo repositorio, después de su autorización y de
que Alonzo entregue sus evidencias de la versión 1.0.
