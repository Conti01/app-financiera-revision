"""Categorías personales y calendario de cuotas acordadas de préstamos."""
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from balance.db.connection import obtener_conexion
from balance.domain.finance import CENTAVO, CERO, consultar, dinero, fecha, sumar_meses, uid


def preparar_esquema():
    cn = obtener_conexion()
    try:
        cur = cn.cursor()
        source = (Path(__file__).resolve().parents[2] / 'database' / 'migrations' / '003_defensa.sql').read_text(encoding='utf-8')
        source = '\n'.join(line for line in source.splitlines() if not line.lstrip().startswith('--'))
        for statement in source.split(';'):
            if statement.strip():
                cur.execute(statement)
        cn.commit()
        cur.close()
    finally:
        cn.close()


def categorias_usuario(user, kind=None, todas=False, cur=None):
    cn = None
    try:
        if cur is None:
            cn = obtener_conexion()
            cur = cn.cursor(dictionary=True)
        where = ['(c.user_id IS NULL OR c.user_id=%s)']
        params = [user, user]
        if kind:
            where.append('c.kind=%s')
            params.append(kind)
        if not todas:
            where.append('c.is_active=TRUE AND COALESCE(s.is_enabled,TRUE)=TRUE')
        return consultar(cur, '''SELECT c.*, (c.is_active AND COALESCE(s.is_enabled,TRUE)) available
 FROM categories c LEFT JOIN user_category_settings s ON s.category_id=c.id AND s.user_id=%s
 WHERE ''' + ' AND '.join(where) + ' ORDER BY c.kind,c.name', tuple(params))
    finally:
        if cn:
            cur.close()
            cn.close()


def plan_cuotas(form, principal, issued):
    """El usuario transcribe el importe acordado; no se inventa una tasa bancaria."""
    mode = form.get('repayment_mode', 'DAILY')
    if mode == 'DAILY':
        return []
    if mode != 'FIXED':
        raise ValueError('Seleccione una modalidad de devolución válida.')
    try:
        count = int(form.get('loan_installment_count', ''))
    except (ValueError, TypeError):
        raise ValueError('Ingrese entre 1 y 360 cuotas para el préstamo.')
    if not 1 <= count <= 360:
        raise ValueError('Ingrese entre 1 y 360 cuotas para el préstamo.')
    amount = dinero(form.get('loan_installment_amount'))
    total = dinero(amount * count)
    if total < principal:
        raise ValueError('La suma de las cuotas no puede ser menor que el capital del préstamo.')
    first = fecha(form.get('first_due_on'))
    frequency = form.get('loan_frequency', 'MONTHLY')
    if first < issued or frequency not in {'MONTHLY', 'WEEKLY', 'FORTNIGHTLY'}:
        raise ValueError('Revise la frecuencia y el primer vencimiento: no puede ser anterior a la entrega.')
    # Capital proporcional al total acordado; la última cuota ajusta centavos.
    capital = (principal / count).quantize(CENTAVO, rounding=ROUND_HALF_UP)
    remaining = principal
    result = []
    for index in range(count):
        part = min(capital, remaining) if index < count - 1 else remaining
        if part <= 0 or part > amount:
            raise ValueError('El importe no permite distribuir el capital con dos decimales. Revise las cuotas.')
        due = (sumar_meses(first, index, first.day) if frequency == 'MONTHLY'
               else first + timedelta(days=index * (7 if frequency == 'WEEKLY' else 15)))
        result.append({'number': index + 1, 'due_on': due, 'principal': part, 'interest': amount - part})
        remaining -= part
    return result


def guardar_plan(cur, debt_id, schedule):
    for item in schedule:
        cur.execute('''INSERT INTO debt_installments
 (id,debt_id,installment_number,due_on,principal_amount,interest_amount) VALUES (%s,%s,%s,%s,%s,%s)''',
                    (uid(), debt_id, item['number'], item['due_on'], item['principal'], item['interest']))


def estado_plan(cur, debt_id, paid, on=None, closed=False):
    on = on or date.today()
    rows = consultar(cur, 'SELECT * FROM debt_installments WHERE debt_id=%s ORDER BY installment_number', (debt_id,))
    for item in rows:
        item['total'] = item['principal_amount'] + item['interest_amount']
        applied = min(paid, item['total'])
        paid -= applied
        item['interest_pending'] = max(CERO, item['interest_amount'] - applied)
        item['principal_pending'] = item['principal_amount'] - max(CERO, applied - item['interest_amount'])
        item['pending'] = item['interest_pending'] + item['principal_pending']
        item['status'] = ('Cancelada' if closed else 'Pagada' if not item['pending'] else
                          'Vencida' if item['due_on'] < on else 'Parcial' if applied else 'Pendiente')
    return rows
