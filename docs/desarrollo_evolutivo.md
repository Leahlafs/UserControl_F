# Desarrollo evolutivo · UserControl

> Documento redactado con asistencia de IA. Publicado y revisado por Omar Durán
> (rama `docs/documentacion`).

## 1. El método evolutivo

El modelo evolutivo construye el software en **versiones sucesivas**. Cada versión es un
sistema funcional que se entrega, se usa y se evalúa; la retroalimentación obtenida guía la
siguiente versión.

```
 Requisitos iniciales ─► Versión 1.0 ─► Evaluación y pruebas ─► Retroalimentación
                                                                      │
          Versión 2.0 ◄── Nuevos requisitos + correcciones ◄──────────┘
```

Cómo se aplicó en UserControl:

- **Entregas incrementales**: v1.0 (núcleo) y v2.0 (correcciones y nuevas funciones).
- **Un único proyecto que evoluciona**: la v2.0 se construyó sobre la misma carpeta, el
  mismo repositorio y la misma base de datos (que se migra automáticamente).
- **Retroalimentación basada en pruebas**: los errores de la v1.0 se registraron en
  `docs/errores.md` y se convirtieron en los requisitos RF-11, RF-12 y RF-13.
- **Pruebas que acompañan la evolución**: las pruebas de los errores existían desde la v1.0
  (marcadas `xfail`); en la v2.0 se retiraron las marcas y pasan.
- **Control de versiones**: cada integrante publica su parte desde su rama mediante Pull Request.

## 2. Iteración 1 · Versión 1.0

**Objetivo:** un núcleo funcional para registrar y consultar usuarios.

| Actividad | Resultado |
|---|---|
| Requisitos | RF-01 a RF-10, RNF-01 a RNF-08. |
| Diseño | Arquitectura de tres capas e identidad visual. |
| Construcción | Dashboard, registro, listado, contador, SQLite, hash de contraseñas. |
| Pruebas | Pruebas automatizadas y plan manual. |
| Evaluación | Tres errores intencionales documentados: BUG-001, BUG-002, BUG-003. |

## 3. Retroalimentación de la versión 1.0

| Hallazgo | Origen | Decisión para la v2.0 |
|---|---|---|
| Correos duplicados (BUG-001) | Pruebas CP-03 | Validación de unicidad e índice único (RF-11). |
| Correos con formato inválido (BUG-002) | Pruebas CP-04 | Validación de formato (RF-12). |
| Contraseñas cortas (BUG-003) | Pruebas CP-05 | Longitud mínima de 8 (RF-13). |
| Cualquier persona podía registrar y ver usuarios | Requisitos v2.0 de la líder | Inicio de sesión y permisos (RF-14, RF-18). |
| No se podían corregir ni retirar registros | Requisitos v2.0 de la líder | Editar, eliminar, activar y desactivar (RF-15, RF-16, RF-19). |
| Difícil encontrar un usuario en listas largas | Requisitos v2.0 de la líder | Búsqueda y filtros (RF-17). |

## 4. Iteración 2 · Versión 2.0

Desarrollada después de la autorización de la líder del proyecto.

| Área | Cambios |
|---|---|
| Correcciones | BUG-001, BUG-002 y BUG-003. |
| Seguridad | Inicio y cierre de sesión, configuración del primer administrador, CSRF, cabeceras de seguridad. |
| Gestión | Editar, eliminar, buscar, filtrar, activar y desactivar usuarios. |
| Roles y permisos | Administrador, Supervisor, Consultor y roles personalizados con permisos editables. |
| Dashboard | Activos, inactivos, accesos del día, distribución por rol, últimos accesos y aviso de duplicados heredados. |
| Datos | Migración automática de la base de la v1.0 sin pérdida de usuarios. |
| Calidad | Pruebas de BUG-001 a BUG-003 sin `xfail` y nuevas pruebas para cada función. |

### Decisión evolutiva destacada: datos heredados de BUG-001

Una base de la v1.0 puede contener correos duplicados. Borrarlos automáticamente perdería
información, y crear el índice único fallaría. La v2.0 conserva los datos, impide nuevos
duplicados desde la aplicación, avisa al administrador en el dashboard y crea el índice
único en cuanto los duplicados se corrigen. Así la evolución no rompe a quienes ya usaban
la versión anterior.

## 5. Registro de versiones

| Versión | Fecha | Estado | Detalle |
|---|---|---|---|
| 1.0.0 | 2026-12-07 | Entregada para evaluación | Ver `CHANGELOG.md`. |
| 2.0.0 | 2026-12-07 | Entregada; pendiente de verificación QA | Ver `CHANGELOG.md`. |

## 6. Lecciones para documentar al cierre

Espacio para que el equipo registre sus conclusiones reales.

| Iteración | Qué funcionó bien | Qué mejorar | Registrado por |
|---|---|---|---|
| 1.0 | | | |
| 2.0 | | | |
