# Reorganización de la actualización para defensa

Se separaron las responsabilidades de la aplicación en paquetes `balance.db`, `balance.domain` y `balance.web`. `app.py` conserva el punto de entrada para PyCharm, los endpoints Flask y la ubicación de `templates/` y `static/`.

Se agregaron los cambios de la versión de defensa: `balance.domain.defense`, la migración `003_defensa.sql`, el manual PDF, la guía, el script de generación y las pruebas asociadas.

Las pruebas se movieron a `tests/` y `qa/` y se ajustaron las rutas de Windows/XAMPP para CachyOS. Los scripts de pruebas utilizan las herramientas SQL en el `PATH` y paquetes Node locales en `qa/node_modules`.

No se alteraron deliberadamente las fórmulas financieras. Queda pendiente la comprobación funcional HTTP/MariaDB en el equipo del usuario.
