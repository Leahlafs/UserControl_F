# Instrucciones · Oscar

| Dato | Valor |
|---|---|
| Rol | Backend y base de datos |
| Rama | `feature/backend` |
| Tipo de contribución | Revisión de la lógica del servidor y de la capa de datos, verificación y publicación |

Lea antes `00_GUIA_GENERAL.md` (preparación, clonado y Pull Request).

## 1. Archivos que le corresponde subir

```
app.py
database.py
```

## 2. Revisar y verificar sus archivos

Lea ambos archivos. Puntos clave:

| Archivo | Qué revisar |
|---|---|
| `app.py` | `create_app()` (configuración e inicialización de la base), `validar_registro()` (reglas y comentarios BUG-001/002/003), rutas `/`, `/registro`, `/usuarios`, `/acerca`, `/api/estadisticas`, `/api/usuarios`. |
| `database.py` | `ESQUEMA` (columna `correo` sin `UNIQUE`: BUG-001), `init_db`, `crear_usuario`, `obtener_usuarios`, `obtener_estadisticas`, `cargar_datos_demo`. |

Ejecute:

```powershell
cd $HOME\Desktop\UserControl
.\iniciar.bat pruebas
```

- [ ] Resultado sin fallos y con 10 `xfailed`.

Pruebe la base de datos y la API:

```powershell
.\.venv\Scripts\python.exe database.py --reset     # base vacía
.\iniciar.bat                                      # inicia la aplicación
```

- [ ] Se crea `usercontrol.db` automáticamente.
- [ ] Registre un usuario y abra `http://127.0.0.1:5000/api/usuarios`: aparece el usuario **sin** `password_hash`.
- [ ] `http://127.0.0.1:5000/api/estadisticas` devuelve `total` correcto.
- [ ] Opcional: abra `usercontrol.db` con *DB Browser for SQLite* y confirme que `password_hash` empieza por `scrypt:` y no contiene la contraseña.

**No corrija** BUG-001, BUG-002 ni BUG-003 en esta versión.

## 3. Comandos Git exactos

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b feature/backend

$ORIGEN = "$HOME\Desktop\UserControl"
Copy-Item "$ORIGEN\app.py", "$ORIGEN\database.py" -Destination .

git status
git add app.py database.py
git diff --cached --stat
git commit -m "feat(backend): agregar aplicación Flask y capa de datos SQLite" -m "Archivos generados con asistencia de IA (Claude). Aporte de Oscar: revisión de la lógica del servidor y la base de datos, verificación y publicación."
git push -u origin feature/backend
```

`git diff --cached --stat` debe mostrar **2 archivos**: `app.py` y `database.py`.
No agregue `usercontrol.db` (el `.gitignore` lo excluye).

## 4. Mensaje de commit

```
feat(backend): agregar aplicación Flask y capa de datos SQLite

Archivos generados con asistencia de IA (Claude). Aporte de Oscar: revisión de la lógica del servidor y la base de datos, verificación y publicación.
```

## 5. Pull Request

- **Base:** `main` · **Compare:** `feature/backend`
- **Título:** `feat(backend): agregar aplicación Flask y capa de datos SQLite`
- **Reviewer:** Leydi Ana
- **Descripción (plantilla):**

```markdown
## Qué incluye
- app.py: aplicación Flask, rutas, validación de registro, hash de contraseñas y API JSON.
- database.py: esquema SQLite, inicialización automática, consultas, estadísticas y datos ficticios.

## Autoría
Archivos generados con asistencia de IA. Mi aporte: revisión del backend y la base de datos.

## Verificación realizada
- [ ] Pruebas automatizadas sin fallos (10 xfailed esperados).
- [ ] Creación automática de usercontrol.db.
- [ ] API sin exposición de password_hash.
- Cambios propios realizados: (describir o "ninguno")

## Errores intencionales presentes
BUG-001, BUG-002 y BUG-003 (ver docs/errores.md). No se corrigen en v1.0.
```
