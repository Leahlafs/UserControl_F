# Guía general para subir UserControl a GitHub

Esta guía explica cómo el equipo publica la versión 1.0 en un único repositorio,
**cada integrante desde su propia cuenta y su propia rama**. Lean primero esta guía y
luego su archivo individual en esta misma carpeta.

| Archivo | Integrante | Rama |
|---|---|---|
| `01_leydi_ana.md` | Leydi Ana | `main` |
| `02_dionis_ozuna.md` | Dionis Ozuna | `docs/requisitos` |
| `03_tibo.md` | Tibo | `feature/diseno-ui` |
| `04_odalis.md` | Odalis | `feature/frontend` |
| `05_oscar.md` | Oscar | `feature/backend` |
| `06_alonzo.md` | Alonzo | `test/validacion` |
| `07_omar_duran.md` | Omar Durán | `docs/documentacion` |

## 1. Reglas del equipo

1. **Desarrollo colaborativo.** El proyecto UserControl se organiza mediante la distribución de actividades y responsabilidades entre los integrantes del equipo, de acuerdo con los roles asignados.

2. **Responsabilidad individual.** Cada integrante será responsable de la implementación, revisión y validación de los componentes correspondientes a su área de trabajo.

3. **Control de versiones.** Cada integrante deberá realizar sus propios commits desde su cuenta de GitHub, utilizando la rama asignada y mensajes descriptivos que identifiquen sus aportes al proyecto.

4. **Integración del sistema.** La líder del equipo será responsable de supervisar las contribuciones, aprobar los Pull Requests e integrar los componentes en la rama principal.

5. **Desarrollo evolutivo.** El proyecto se gestionará mediante dos versiones. Durante la versión 1.0 se documentarán los errores BUG-001, BUG-002 y BUG-003, cuya corrección se realizará en la versión 2.0.

6. **Calidad del software.** Todos los integrantes deberán verificar el funcionamiento de sus componentes y colaborar en la identificación y resolución de errores.

7. **Seguridad del repositorio.** No se deberán publicar entornos virtuales, bases de datos locales, credenciales ni información confidencial.

8. **Datos de prueba.** Se utilizarán exclusivamente datos ficticios durante las pruebas del sistema.

9. **Documentación.** Cada integrante deberá documentar las actividades realizadas, los cambios incorporados y las evidencias correspondientes a su participación.

10. **Compromiso académico.** Todos los miembros del equipo deberán conocer la estructura, arquitectura y funcionamiento del sistema, así como demostrar dominio de sus respectivas responsabilidades durante la presentación final.


## 2. Preparación (una sola vez por integrante)

### 2.1 Instalar herramientas

- Git: <https://git-scm.com/download/win>
- Python 3.10 o superior: <https://www.python.org/downloads/> (marcar *Add python.exe to PATH*)
- Opcional: GitHub CLI (`gh`): <https://cli.github.com/>

### 2.2 Configurar Git con **su propia** identidad

```powershell
git config --global user.name "Su Nombre Completo"
git config --global user.email "el-correo-de-su-cuenta-de-github@ejemplo.com"
```


### 2.4 Clonar el repositorio del equipo (después de que Leydi lo cree)

```powershell
cd $HOME\Desktop
git clone <URL-DEL-REPOSITORIO> UserControl-repo
cd UserControl-repo
```

Reemplace `<URL-DEL-REPOSITORIO>` por la dirección que comparta Leydi, por ejemplo
`https://github.com/usuario-de-leydi/UserControl.git`.


| Carpeta | Uso |
|---|---|
| `UserControl-repo` | Clon del repositorio (donde se crea la rama, se hace el commit y el push). |

## 3. Orden de trabajo

```
1. Leydi crea el repositorio y sube la configuración inicial a main.
2. Los demás clonan, crean su rama desde main, copian sus archivos y abren su Pull Request.
   (Pueden hacerlo en paralelo: cada rama toca archivos distintos, no hay conflictos.)
3. Leydi revisa y fusiona los Pull Requests en este orden:
   docs/requisitos → feature/diseno-ui → feature/frontend → feature/backend
   → test/validacion → docs/documentacion
4. Leydi verifica main completo (aplicación y pruebas) y crea la etiqueta v1.0.0.
```

## 4. Flujo de cada integrante (resumen)

```powershell
cd $HOME\Desktop\UserControl-repo
git checkout main
git pull origin main
git checkout -b <su-rama>
# copiar SOLO sus archivos desde ..\UserControl  (ver su archivo individual)
git status
git add <sus-archivos>
git diff --cached --stat
git commit -m "<titulo>" -m "<aclaracion de autoria>"
git push -u origin <su-rama>
# crear el Pull Request hacia main
```

## 5. Cómo crear un Pull Request

**Opción A: sitio web de GitHub**

1. Abrir el repositorio en GitHub. Aparecerá el aviso *"<su-rama> had recent pushes"*:
   pulsar **Compare & pull request**. (Si no aparece: pestaña **Pull requests** →
   **New pull request** → *base:* `main`, *compare:* `<su-rama>`.)
2. Verificar que *base* sea `main` y *compare* sea su rama.
3. Título: el mismo del commit.
4. Descripción: copiar la plantilla de su archivo individual.
5. En **Reviewers**, seleccionar a Leydi.
6. Pulsar **Create pull request**.
7. Revisar la pestaña **Files changed**: deben aparecer **solo** sus archivos.

**Opción B: GitHub CLI**

```powershell
gh auth login
gh pr create --base main --head <su-rama> --title "<titulo>" --body "<descripcion>"
```

## 6. Problemas frecuentes

| Problema | Solución |
|---|---|
| `git status` muestra archivos de otros integrantes | No los agregue. Use `git add` solo con sus rutas. Para quitar uno ya agregado: `git restore --staged <ruta>`. |
| `rejected ... fetch first` al hacer push | `git pull origin <su-rama>` y repetir `git push`. |
| `Permission denied` / 403 | Leydi aún no le agregó como colaborador, o debe iniciar sesión en GitHub desde el navegador que abre Git. |
| Se equivocó de rama | `git branch` muestra la rama actual. Cambie con `git checkout <rama>`. |
| El commit tiene un error en el mensaje (aún sin push) | `git commit --amend -m "nuevo mensaje"`. |
| `python` no se reconoce | Reinstale Python marcando *Add python.exe to PATH*. |


