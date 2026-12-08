# UserControl

**Sistema web de registro de usuarios** · Versión 1.0.0

Universidad Federico Henríquez y Carvajal (**UFHEC**)
Práctica final · Método Evolutivo de Ingeniería de Software


---

## Descripción

UserControl permite registrar usuarios, consultarlos en un listado y ver estadísticas en un
dashboard. Se desarrolla con el **método evolutivo**: la versión 1.0 entrega el núcleo
funcional y la versión 2.0 lo amplía a partir de la evaluación y las pruebas.

> Proyecto académico para uso local. Utilice **únicamente datos ficticios**.

## Funcionalidades de la versión 1.0

- Dashboard con tarjetas de estadísticas, gráfico de los últimos 7 días y registros recientes.
- Registro de usuarios (nombre, correo, teléfono opcional y contraseña con confirmación).
- Listado de usuarios.
- Contador de usuarios (dashboard, menú lateral y listado; se actualiza automáticamente).
- Validación de campos obligatorios (en el navegador y en el servidor).
- Contraseñas almacenadas mediante hash (Werkzeug).
- Base de datos SQLite que se crea automáticamente.
- Interfaz moderna y adaptable con menú lateral, iconos y animaciones.

### Errores intencionales (solo con fines académicos)

| ID | Descripción | Cómo reproducirlo |
|---|---|---|
| BUG-001 | Permite correos duplicados. | Registrar dos usuarios con el mismo correo. |
| BUG-002 | Permite correos con formato incorrecto. | Registrar con el correo `correo-invalido`. |
| BUG-003 | Permite contraseñas demasiado cortas. | Registrar con la contraseña `1`. |

Detalle en [docs/errores.md](docs/errores.md). Se corregirán en la versión 2.0.

## Tecnologías

Python 3.10+, Flask 3, SQLite, HTML5, CSS3, JavaScript, Pytest, Git y GitHub.

## Ejecución rápida en Windows

1. Instalar [Python 3.10 o superior](https://www.python.org/downloads/) marcando *Add python.exe to PATH*.
2. Hacer doble clic en **`iniciar.bat`** (o ejecutarlo desde una terminal).
3. Se abre `http://127.0.0.1:5000` en el navegador.

| Comando | Acción |
|---|---|
| `iniciar.bat` | Crea el entorno virtual, instala dependencias e inicia la aplicación. |
| `iniciar.bat pruebas` | Ejecuta las pruebas automatizadas. |
| `iniciar.bat demo` | Carga 5 usuarios ficticios de ejemplo y luego inicia. |

## Ejecución manual (cualquier sistema)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
python app.py                 # inicia en http://127.0.0.1:5000
python -m pytest -v           # ejecuta las pruebas
python database.py --demo     # carga datos ficticios
python database.py --reset    # elimina la base local y la recrea vacía
```

## Pruebas

```bash
python -m pytest -v
```

Resultado esperado en la versión 1.0: todas las pruebas funcionales en `passed` y 10 en
`xfailed`. Las `xfailed` corresponden a BUG-001, BUG-002 y BUG-003: describen el
comportamiento correcto y fallan a propósito mientras los errores existan. Ver
[docs/plan_pruebas.md](docs/plan_pruebas.md).

## Estructura

```
UserControl/
├── app.py                    Aplicación Flask (rutas, validación, API)
├── database.py               Acceso a SQLite y estadísticas
├── requirements.txt          Dependencias
├── iniciar.bat               Script de ejecución para Windows
├── pytest.ini                Configuración de Pytest
├── README.md · CHANGELOG.md
├── templates/                Plantillas HTML (Jinja2)
├── static/
│   ├── css/styles.css        Estilos e identidad visual
│   ├── js/main.js            Comportamiento de la interfaz
│   └── img/                  Logotipo, favicon e iconos SVG
├── tests/                    Pruebas automatizadas
├── docs/
│   ├── requisitos.md · arquitectura.md · plan_pruebas.md
│   ├── errores.md · desarrollo_evolutivo.md · autoria_y_contribuciones.md
│   └── evidencias/           Evidencias reales de las pruebas
└── instrucciones_equipo/     Guía general e instrucciones por integrante
```

## Equipo y ramas

| Integrante | Rol | Rama |
|---|---|---|
| Leydi Ana |  integración | `main` |
| Dionis Ozuna | Requisitos | `docs/requisitos` |
| Tibo | Diseño de interfaz | `feature/diseno-ui` |
| Odalis | Frontend | `feature/frontend` |
| Oscar | Backend y base de datos | `feature/backend` |
| Alonzo | Pruebas y validación | `test/validacion` |
| Omar Durán | Documentación | `docs/documentacion` |

Las instrucciones para publicar cada parte están en [instrucciones_equipo/](instrucciones_equipo/).



## Documentación

- [Requisitos](docs/requisitos.md)
- [Arquitectura](docs/arquitectura.md)
- [Plan de pruebas](docs/plan_pruebas.md)
- [Registro de errores](docs/errores.md)
- [Desarrollo evolutivo](docs/desarrollo_evolutivo.md)
- [Historial de cambios](CHANGELOG.md)
