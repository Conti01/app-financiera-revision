# Balance - Manual de usuario

Versión para la defensa del 27/10/2026. Aplicación local de finanzas personales en guaraníes (PYG).

## 1. Acceso y perfil

Inicia el servidor y abre http://127.0.0.1:5000. En Registro, completa nombre, correo y contraseña de al menos seis caracteres; repite la contraseña. Después del registro accedes a tu espacio personal. Para entrar nuevamente, utiliza tu correo y contraseña en Iniciar sesión.

Cada usuario tiene cuentas y movimientos propios. Las contraseñas se guardan mediante un hash de Werkzeug. La sesión de Flask usa una cookie firmada; en cada acceso se comprueba el usuario. No hay un administrador global en la interfaz. En los grupos existen permisos de propietario y participante.

En Configuración puedes actualizar tu perfil, cambiar la contraseña, elegir el tema y ocultar importes. Cierra la sesión al terminar. Los borradores de formularios duran hasta doce horas en la pestaña y no guardan contraseñas.

![Pantalla de acceso](docs/capturas/01-login.png)

## 2. Primer uso desde cero

La cuenta Efectivo se crea automáticamente con saldo cero. La pantalla inicial muestra accesos para configurar cuentas, elegir categorías y registrar dinero. Las categorías predeterminadas son sugerencias que puedes ocultar individualmente.

1. En Cuentas, agrega tus cuentas bancarias, billeteras o efectivo y el dinero que ya tenías como saldo inicial.
2. En Categorías, deja activas las que utilizas y crea las que falten.
3. Registra un ingreso real o, si recibiste un préstamo, utiliza Deudas y préstamos.
4. Después registra gastos y transferencias. Una salida requiere saldo disponible suficiente.

Si faltan categorías activas, el formulario de ingresos o gastos indica cómo activarlas y deshabilita Guardar. El saldo inicial se distingue de un ingreso del período. Evita registrar dos veces el mismo dinero.

## 3. Cuentas y saldo disponible

En Cuentas, completa nombre, tipo, institución opcional y saldo inicial no negativo. Hay efectivo, caja de ahorro, cuenta corriente, billetera digital y otras cuentas. Esta versión no habilita líneas de sobregiro para ningún tipo.

El saldo disponible es el saldo contable menos el dinero reservado para metas. Los gastos, transferencias, préstamos entregados y pagos de deudas utilizan ese disponible. Recibir un préstamo no exige saldo previo.

Puedes editar nombre y tipo de cuenta. Para archivarla, primero deja su saldo en cero, libera o archiva sus metas y bloquea las tarjetas de débito asociadas. Las cuentas archivadas conservan el historial y pueden restaurarse.

## 4. Categorías y conservación del historial

En Categorías, crea un nombre e indica si corresponde a ingreso o gasto. Puedes cambiar el nombre de tus categorías propias. Utiliza Ocultar para nuevos movimientos para desactivar una categoría; Volver a activar la recupera.

También puedes ocultar categorías predeterminadas: el cambio afecta solamente a tu usuario. Los movimientos anteriores, los filtros de historial y los reportes conservan sus categorías aunque estén ocultas. Al editar un movimiento histórico se permite conservar su categoría original; para cambiarla se exige una categoría activa.

![Categorías disponibles por usuario](docs/capturas/05-categorias.png)

## 5. Ingresos y gastos

Para un ingreso, selecciona cuenta de destino, categoría, importe, fecha y descripción opcional. Para un gasto, selecciona categoría y uno o varios medios de pago. La suma de los importes de los medios debe coincidir exactamente con el gasto.

Los importes muestran puntos de miles y coma decimal, por ejemplo 6.000.000 y 125.000,50. Los gastos e ingresos deben ser mayores que cero. No se aceptan fechas futuras para movimientos reales: utiliza Facturas para planificar gastos.

El pago puede hacerse desde una cuenta, débito o crédito. El débito utiliza el saldo de su cuenta asociada y valida el vencimiento de la tarjeta. El crédito utiliza su límite disponible y puede distribuirse en cuotas.

Los botones de envío evitan dobles clics y las claves de operación impiden duplicar una misma solicitud al reintentar. Si se interrumpe una respuesta, revisa primero el historial. Los errores de validación conservan los datos del formulario en la pestaña.

## 6. Transferencias, correcciones y anulaciones

En Transferencias, selecciona dos cuentas propias distintas, importe y fecha. Se descuenta el origen y se acredita el destino. La transferencia no se considera ingreso ni gasto.

En Movimientos, busca una operación y abre su descripción. Editar movimiento permite corregir los campos admitidos. El sistema detecta si otra edición modificó la operación y exige recargar para evitar sobrescribir cambios. Reducir o trasladar un ingreso no puede dejar una cuenta sin saldo para operaciones ya registradas.

Para anular, abre el detalle, completa el motivo en Anular movimiento y confirma. Se conserva el original y se registra una contrapartida que revierte los saldos. Si hay operaciones dependientes, primero debes anularlas. Los préstamos exigen anular sus pagos desde el más reciente al más antiguo. Un ingreso o depósito ya utilizado requiere reponer el disponible o corregir las salidas antes de anularlo.

## 7. Préstamos recibidos y dinero prestado

En Deudas y préstamos selecciona qué ocurrió. Recibí un préstamo significa que tú debes pagar; Presté dinero significa que la otra persona te debe devolver. Completa persona o entidad, capital y fecha de entrega.

Si seleccionas una cuenta, se registra el depósito recibido o la entrega realizada. El dinero recibido aumenta el saldo y crea una obligación, sin registrarse como ingreso económico. Prestar dinero requiere saldo disponible y crea una cuenta por cobrar, sin registrarse como gasto económico.

Si ese dinero ya está incluido en tus saldos, selecciona No mover dinero. Esta opción registra únicamente el acuerdo y evita duplicar el depósito o la salida.

Ejemplo: recibiste GNB 6.000.000 y tu caja de ahorro estaba en cero. Selecciona Recibí un préstamo, capital 6.000.000 y Caja de ahorro. El saldo pasa a 6.000.000 y se registra el préstamo por pagar.

## 8. Plan de cuotas del préstamo

Selecciona Cuotas con importe acordado. Completa cantidad de cuotas (entre 1 y 360), importe de cada cuota, frecuencia mensual, semanal o cada quince días, y primer vencimiento. La suma de las cuotas debe cubrir al menos el capital.

El importe es el acordado con la entidad, con su financiación incluida. La aplicación no calcula una oferta bancaria a partir de una tasa ni añade interés diario o mora en esta modalidad. Distribuye el capital proporcionalmente entre las cuotas, ajustando los centavos en la última, y toma la diferencia como costo de financiación. Es un registro simplificado del acuerdo, no una amortización bancaria francesa o alemana.

Ejemplo: capital de 6.000.000 en doce cuotas de 550.000. El total acordado es 6.600.000: capital 6.000.000 y financiación 600.000. Cada cuota distribuye 500.000 de capital y 50.000 de financiación. Un pago parcial de 275.000 aplicado a la primera cuota cubre 50.000 de financiación y 225.000 de capital.

Abre Calendario de cuotas para consultar importe, vencimiento, pendiente y estado. Los pagos se aplican a las cuotas más antiguas pendientes. Puedes pagar parcialmente, varias cuotas juntas o anticiparlas. Una cuota vencida se identifica por fecha sin generar recargos automáticos. En meses cortos se usa el último día disponible y luego se recupera el día ancla: 31 de enero, 28 o 29 de febrero, 31 de marzo.

En Registrar pago o Registrar cobro, selecciona el medio, importe y fecha real. El pago no puede superar el total pendiente. La financiación efectivamente pagada se refleja en los reportes; el capital no vuelve a contarse como gasto. Las próximas cuotas por pagar también se incluyen en la proyección del presupuesto.

![Primeras cuotas del calendario del préstamo](docs/capturas/04-calendario.png)

## 9. Pagos libres y anulación de préstamos

Para acuerdos sin cuota fija, utiliza Pagos libres con interés diario e indica la tasa anual y el vencimiento final opcional. El interés se calcula sobre el capital pendiente con base de 365 días. Cada pago cubre primero el interés acumulado y después el capital. No se acumula interés sobre interés.

Para corregir un pago, abre Pagos y cobros registrados, pulsa Ver / anular, anula el movimiento y vuelve a registrarlo correctamente. Si hay pagos posteriores, anúlalos primero. El cálculo de pendientes se reconstruye conservando la historia.

Para un préstamo cargado por error, pulsa Anular préstamo en su tarjeta y confirma. Si hubo un depósito o una entrega, se revierte en la misma operación. Si ya registraste pagos, primero debes anularlos. Las deudas canceladas o liquidadas dejan de aparecer entre los acuerdos pendientes; Ver también cerrados permite consultarlas. No se borran sus movimientos históricos.

![Acceso a pagos y anulación del préstamo](docs/capturas/06-anular-prestamo.png)

## 10. Tarjetas de débito y crédito

El débito se vincula con una cuenta propia. Puedes editar sus datos y estado. Los gastos validan que esté activa y no haya vencido. El crédito tiene un límite, tasa anual, día de cierre y vencimiento. Su detalle muestra ciclos y cuotas.

En compras con crédito, un solo pago no añade interés de financiación. En varias cuotas con interés se usa financiación simple: capital por (1 + tasa anual / 1200 por cantidad de cuotas). La última cuota ajusta el redondeo. Compra sin interés conserva solo el capital. Esta regla es una convención de la aplicación y debe explicarse en la defensa.

Pagar una tarjeta reduce el saldo de la cuenta y la deuda de la tarjeta, sin volver a contar la compra como gasto. Los pagos se asignan a los ciclos correspondientes. Sobre saldos de ciclos vencidos se aplica el interés mensual configurado (tasa anual / 12); el mínimo mostrado es orientativo del cinco por ciento.

En un préstamo, el campo Cuotas si financias este pago con tarjeta corresponde al nuevo cargo de tarjeta, no a las cuotas originales del préstamo. Ese pago reduce la deuda del préstamo y crea una obligación en la tarjeta.

## 11. Facturas y gastos recurrentes

En Facturas y recurrentes, registra descripción, categoría, importe esperado, frecuencia y próxima fecha. Las reglas generan facturas hasta treinta días por adelantado y conservan su día ancla. En facturas variables se usa el promedio de los tres últimos pagos disponibles para estimar el importe.

Antes de pagar puedes corregir importe y vencimiento de la factura. Pagarla genera el gasto correspondiente una sola vez. Puedes cancelar una factura pendiente y pausar o editar su regla para evitar nuevas generaciones. Lo ya pagado conserva su vínculo con el movimiento.

La actualización automática se ejecuta al acceder y cada minuto mientras el servidor iniciado con python app.py permanece activo. Con el servidor apagado se recupera al siguiente acceso.

## 12. Presupuestos y metas de ahorro

En Presupuesto, selecciona mes y categoría y define un límite. La vista compara lo gastado y el promedio de los tres meses completos anteriores. Desactivar un presupuesto conserva su importe histórico. La proyección combina gastos variables, facturas, ciclos de tarjetas y cuotas de préstamos próximas sin tratar sus pagos de capital como un nuevo gasto económico.

En Metas, define nombre, cuenta, importe objetivo y fecha opcional. Reservar no modifica el saldo contable: reduce el dinero disponible para gastar. Liberar devuelve el disponible. Al archivar una meta se libera su reserva. No puedes reservar más dinero del disponible ni liberar más del reservado.

## 13. Grupos y vaquitas

Un propietario crea un grupo e invita por correo a otro usuario registrado. La invitación se acepta dentro de la aplicación; no se envía correo externo. Los participantes admitidos pueden consultar el grupo y aportar o retirar fondos según sus permisos y participación disponible.

El propietario puede registrar un gasto de la vaquita y repartirlo entre participantes, conservando el total exacto al redondear. No se permite gastar más del fondo ni retirar una participación ya utilizada. Los grupos ajenos no están disponibles para otros usuarios. Un grupo no comparte automáticamente todas las cuentas personales.

## 14. Resumen, historial y reportes

El Resumen muestra patrimonio neto, saldos, reservas, deudas, participación en vaquitas e ingresos y gastos del mes. El patrimonio combina activos y obligaciones; el disponible informa cuánto puedes utilizar después de las reservas. El crédito disponible no se suma como dinero propio.

El gráfico de seis meses permite comparar ingresos y gastos. El desglose por categoría ayuda a identificar dónde se gasta. Los reintegros reducen el gasto y pueden producir un gasto neto negativo. Las transferencias, los saldos iniciales y el capital de préstamos no se mezclan con ingresos y gastos económicos.

En Movimientos puedes filtrar por fechas, tipo, cuenta, categoría y descripción, y consultar anulaciones. En Reportes selecciona el período y descarga CSV o PDF. Los reportes conservan los movimientos de categorías que ya no están disponibles para nuevas operaciones. Revisa primero las fechas si una operación no aparece.

![Resumen de una cuenta de prueba](docs/capturas/02-resumen.png)

## 15. Errores frecuentes y recuperación

- Saldo insuficiente: revisa la cuenta y sus reservas. Si recibiste dinero prestado, elige Recibí un préstamo; Presté dinero registra una salida.
- No hay categorías: crea o activa una antes de cargar ingresos o gastos.
- Cuotas inválidas: revisa cantidad, importe y primer vencimiento. El total debe cubrir el capital.
- No se puede anular: revisa pagos posteriores, reintegros o dinero del depósito ya utilizado.
- Formulario vencido: recarga y revisa el borrador recuperado antes de guardar.
- Respuesta interrumpida: comprueba el historial antes de repetir. Un reintento de la misma solicitud no crea otro movimiento.
- Retroceder o avanzar en el navegador: las páginas recuperadas desde la caché se recargan; revisa saldos y borradores antes de continuar.

Esta versión funciona localmente en PYG y no realiza conversiones, conciliación bancaria ni conexiones con bancos. Los planes antiguos conservan su modalidad de interés diario; las cuotas acordadas se configuran al registrar un nuevo préstamo. Para corregir el plan de un préstamo nuevo, anúlalo y vuelve a registrarlo, anulando antes sus pagos si existen.
