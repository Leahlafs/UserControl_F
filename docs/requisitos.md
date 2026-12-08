# Especificación de requisitos · UserControl

| Dato | Valor |
|---|---|
| Proyecto | UserControl, sistema web de gestión de usuarios |
| Institución | Universidad Federico Henríquez y Carvajal (UFHEC) |
| Actividad | Práctica final, Método Evolutivo de Ingeniería de Software |
| Versión del documento | 2.0 (cubre las versiones 1.0 y 2.0 del sistema) |
| Responsable de publicación | Dionis Ozuna (rama `docs/requisitos`) |
| Líder del proyecto | Leydi Ana |

> Documento redactado con asistencia de IA. Dionis Ozuna es responsable de revisarlo,
> validarlo con el equipo y publicarlo en su rama.

---

## 1. Propósito

Definir qué hace UserControl en cada versión, siguiendo el **método evolutivo**: se entrega
un núcleo funcional (v1.0), se evalúa y la retroalimentación define la siguiente versión (v2.0).

## 2. Alcance

UserControl permite registrar, consultar, buscar, editar, eliminar, activar y desactivar
usuarios, controlar el acceso mediante inicio de sesión y asignar permisos mediante roles.
Es un sistema académico que se ejecuta localmente y trabaja **solo con datos ficticios**.

## 3. Actores

| Actor | Versión | Descripción |
|---|---|---|
| Operador | 1.0 | Usa la interfaz sin iniciar sesión (v1.0 no tenía autenticación). |
| Administrador | 2.0 | Control total: usuarios, roles y permisos. Rol de sistema. |
| Supervisor | 2.0 | Consulta, registra, edita, activa y desactiva usuarios. No elimina ni gestiona roles. |
| Consultor | 2.0 | Solo consulta y busca usuarios. Rol por defecto de los usuarios nuevos. |
| Evaluador (QA) | 1.0 y 2.0 | Ejecuta las pruebas manuales y automatizadas. |

## 4. Requisitos funcionales · Versión 1.0

| ID | Requisito | Estado en v2.0 |
|---|---|---|
| RF-01 | Mostrar un dashboard con el resumen del sistema. | Ampliado por RF-20 |
| RF-02 | Registrar usuarios mediante un formulario. | Vigente; requiere el permiso `usuarios.crear` |
| RF-03 | Validar campos obligatorios (nombre, correo, contraseña y confirmación). | Vigente |
| RF-04 | Verificar que la contraseña y su confirmación coincidan. | Vigente |
| RF-05 | Listar los usuarios registrados, del más reciente al más antiguo. | Vigente; requiere `usuarios.ver` |
| RF-06 | Mostrar un contador de usuarios actualizado automáticamente. | Vigente |
| RF-07 | Almacenar los datos en SQLite. | Vigente |
| RF-08 | Crear la base de datos automáticamente. | Vigente; además migra bases v1.0 |
| RF-09 | Mostrar información académica del proyecto. | Vigente (página pública) |
| RF-10 | Teléfono como dato opcional. | Vigente; ahora valida el formato |

## 5. Requisitos funcionales · Versión 2.0 (implementados)

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| RF-11 | Impedir correos duplicados (corrige BUG-001). | Al registrar o editar, un correo ya usado por otro usuario se rechaza sin distinguir mayúsculas; la base tiene un índice único. |
| RF-12 | Validar el formato del correo (corrige BUG-002). | Se rechaza todo correo que no siga `usuario@dominio.ext`. |
| RF-13 | Exigir una longitud mínima de contraseña (corrige BUG-003). | Mínimo 8 y máximo 128 caracteres al crear, editar y en la configuración inicial. |
| RF-14 | Iniciar y cerrar sesión. | Acceso con correo y contraseña; mensaje genérico ante credenciales incorrectas; cierre de sesión por POST; páginas protegidas redirigen al login. |
| RF-15 | Editar usuarios. | Se modifican nombre, correo, teléfono, rol (con permiso) y contraseña opcional. |
| RF-16 | Eliminar usuarios. | Con confirmación; no se puede eliminar la propia cuenta ni al último administrador activo. |
| RF-17 | Buscar usuarios. | Búsqueda por nombre, correo o teléfono, con filtros por rol y estado. |
| RF-18 | Gestionar roles y permisos. | Roles Administrador, Supervisor y Consultor; crear y eliminar roles personalizados; editar permisos por rol; el rol Administrador conserva todos los permisos. |
| RF-19 | Activar y desactivar usuarios. | Un usuario inactivo no puede iniciar sesión y su sesión abierta se cierra; no se puede desactivar la propia cuenta ni al último administrador. |
| RF-20 | Mejorar el dashboard. | Muestra activos, inactivos, accesos del día, distribución por rol, últimos accesos y avisos de datos heredados. |
| RF-21 | Configurar el primer administrador. | Si no existe un administrador activo, la aplicación solicita crearlo. |

### Permisos del sistema

| Permiso | Descripción | Admin | Supervisor | Consultor |
|---|---|:---:|:---:|:---:|
| `usuarios.ver` | Consultar y buscar usuarios | ✔ | ✔ | ✔ |
| `usuarios.crear` | Registrar usuarios | ✔ | ✔ | |
| `usuarios.editar` | Editar datos de usuarios | ✔ | ✔ | |
| `usuarios.eliminar` | Eliminar usuarios | ✔ | | |
| `usuarios.estado` | Activar y desactivar usuarios | ✔ | ✔ | |
| `roles.gestionar` | Gestionar roles, permisos y asignación de roles | ✔ | | |

Los permisos de Supervisor y Consultor son los iniciales; el administrador puede cambiarlos.

## 6. Requisitos no funcionales

| ID | Requisito | Criterio |
|---|---|---|
| RNF-01 | Seguridad de contraseñas | Solo se almacena el hash (Werkzeug); nunca se muestra ni se expone por la API. |
| RNF-02 | Interfaz moderna | Menú lateral, tarjetas, tablas y formularios con la paleta azul oscuro, azul eléctrico, blanco y gris. |
| RNF-03 | Diseño adaptable | Uso correcto en escritorio, tableta y móvil. |
| RNF-04 | Usabilidad | Mensajes junto al campo, confirmación antes de acciones destructivas. |
| RNF-05 | Portabilidad | Ejecución en Windows con `iniciar.bat` y Python 3.10 o superior. |
| RNF-06 | Mantenibilidad | Separación entre presentación, lógica y datos. |
| RNF-07 | Verificabilidad | Pruebas automatizadas ejecutables con un solo comando. |
| RNF-08 | Privacidad | Solo datos ficticios; la base de datos local no se sube al repositorio. |
| RNF-09 | Validación de correcciones (v2.0) | Las pruebas de BUG-001 a BUG-003 pasan sin marcas `xfail`. |
| RNF-10 | Seguridad web (v2.0) | Protección CSRF, cookies de sesión `HttpOnly` y `SameSite=Lax`, consultas parametrizadas, escape de HTML y páginas protegidas sin caché. |
| RNF-11 | Compatibilidad evolutiva (v2.0) | Una base de datos de la v1.0 se actualiza sin perder usuarios. |

## 7. Errores de la versión 1.0

| Error | Regla incumplida en v1.0 | Requisito que lo corrige | Estado |
|---|---|---|---|
| BUG-001 | El correo debe ser único. | RF-11 | Corregido en v2.0 |
| BUG-002 | El correo debe tener formato válido. | RF-12 | Corregido en v2.0 |
| BUG-003 | La contraseña debe tener longitud mínima. | RF-13 | Corregido en v2.0 |

## 8. Trazabilidad requisitos y pruebas

| Requisito | Casos de prueba (docs/plan_pruebas.md) |
|---|---|
| RF-02, RF-10 | CP-01 |
| RF-03 | CP-02 |
| RF-11 | CP-03 |
| RF-12 | CP-04 |
| RF-13 | CP-05 |
| RF-05 | CP-06 |
| RF-04 | CP-07 |
| RNF-01 | CP-08 |
| RF-06, RF-20 | CP-09 |
| RF-07, RF-08 | CP-10 |
| RF-14 | CP-11, CP-12 |
| RF-21 | CP-13 |
| RF-15 | CP-14 |
| RF-17 | CP-15 |
| RF-16 | CP-16 |
| RF-19 | CP-17 |
| RF-18 | CP-18, CP-19 |
| RNF-11 | CP-20 |



## 9. Validación de requisitos realizada por Dionis Ozuna

**Responsable:** Dionis Rafael Ozuna Tejeda
**Fecha:** 07/12/2026
**Versión evaluada:** UserControl v2.0.0
**Rama de trabajo:** docs/requisitos

### 9.1. Validación manual

Se ejecutó el sistema en un entorno local de Windows
con Python 3.12.10, verificando las funcionalidades
principales y las correcciones de la versión 2.0.

| Requisito | Verificación realizada | Resultado |
|---|---|---|
| RF-01 | Visualización del dashboard | Aprobado |
| RF-02 | Registro de un nuevo usuario | Aprobado |
| RF-05 | Listado de usuarios registrados | Aprobado |
| RF-06 | Actualización del contador de usuarios | Aprobado |
| RF-10 | Registro de usuario con teléfono | Aprobado en este caso |
| RF-11 | Rechazo de correo duplicado | Aprobado |
| RF-12 | Validación de correo incorrecto | Aprobado en interfaz |
| RF-13 | Validación de contraseña corta | Aprobado en interfaz |
| RF-21 | Creación del primer administrador | Aprobado |

### 9.2. Verificación de errores corregidos

| Error | Validación realizada | Resultado |
|---|---|---|
| BUG-001 | Intento de registrar un correo duplicado | Rechazado correctamente |
| BUG-002 | Introducción de un correo inválido | Mensaje de validación correcto |
| BUG-003 | Introducción de una contraseña de tres caracteres | Mensaje de validación correcto |

### 9.3. Pruebas automatizadas

Comando utilizado: `.\iniciar.bat pruebas`

- Pruebas ejecutadas: 108.
- Pruebas aprobadas: 108.
- Pruebas fallidas: 0.
- Tiempo de ejecución: 68.77 segundos.
- Porcentaje de aprobación: 100 %.

### 9.4. Incidencias durante la ejecución

Inicialmente, el sistema no pudo crear el entorno
virtual porque Windows no reconocía Python.
Se solucionó instalando Python 3.12.10 y configurando
su acceso desde la terminal.

No fue necesario modificar el código fuente.

### 9.5. Conclusión de la revisión

Durante mi participación revisé la documentación de
requisitos, ejecuté la aplicación, realicé pruebas
manuales y comprobé los resultados de las pruebas
automatizadas.

Los resultados obtenidos fueron satisfactorios para
los casos evaluados. Esta revisión no sustituye la
validación individual de todos los requisitos.

La documentación original y la organización de esta
aportación cuentan con asistencia de inteligencia
artificial. Las pruebas fueron ejecutadas por
Dionis Ozuna en su entorno local.
