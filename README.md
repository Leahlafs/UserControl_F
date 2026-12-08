# UserControl

**Sistema web de gestión de usuarios** · Versión 2.0.0

Universidad Federico Henríquez y Carvajal (**UFHEC**)
Práctica final · Método Evolutivo de Ingeniería de Software

---

## Descripción

UserControl permite gestionar usuarios con control de acceso por roles. Se desarrolló con el
**método evolutivo**: la versión 1.0 entregó el núcleo (registro, listado, dashboard) con tres
errores intencionales para evaluación, y la versión 2.0 los corrige y amplía el sistema sobre
el mismo código y la misma base de datos.

> Proyecto académico para uso local. Utilice **únicamente datos ficticios**.

## Funcionalidades

| Función | Versión |
|---|---|
| Dashboard con estadísticas, gráfico semanal y registros recientes | 1.0 (mejorado en 2.0) |
| Registro y listado de usuarios, contador automático | 1.0 |
| Contraseñas con hash, validación de obligatorios, SQLite automático | 1.0 |
| **Corrección de BUG-001, BUG-002 y BUG-003** | 2.0 |
| Inicio y cierre de sesión; configuración del primer administrador | 2.0 |
| Editar, eliminar, buscar y filtrar usuarios | 2.0 |
| Roles (Administrador, Supervisor, Consultor y personalizados) y permisos editables | 2.0 |
| Activar y desactivar usuarios | 2.0 |
| Dashboard: activos, inactivos, accesos, distribución por rol, últimos accesos | 2.0 |
| Protección CSRF, cabeceras de seguridad, migración de bases v1.0 | 2.0 |

### Errores de la versión 1.0 (corregidos en la 2.0)

| ID | Descripción | Corrección |
|---|---|---|
| BUG-001 | Permitía correos duplicados. | Validación sin distinguir mayúsculas + índice único. |
| BUG-002 | Permitía correos con formato incorrecto. | Validación con expresión regular (servidor y navegador). |
| BUG-003 | Permitía contraseñas demasiado cortas. | Mínimo 8 caracteres. |

Detalle en [docs/errores.md](docs/errores.md).

## Tecnologías

Python 3.10+, Flask 3, SQLite, HTML5, CSS3, JavaScript, Pytest, Git y GitHub.

## Ejecución rápida en Windows

1. Instalar [Python 3.10 o superior](https://www.python.org/downloads/) marcando *Add python.exe to PATH*.
2. Ejecutar **`iniciar.bat`**.
3. Se abre `http://127.0.0.1:5000`. **La primera vez** se pide crear la cuenta de administrador.

| Comando | Acción |
|---|---|
| `iniciar.bat` | Crea el entorno virtual, instala dependencias e inicia la aplicación. |
| `iniciar.bat pruebas` | Ejecuta las pruebas automatizadas. |
| `iniciar.bat demo` | Carga usuarios ficticios de ejemplo y luego inicia. |

### Datos de demostración

`iniciar.bat demo` (o `python database.py --demo`) agrega usuarios ficticios con cada rol y
uno inactivo. Si todavía no existe, crea también un administrador de demostración:

| Correo | Contraseña | Rol |
|---|---|---|
| `admin@example.com` | `Admin12345` | Administrador |
| `ana.perez@example.com` | `Demo12345` | Supervisor |
| `carlos.gomez@example.com` | `Demo12345` | Consultor |
| `luis.martinez@example.com` | `Demo12345` | Supervisor (inactivo) |

Estas credenciales son públicas y solo sirven para pruebas locales.

## Ejecución manual (cualquier sistema)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
python app.py                 # http://127.0.0.1:5000
python -m pytest -v           # pruebas
python database.py --demo     # datos ficticios
python database.py --reset    # elimina la base local y la recrea vacía
```

## Actualizar desde la versión 1.0

No hace falta borrar nada: al iniciar la v2.0, `usercontrol.db` se actualiza sola. Los usuarios
existentes quedan como **Consultor** activos y se solicita crear el administrador. Si la base
tenía correos duplicados (BUG-001), el dashboard los muestra para corregirlos.

## Pruebas

```bash
python -m pytest -v
```

En la v2.0 todas las pruebas deben pasar. Las de BUG-001 a BUG-003
(`tests/test_errores_conocidos.py`) estaban marcadas `xfail` en la v1.0 y ahora validan las
correcciones. Ver [docs/plan_pruebas.md](docs/plan_pruebas.md).

## Estructura

```
UserControl/
├── app.py                    Aplicación Flask: rutas, sesión, permisos, validación, API
├── database.py               SQLite: esquema, migración, usuarios, roles, estadísticas
├── requirements.txt · iniciar.bat · pytest.ini
├── README.md · CHANGELOG.md
├── templates/                Plantillas HTML (Jinja2)
├── static/
│   ├── css/styles.css        Estilos e identidad visual
│   ├── js/main.js            Comportamiento de la interfaz
│   └── img/                  Logotipo, favicon e iconos SVG
├── tests/                    Pruebas automatizadas
├── docs/                     Requisitos, arquitectura, pruebas, errores, evolución, autoría
│   └── evidencias/           Evidencias reales de las pruebas
└── instrucciones_equipo/     Guías para publicar cada parte en GitHub
```

## Equipo y ramas

| Integrante | Rol | Rama |
|---|---|---|
| Leydi Ana | Líder del proyecto e integración | `main` |
| Dionis Ozuna | Requisitos | `docs/requisitos` |
| Tibo | Diseño de interfaz | `feature/diseno-ui` |
| Odalis | Frontend | `feature/frontend` |
| Oscar | Backend y base de datos | `feature/backend` |
| Alonzo | Pruebas y validación | `test/validacion` |
| Omar Durán | Documentación | `docs/documentacion` |

Instrucciones: [instrucciones_equipo/](instrucciones_equipo/) (v1.0: archivos 00 a 07; v2.0: `08_GUIA_VERSION_2.md`).

## Autoría

El proyecto fue desarrollado de forma conjunta por los miembros del equipo, quienes contribuyeron en las diferentes etapas del ciclo de desarrollo de software, incluyendo planificación, implementación, revisión técnica, pruebas, documentación y despliegue. La distribución específica de las contribuciones puede consultarse en docs/autoria_y_contribuciones.md.

## Documentación

- [Requisitos](docs/requisitos.md)
- [Arquitectura](docs/arquitectura.md)
- [Plan de pruebas](docs/plan_pruebas.md)
- [Registro de errores](docs/errores.md)
- [Desarrollo evolutivo](docs/desarrollo_evolutivo.md)
- [Historial de cambios](CHANGELOG.md)
