# Trabajo práctico: Schemathesis en el dashboard de Balance

## ¿Qué se prueba y por qué?

**Schemathesis** es una herramienta de pruebas automáticas de APIs basada en el contrato OpenAPI. Genera peticiones distintas (casos correctos e incorrectos) y compara las respuestas reales con los códigos y esquemas descritos. **No prueba colores, botones ni el aspecto HTML**.

Balance es una aplicación Flask con pantallas HTML, por eso añadimos **GET /api/dashboard**: una API JSON que reutiliza los mismos cálculos que la pantalla de inicio (`balance.domain.analytics.panel`). El dashboard visual sigue funcionando igual.

- **GET /api/openapi.json**: contrato OpenAPI 3 que Schemathesis lee.
- **GET /api/dashboard**: resumen del usuario autenticado.
- **?months=1..6**: número de meses devueltos en el gráfico.
- **?include_accounts=true/false**: incluye u omite el listado de cuentas.

El API devuelve patrimonio neto, saldo, disponible, reservas, ingreso/gasto mensual, deudas, gráfico mensual, categorías y cuentas. Los importes viajan como **cadenas decimales**, por ejemplo `"100000.00"`, para evitar imprecisiones de punto flotante.

La API requiere **la cookie de sesión firmada de Flask**. Sin sesión devuelve HTTP 401 en JSON. Parámetros inválidos devuelven 400 en JSON. Una consulta correcta devuelve 200 y el resumen JSON.

## Preparación en CachyOS (Fish)

No reinstales MariaDB ni recrees tablas. Abre una terminal en el proyecto y usa una base de datos con las **47 tablas** y datos sintéticos:

```fish
cd ~/Tarea\\ programacion\\ app\\ financiera
source .venv/bin/activate.fish
set -gx DB_HOST 127.0.0.1
set -gx DB_PORT 3306
set -gx DB_USER balance_app
set -gx DB_NAME app_finanzas_exposicion
read -s -P 'Contraseña de MariaDB: ' DB_PASSWORD
set -gx DB_PASSWORD "$DB_PASSWORD"
python -m pip install -r requirements-schemathesis.txt
```

La base puede ser `app_finanzas_exposicion` (datos ficticios). Si usas otra, modifica `DB_NAME` según corresponda. El test inicia sesión con la cuenta demo por defecto; si cambiaste sus credenciales, define `BALANCE_TEST_EMAIL` y `BALANCE_TEST_PASSWORD` en tu terminal. No envíes ni subas contraseñas.

### Ejecutar todas las pruebas

```fish
python -m pytest tests/test_dashboard_schemathesis.py -v -s
```

No es necesario ejecutar `python app.py` en otra terminal: Schemathesis utiliza el **cliente WSGI de Flask** y solicita el contrato directamente a la aplicación.

Una ejecución satisfactoria muestra `PASSED` y `4 passed` para las cuatro pruebas de pytest (la de Schemathesis puede generar varias solicitudes durante un solo caso). Si falla, la salida indica el tipo de respuesta, parámetro y ejemplo reproducible. **Todavía debe ejecutarse en tu CachyOS antes de afirmar resultados reales**.

**Importante:** el test usa el flujo verdadero de login, y la aplicación puede actualizar sus facturas automáticas en cada petición, por lo que se recomienda utilizar exclusivamente la base de exposición o una base desechable.

### Consultar la API desde el navegador

Con Flask iniciado por `python app.py`:

1. Abre `http://127.0.0.1:5000/api/openapi.json` para ver el contrato.
2. Inicia sesión en `http://127.0.0.1:5000/login`.
3. En esa misma sesión, abre `http://127.0.0.1:5000/api/dashboard?months=3` para ver el JSON.
4. Abre `http://127.0.0.1:5000/api/dashboard?months=9`: debe devolver **400** con error JSON.
5. En ventana privada sin iniciar sesión, `http://127.0.0.1:5000/api/dashboard` debe responder **401**.

## Guion corto para exponer (3–4 minutos)

**Introducción:** «Elegimos el dashboard porque concentra los saldos, ingresos, gastos y gráficos del usuario. Como Schemathesis trabaja con APIs, añadimos una ruta JSON que consulta los mismos cálculos de la pantalla».

**Contrato:** «Este archivo OpenAPI define la ruta `GET /api/dashboard`, sus dos parámetros opcionales, las respuestas esperadas —200, 400 y 401— y los tipos de datos que tiene que devolver».

**Ejecución:** abrir terminal y ejecutar `python -m pytest tests/test_dashboard_schemathesis.py -v -s`. «Schemathesis genera automáticamente distintos casos y comprueba que el API respete el contrato, por ejemplo rangos válidos e inválidos para el número de meses».

**Verificaciones adicionales:** «También agregamos pruebas propias: sin login debe devolver 401, un parámetro incorrecto debe devolver 400 y el saldo disponible debe ser igual al saldo total menos el dinero reservado».

**Cierre:** «Con estas pruebas detectamos respuestas inesperadas y cambios que rompan la API antes de que afecten al dashboard. Esto valida la API del resumen, no la apariencia visual ni todas las operaciones financieras del sistema».

## Preguntas posibles del profesor

**¿Qué es OpenAPI?** Es una especificación que describe las rutas, parámetros, autenticación, respuestas y formatos de una API.

**¿Qué es Schemathesis?** Una herramienta que lee ese contrato y genera casos de prueba de forma automática.

**¿Qué significa fuzzing?** Variar entradas de forma automatizada para encontrar fallos o comportamientos inesperados, sin diseñar a mano cada valor.

**¿Qué hacen 200, 400 y 401?** 200 indica consulta correcta, 400 parámetros inválidos y 401 falta de autenticación.

**¿Por qué no probar la página HTML?** Schemathesis está diseñado para APIs. Para la parte visual se emplean herramientas de navegador como Playwright; nuestra prueba se concentra en los datos del dashboard.

**¿Se afectan las demás funciones?** No: añadimos una interfaz de consulta que utiliza los cálculos existentes, y protegemos las peticiones API sin sesión; los formularios HTML mantienen su flujo original.

**¿Qué NO demuestra esta prueba?** No prueba píxeles, estilo CSS, todas las rutas ni la exactitud de cada transacción histórica. Verifica el contrato de la API del dashboard y algunas invariantes de las cifras.
