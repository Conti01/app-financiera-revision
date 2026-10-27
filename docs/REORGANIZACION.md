# Reorganización modular (rama refactor/estructura-modular)

## Objetivo
Ordenar las responsabilidades del proyecto universitario sin alterar la lógica contable ni los endpoints HTTP. La rama `main` se mantiene como respaldo del código recibido.

## Mapa de archivos

| Anterior | Nuevo |
|---|---|
| `app.py` | `balance/application.py`; el nuevo `app.py` arranca el servidor |
| `conexion.py` | `balance/db/connection.py` |
| `migrar_datos_fase2.py` | `balance/db/legacy_migration.py` |
| `finanzas.py` | `balance/domain/finance.py` |
| `analitica.py` | `balance/domain/analytics.py` |
| `automatizacion.py` | `balance/domain/automation.py` |
| `avanzado.py` | `balance/web/advanced.py` |
| `gestion.py` | `balance/web/management.py` |
| `experiencia.py` | `balance/web/experience.py` |
| `Database_MariaDB_XAMPP.sql` | `database/schema.sql` |
| `migracion_fase2.sql` | `database/migrations/002_fase2.sql` |
| `verificar_fase*.py` | `tests/verificar_fase*.py` |
| `verificar_formularios.cjs` / `verificar_navegador.cjs` | `qa/` |
| `FASE*_ESTADO.md` | `docs/history/` |
| `ROADMAP.md` | `docs/ROADMAP.md` |

## Adaptaciones de QA
Los scripts Python ahora usan módulos `tests.` y buscan utilidades MariaDB en PATH. Los tests JavaScript usan dependencias Node locales definidas en `qa/package.json` y Playwright Chromium. Las salidas descartables siguen en `backups/`.

## Pendientes, deliberadamente fuera de esta refactorización
- Ejecutar pruebas funcionales y de interfaz en CachyOS con MariaDB.
- Revisar diferencias de MariaDB y permisos de la instancia local.
- Separar migraciones y operaciones de inicio cuando haya cobertura suficiente.
- Simplificar código duplicado y validar casos extremos financieros en una fase posterior.
- Evaluar tablas SQL poco utilizadas después de verificar datos y referencias.

No se eliminaron rutas ni funciones de negocio para evitar regresiones durante la primera reorganización.
