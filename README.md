# Balance — Finanzas personales

Aplicación universitaria **local** de finanzas personales con Python 3.14, Flask 3.1 y MariaDB. Gestiona cuentas, ingresos, gastos, tarjetas, deudas, presupuestos, metas, grupos y reportes CSV/PDF.

## Organización

```text
app.py                              Punto de entrada (PyCharm y terminal)
balance/
  application.py                    Flask: rutas principales, login, registro
  db/
    connection.py                   Conexión y commits en MariaDB
    legacy_migration.py             Corrección de planes heredados
  domain/
    finance.py                      Cálculos, movimientos, tarjetas y préstamos
    analytics.py                    Dashboard, historial y reportes
    automation.py                   Facturas y cierres de crédito
  web/
    advanced.py                     Funciones avanzadas / rutas
    management.py                   Ediciones, anulaciones, grupos y exportación
    experience.py                   Formularios, CSRF, idempotencia, errores
database/
  schema.sql                        Esquema principal
  migrations/002_fase2.sql          Ampliaciones SQL
templates/                          Plantillas Jinja2
static/                             CSS y JavaScript
tests/                              Pruebas Python HTTP / MariaDB
qa/                                 Pruebas DOM y navegador (Node.js)
docs/                               Roadmap e informes originales
requirements.txt
```

Los nombres de los endpoints Flask se conservan: `app.py` sigue exponiendo `app` y permite ejecutar la aplicación normalmente. La reorganización no pretende modificar las reglas financieras.

## Configuración en CachyOS

**Requisitos:** Python 3.14, MariaDB (servidor y cliente) y paquetes de `requirements.txt`.

Desde la **raíz del repositorio**, en la terminal Fish integrada de PyCharm:

```fish
python -m venv .venv
source .venv/bin/activate.fish
python -m pip install -r requirements.txt
```

La base de datos se crea desde la consola de MariaDB, importando primero el esquema y después su migración:

```sql
CREATE DATABASE app_finanzas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE app_finanzas;
SOURCE /ruta/absoluta/app-financiera/database/schema.sql;
SOURCE /ruta/absoluta/app-financiera/database/migrations/002_fase2.sql;
```

Para configurar la conexión por variables de entorno en Fish:

```fish
set -x DB_HOST 127.0.0.1
set -x DB_PORT 3306
set -x DB_USER root
set -x DB_PASSWORD 'contraseña-local'
set -x DB_NAME app_finanzas
python app.py
```

Los valores predeterminados son `127.0.0.1:3306`, usuario `root`, contraseña vacía y `app_finanzas`. También se admite `SECRET_KEY`, aunque el programa genera `.secret_key` local automáticamente. No carga `.env` por sí solo.

Abrir [http://127.0.0.1:5000](http://127.0.0.1:5000). Cuenta de demostración local: `demo@app-finanzas.local` / `demo1234`.

## Pruebas

Las pruebas de integración utilizan una **base temporal**; requieren MariaDB local, el cliente `mariadb` y `mariadb-dump` (o `mysql` y `mysqldump`) disponibles en PATH, y permisos para crear y eliminar bases temporales:

```fish
python -m tests.verificar_fase2
python -m tests.verificar_fase3
```

Las pruebas crean bases de nombre `app_finanzas_pruebas_fase2_*` o `app_finanzas_pruebas_fase3_*` y las eliminan al terminar. **No ejecutar con una base importante.** La fase 1 se incluye dentro de la regresión de fase 2.

Las pruebas JavaScript se instalaron en `qa/` para evitar dependencias temporales de Windows:

```fish
cd qa
npm install
npx playwright install chromium
cd ..
```

`node qa/verificar_formularios.cjs` utiliza capturas HTML de `backups/` generadas por la fase 2. La fase 3 inicia automáticamente la prueba de navegador `qa/verificar_navegador.cjs`.

**Estado:** estructura e imports reorganizados. Falta ejecutar y comprobar las pruebas en CachyOS con una instalación local de MariaDB. Las referencias originales a Windows y XAMPP se archivaron en `docs/history/`.

## Documentación y límites

- [Roadmap e historial](docs/ROADMAP.md) y [estados de fases anteriores](docs/history/).
- Sólo se registran operaciones en PYG; no hay conversión de monedas.
- Fórmulas de intereses simplificadas para fines académicos, no conciliación bancaria real.
- `.venv/`, `.secret_key`, respaldos, registros y material local están excluidos de Git.
