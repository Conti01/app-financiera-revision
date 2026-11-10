# Balance — Finanzas personales (versión defensa)

Trabajo universitario desarrollado con **Flask y MariaDB**. Esta rama conserva las funcionalidades de la actualización del 27/10/2026: préstamos con cuotas pactadas, categorías configurables, saldos no negativos y material para la defensa.

## Estructura

- `app.py`: inicio local desde PyCharm o terminal.
- `balance/application.py`: aplicación Flask y rutas principales.
- `balance/db/`: conexión y migraciones Python de datos históricos.
- `balance/domain/`: finanzas, análisis, automatización y cuotas (`defense.py`).
- `balance/web/`: rutas de gestión y seguridad de formularios.
- `database/schema.sql` y `database/migrations/`: definición y ampliaciones SQL.
- `templates/`, `static/`: interfaz HTML, CSS y JavaScript.
- `tests/`, `qa/`: suites HTTP/SQL y pruebas del navegador.
- `docs/`: manual, capturas y guía de exposición.
- `output/pdf/Manual_de_usuario_Balance.pdf`: manual PDF servido por Flask.

## Instalación en CachyOS (terminal Fish)

```fish
python -m venv .venv
source .venv/bin/activate.fish
python -m pip install -r requirements.txt
```

Para crear las tablas, conectarse a MariaDB e importar **en este orden**:

```sql
USE app_finanzas;
SOURCE /ruta/absoluta/database/schema.sql;
SOURCE /ruta/absoluta/database/migrations/002_fase2.sql;
SOURCE /ruta/absoluta/database/migrations/003_defensa.sql;
```

Si `app_finanzas` aún no existe, crearla con `CREATE DATABASE app_finanzas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`.

La aplicación utiliza variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` y `DB_NAME` (valores por defecto: 127.0.0.1, 3306, root, contraseña vacía, app_finanzas). No carga un archivo `.env` automáticamente.

```fish
set -x DB_HOST 127.0.0.1
set -x DB_PORT 3306
set -x DB_USER balance_app
set -x DB_PASSWORD 'tu_clave_local'
set -x DB_NAME app_finanzas
python app.py
```

Abrir http://127.0.0.1:5000. Cuenta demo local: `demo@app-finanzas.local` / `demo1234`.

## QA

Las pruebas requieren MariaDB y permisos para crear y eliminar **bases temporales de prueba**. Ejecutar desde la raíz, una suite por vez:

```fish
python -m tests.verificar_fase2
python -m tests.verificar_fase3
python -m tests.verificar_defensa
```

Para las pruebas JS (requieren Node y Chromium):

```fish
cd qa
npm install
npx playwright install chromium
cd ..
node qa/verificar_importes.cjs
```

Las suites antiguas dependían de Windows y fueron adaptadas para Linux. La reorganización debe validarse de extremo a extremo con MariaDB en CachyOS; la compilación Python y sintaxis JS no sustituyen esa prueba.

Para regenerar el manual en PDF (necesita las fuentes DejaVu Sans):

```fish
python tools/generar_manual.py
```

La rama `main` y la primera `refactor/estructura-modular` siguen intactas. La cuenta demo y todas las funciones son locales y educativas.


## Pruebas de API con Schemathesis (trabajo práctico)

La API `GET /api/dashboard` devuelve los mismos indicadores principales que el resumen HTML y requiere sesión Flask. Su contrato OpenAPI está en `openapi/dashboard.json` y se sirve en `/api/openapi.json`. Para ejecutarlas en CachyOS:

```fish
python -m pip install -r requirements-schemathesis.txt
python -m pytest tests/test_dashboard_schemathesis.py -v -s
```

Las pruebas se ejecutan directamente en Flask (WSGI), con login real, usando la base configurada por `DB_NAME`. Preferir `app_finanzas_exposicion` o una base temporal. Instrucciones y guion: [docs/SCHEMATHESIS_DASHBOARD.md](docs/SCHEMATHESIS_DASHBOARD.md).
