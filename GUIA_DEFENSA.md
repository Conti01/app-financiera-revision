# Guion y pruebas para la defensa

## Preparación

Iniciar MariaDB/XAMPP y ejecutar `.\.venv\Scripts\python.exe app.py`. Abrir http://127.0.0.1:5000. Conservar los datos existentes. Usar un usuario recién registrado para demostrar el primer uso y otro con información sintética para los resúmenes. Todos los integrantes deben poder explicar lo que muestran.

El manual corresponde a la versión actual. No es necesario entregar UML para lo solicitado en esta materia. Utilizar ESTADO_DEFENSA.md como registro vigente de las verificaciones.

## Recorrido sugerido

1. Acceso: mostrar intento inválido, registro, sesión y cierre de sesión. Explicar Flask, hash de contraseña de Werkzeug, cookie firmada, control de usuario en servidor, CSRF y aislamiento entre usuarios.
2. Primer uso: mostrar Efectivo en cero, guía inicial, creación de una caja de ahorro y categorías personalizadas. Ocultar una predeterminada y demostrar que el otro usuario conserva su selección.
3. Validaciones: intentar un gasto sin dinero y una cuenta con saldo inicial negativo. Explicar que no se implementan líneas de sobregiro. Los mensajes indican el paso necesario.
4. Movimientos: registrar un ingreso de 3.000.000, gasto de 125.000 y transferencia de 500.000 a otra cuenta. Mostrar separador de miles y saldos. Intentar un importe negativo, una fecha futura y un gasto dividido cuya suma sea incorrecta.
5. Corrección: registrar un importe equivocado, editarlo, comprobar los saldos y mostrar la auditoría. Anular otra operación y explicar original más contrapartida. Mostrar que un ingreso ya gastado no puede anularse dejando saldo insuficiente.
6. Historial: registrar un gasto en Educación, ocultar la categoría y comprobar que desaparece del formulario nuevo, pero permanece en el historial y los reportes del período usado.
7. Préstamo: recibir 6.000.000 en una cuenta vacía con doce cuotas de 550.000. Mostrar calendario, primer vencimiento y financiación incluida. Registrar un pago parcial de 275.000 y luego completar la cuota. Diferenciar deuda por pagar de deuda por cobrar.
8. Anulación: intentar cancelar el préstamo con pagos, mostrar el mensaje, anular pagos desde el más reciente y después pulsar Anular préstamo. Verificar reversión del depósito y consultar Ver también cerrados.
9. Tarjetas: compra, cuotas, cierre y pago. Explicar que pagar la tarjeta reduce una obligación y no duplica el gasto. Distinguir las cuotas del préstamo de financiar un pago con tarjeta.
10. Recurrentes y reservas: generar una factura, ajustar su importe y pagarla una vez. Reservar y liberar dinero de una meta. Mostrar que cambia el disponible y no el saldo contable.
11. Segundo perfil: mostrar seis meses, gastos por categoría, historial filtrado y exportaciones CSV/PDF. Explicar para qué decisión del usuario sirve cada indicador. Mostrar proyección con cuotas próximas de préstamos.
12. Grupos, si se presentan: invitación interna, aceptación, aportes, gasto compartido y permisos. Finalizar cerrando sesión.

## Reparto entre integrantes

Asignar los bloques de acceso/configuración, movimientos/validación, préstamos/tarjetas y reportes/pruebas según la cantidad de miembros. Cada persona debe mostrar al menos un caso correcto y uno de error, y explicar una decisión de diseño.

## Casos a comprobar antes de presentar

- Usuario nuevo sin movimientos: guía visible y saldos en cero.
- Falta de categorías: enlace para configurar y guardado deshabilitado.
- Campos vacíos, negativos, fechas inválidas o futuras: rechazo sin asientos parciales.
- Gasto o transferencia mayor al disponible: rechazo, también con Efectivo.
- Recibir préstamo con saldo cero: depósito correcto, sin ingreso económico ficticio.
- Prestar dinero sin saldo: rechazo sin crear deuda ni contacto parcial.
- Cuotas: pagos parciales, múltiples, anticipados, vencidos y último redondeo exacto.
- Fechas mensuales: 31 de enero, febrero y 31 de marzo, incluyendo año bisiesto.
- Anulaciones: contrapartida exacta, dependencias respetadas y cerrados consultables.
- Categoría desactivada: historial intacto y preferencia aislada por usuario.
- Doble clic y reintento: una sola operación.
- Volver atrás, avanzar y recargar: saldos consistentes y borradores sin contraseñas.
- Reportes: transferencias y capital de préstamos excluidos de ingresos/gastos.
- Navegación móvil: formularios utilizables sin desbordamiento horizontal de la página.

## Comandos de comprobación

`python verificar_fase2.py`: pruebas funcionales ampliadas contra una base temporal.

`python verificar_defensa.py`: requisitos nuevos, saldos, cuotas, categorías, anulación y navegador con datos sintéticos.

`python verificar_fase3.py`: navegación y recuperación en navegador, utilizando la infraestructura local de Playwright.

`node verificar_importes.cjs`: separadores de miles y envío exacto de importes en navegador.

Las pruebas requieren MariaDB/XAMPP. Las de navegador requieren Brave y Playwright en la ubicación documentada por los scripts. No ejecutarlas simultáneamente: utilizan el puerto 5001 para su servidor temporal.

## Decisiones que deben saber defender

- Borrado lógico: se ocultan categorías y se anulan operaciones conservando evidencia.
- Sin sobregiro: todas las salidas se limitan al saldo menos reservas.
- Préstamo recibido: crea efectivo y obligación; su capital no es ingreso económico.
- Cuotas acordadas: el usuario transcribe el total pactado; el reparto de capital es proporcional y no replica una amortización bancaria. No se calcula mora automática.
- Reportes: separan movimientos de dinero de ingresos y gastos económicos.
- Límites: PYG, aplicación local, sin conexión bancaria ni correo externo. Las convenciones de financiación son explícitas en el manual y la interfaz.
