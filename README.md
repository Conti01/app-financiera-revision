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

La aplicación genera `.secret_key` automáticamente. También admite la variable de entorno `SECRET_KEY`. Las variables se leen del entorno del proceso; el proyecto no carga archivos `.env` automáticamente.

## Archivos para GitHub

Versionar el código Python, `templates/`, `static/`, los scripts SQL de estructura y migración, las pruebas, la documentación, `requirements.txt` y `.gitignore`.

Los entornos virtuales, claves, registros, respaldos, referencias y ZIP quedan excluidos mediante `.gitignore`. No hace falta subir dependencias comprimidas: se instalan con `pip`.

La limpieza del 27/10/2026 deja dos archivos locales:

- `entrega/finanzas-github.zip`: copia del proyecto preparada para compartir. Para subirlo a un repositorio, extraerlo y subir su contenido, incluyendo `.gitignore`.
- `archivos-locales/respaldos-y-referencias-20261027.zip`: respaldo del material anterior, referencias y evidencias. Conservar localmente; puede contener datos de la aplicación.

Los informes `FASE*_ESTADO.md` y `ROADMAP.md` documentan verificaciones históricas; sus rutas de evidencias originales se encuentran en el ZIP local.

Los originales de respaldos, referencias y archivos obsoletos permanecen en la carpeta local porque la política de ejecución bloqueó su borrado. Se excluyen del paquete para GitHub; el ZIP local se verificó comparando SHA-256 de cada archivo.

## Verificaciones existentes

`verificar_fase1.py`, `verificar_fase2.py` y `verificar_fase3.py` contienen pruebas funcionales y de integración. Revisar sus requisitos antes de ejecutarlas: algunas dependen de MariaDB/XAMPP, rutas locales de Windows y herramientas de navegador instaladas en `%TEMP%`.

`verificar_fase2.py` genera los HTML de prueba en `backups/` que necesita `verificar_formularios.cjs`. Ejecutar esa fase antes de la comprobación de formularios en una instalación nueva. Los HTML ya generados se conservan localmente.

El servidor se inicia en `127.0.0.1`; estas instrucciones describen el uso local del proyecto.
