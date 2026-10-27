# Balance — Finanzas personales

Aplicación local de finanzas personales con Flask y MariaDB/XAMPP. Permite gestionar cuentas, ingresos, gastos, tarjetas, presupuestos, deudas, metas, grupos y reportes CSV/PDF.

## Requisitos

- Python 3.14 (versión usada en este proyecto).
- MariaDB, disponible por ejemplo con XAMPP.
- Las dependencias de `requirements.txt`.

## Instalación en Windows

Desde PowerShell, en la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Con MariaDB iniciado, abrir su consola (en XAMPP, `C:\xampp\mysql\bin\mysql.exe -u root -p`) y ejecutar estos comandos. Reemplazar las rutas por la ubicación del proyecto, usando `/`:

```sql
CREATE DATABASE app_finanzas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE app_finanzas;
SET NAMES utf8mb4;
SOURCE C:/ruta/al/proyecto/Database_MariaDB_XAMPP.sql;
SOURCE C:/ruta/al/proyecto/migracion_fase2.sql;
SOURCE C:/ruta/al/proyecto/migracion_defensa.sql;
```

Importar primero el esquema y después la migración, en una base nueva. Para una base existente, conservar sus datos y seguir las migraciones correspondientes.

Configurar la conexión mediante variables de entorno si difiere de los valores locales predeterminados:

```powershell
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = "root"
$env:DB_PASSWORD = "tu_clave_local"
$env:DB_NAME = "app_finanzas"
.\.venv\Scripts\python.exe app.py
```

Abrir http://127.0.0.1:5000. Se puede registrar una cuenta o usar la cuenta de demostración local: `demo@app-finanzas.local`, contraseña `demo1234`.

## Versión para la defensa

Consultar `MANUAL_USUARIO.md`, `output/pdf/Manual_de_usuario_Balance.pdf`, `GUIA_DEFENSA.md` y `ESTADO_DEFENSA.md`. El manual también está disponible dentro de la aplicación en **Manual de uso**.

La versión agrega cuotas acordadas de préstamos, anulación directa con reversión del depósito, acuerdos cerrados consultables, disponibilidad de categorías por usuario y guía de primer uso. Todas las cuentas requieren saldo disponible para realizar salidas; no se implementan sobregiros. Los saldos iniciales nuevos no pueden ser negativos.

El paquete actualizado es `entrega/Balance_defensa_2026-10-27.zip`.

`migracion_defensa.sql` crea dos tablas adicionales y conserva los registros anteriores. La aplicación también asegura esas tablas al iniciarse. Los préstamos existentes mantienen su modalidad de interés diario; los planes de cuotas se eligen al registrar un nuevo acuerdo.

Las cuotas acordadas registran cantidad, importe, frecuencia y primer vencimiento. El importe total pactado incluye la financiación; no se le suma otra tasa. El capital se reparte proporcionalmente, con ajuste final de centavos. No se calcula mora automática ni amortización bancaria francesa/alemana.

Pruebas nuevas: `python verificar_defensa.py` (HTTP, SQL y navegador en una base temporal). Ejecutar las suites de integración de una en una porque utilizan el puerto 5001. `generar_manual.py` regenera el PDF con ReportLab y las fuentes Segoe UI de Windows; las capturas sintéticas están en `docs/capturas/`.

La aplicación genera `.secret_key` automáticamente. También admite la variable de entorno `SECRET_KEY`. Las variables se leen del entorno del proceso; el proyecto no carga archivos `.env` automáticamente.

## Archivos para GitHub

Versionar el código Python, `templates/`, `static/`, los scripts SQL de estructura y migración, las pruebas, la documentación, `requirements.txt` y `.gitignore`.

Los entornos virtuales, claves, registros, respaldos, referencias y ZIP quedan excluidos mediante `.gitignore`. No hace falta subir dependencias comprimidas: se instalan con `pip`.

El único paquete de entrega es `entrega/Balance_defensa_2026-10-27.zip`. Para compartir el código, extraerlo y subir su contenido, incluyendo `.gitignore`.

La limpieza del 27/10/2026 retiró el entorno de macOS, referencias, respaldos anteriores, registros, temporales, informes históricos y el paquete viejo. Se conservaron en un respaldo externo dentro de `Documentos/Respaldos app financiera/`, con un manifiesto y verificación de cantidades y tamaños. `ESTADO_DEFENSA.md` es el informe vigente.

El entorno `.venv` y la clave `.secret_key` se conservan para ejecutar la aplicación local y mantener sus sesiones. El servidor iniciado tras la limpieza escribe sus registros en `%LOCALAPPDATA%/Balance/logs/`.

## Verificaciones existentes

`verificar_fase1.py`, `verificar_fase2.py` y `verificar_fase3.py` contienen pruebas funcionales y de integración. Revisar sus requisitos antes de ejecutarlas: algunas dependen de MariaDB/XAMPP, rutas locales de Windows y herramientas de navegador instaladas en `%TEMP%`.

`verificar_fase2.py` genera los HTML de prueba en `backups/` que necesita `verificar_formularios.cjs`. Ejecutar esa fase antes de la comprobación de formularios. Las pruebas regeneran sus capturas y archivos temporales; esos resultados no forman parte de la entrega.

El servidor se inicia en `127.0.0.1`; estas instrucciones describen el uso local del proyecto.
