# Preparación para la defensa - 27/10/2026

## Cambios realizados

- Préstamos recibidos y entregados con textos diferenciados. Recibir dinero no exige saldo previo; entregarlo valida disponible.
- Modalidad de cuotas acordadas: entre 1 y 360, importe, frecuencia y primer vencimiento; vista previa del total y financiación. Calendario con pagos parciales, anticipados y múltiples, estados por fecha y redondeo final exacto.
- Modalidad anterior de interés diario preservada para acuerdos existentes. Las cuotas acordadas no suman interés diario ni mora automática; el reparto de capital es proporcional y se explica en interfaz y manual.
- Anulación directa en la tarjeta del préstamo, reversión atómica del depósito/entrega, protección de pagos dependientes y saldos ya utilizados. Acuerdos cerrados consultables mediante un filtro y ocultos por defecto.
- Categorías predeterminadas ocultables por usuario, categorías propias editables y reactivables. Historial y reportes conservados. Nuevos movimientos y presupuestos validan la disponibilidad; ediciones permiten conservar su categoría histórica.
- Todas las cuentas, incluido Efectivo, validan saldo menos reservas. Los saldos iniciales nuevos no pueden ser negativos. Las reducciones de ingresos y las anulaciones comprueban que no consuman dinero ya utilizado.
- Guía inicial para usuarios sin movimientos; formularios sin categorías muestran el paso necesario y deshabilitan Guardar.
- Proyección de presupuesto incorpora cuotas de préstamos próximas y vencidas pendientes.
- Manual de usuario con capturas sintéticas, PDF y acceso desde el menú; guion de defensa y lista de casos de error.

## Verificaciones

- `verificar_fase2.py`: diez grupos ampliados correctos, incluidos los flujos de fase 1. Se financiaron expresamente las cuentas de las pruebas que antes dependían de sobregirar Efectivo.
- `verificar_defensa.py`: siete grupos correctos: validación sin escrituras, préstamo recibido desde saldo cero, cuotas, parciales y múltiples, reversión, aislamiento, historial de categorías, redondeo y calendario bisiesto.
- Navegador de defensa: cuatro pantallas a 375/768/1440 px, formularios de ambas modalidades, separación de miles y dirección del préstamo. Sin errores JS/500 ni desbordamientos de página.
- `verificar_fase3.py`: veintiuna pantallas a tres anchos, formulario recuperable, confirmación cancelada, menú móvil, respuesta interrumpida con reintento y preferencia persistente. Sin fallos de navegador en la ronda final. Comprobación independiente de un gasto de 52,37 sin duplicación y datos reales conservados mediante SHA-256.
- `verificar_importes.cjs`: separación de miles, decimales con coma, edición, importes pegados, medios repetidos y envío HTML real.
- `verificar_formularios.cjs`: seis grupos correctos de borradores, recuperación, caducidad, contraseñas excluidas, doble envío y confirmaciones.
- Python y JavaScript: comprobación de sintaxis. PDF generado con ReportLab, renderizado con Poppler y revisado visualmente.
- Aplicación local reiniciada en http://127.0.0.1:5000; acceso real con sesión a préstamos, categorías, cuentas y manual PDF comprobado. El respaldo de código y de base previo al reinicio se conserva en el respaldo externo de la limpieza.

Las pruebas funcionales y de navegador usaron esquemas temporales eliminados al finalizar. Las capturas del manual contienen únicamente datos sintéticos.

## Limpieza de la carpeta

Se retiraron 207,01 MB: entorno de macOS, referencias, respaldos anteriores, temporales, caché, registros, informes históricos, el alias SQL obsoleto, una captura sin uso en el manual y el paquete viejo. El material quedó fuera del proyecto en `Documentos/Respaldos app financiera/limpieza-20261027-164916/`, con manifiesto de 5.360 archivos y cantidades/tamaños verificados.

Se conservan el entorno activo, la clave de sesión, código, migraciones, pruebas, manual, capturas utilizadas y paquete vigente. El servidor reiniciado guarda sus registros en `%LOCALAPPDATA%/Balance/logs/`. Las pruebas pueden regenerar carpetas de evidencias al ejecutarse.

## Archivos de entrega

- `output/pdf/Manual_de_usuario_Balance.pdf`: manual imprimible.
- `MANUAL_USUARIO.md`: fuente editable del manual.
- `GUIA_DEFENSA.md`: recorrido, participación y casos de prueba.
- `migracion_defensa.sql`: dos tablas aditivas; el inicio también las asegura automáticamente.
- `entrega/Balance_defensa_2026-10-27.zip`: proyecto actualizado, sin claves, base de datos personal, registros ni entornos virtuales.

## Alcance

Aplicación local en PYG, sin sobregiro, conversión ni integración bancaria. Las cuotas acordadas registran un importe fijo transcrito del contrato; no replican amortización bancaria variable ni calculan comisiones o seguros por separado. No se validaron dispositivos físicos ni otros motores aparte de Chromium/Brave. El grupo debe ensayar la exposición y comprender las convenciones documentadas.
