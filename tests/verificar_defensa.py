"""Casos del profesor. Ejecuta HTTP y SQL en una base desechable, nunca en datos reales."""
import json
import re
import subprocess
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import tests.verificar_fase1 as base
import tests.verificar_fase2 as suite


def probar():
    base.BASE = suite.BASE
    original = base.Cliente.pedir

    def pedir(self, path, data=None, error=False):
        if data is not None:
            if not getattr(self, 'csrf', None):
                self.pedir('/login')
            data = {'_csrf': self.csrf, '_request_id': str(uuid4()), **data}
        result = original(self, path, data, error)
        found = re.search(r'name="_csrf" value="([^"]+)"', result)
        if found:
            self.csrf = found[1]
        self.last_html = result
        return result

    base.Cliente.pedir = pedir
    one, sql, balance = base.uno, base.sql, base.saldo
    c = base.Cliente(); user = c.registrar()
    other = base.Cliente(); other_user = other.registrar()
    cash = one("SELECT id FROM accounts WHERE user_id=%s AND type='CASH'", (user,))['id']
    today = date.today(); when = today.isoformat()
    inc = one("SELECT id FROM categories WHERE user_id IS NULL AND kind='INCOME' LIMIT 1")['id']
    exp = one("SELECT id FROM categories WHERE user_id IS NULL AND kind='EXPENSE' LIMIT 1")['id']
    from balance.db.connection import obtener_conexion
    from balance.domain.finance import estado_deuda

    def state(debt):
        cn = obtener_conexion(); cur = cn.cursor(dictionary=True)
        try:
            return estado_deuda(cur, debt, user)
        finally:
            cur.close(); cn.close()

    def count():
        return one('SELECT COUNT(*) n FROM financial_transactions WHERE user_id=%s', (user,))['n']

    c.pedir('/'); assert 'Empieza con tus datos' in c.last_html
    c.pedir('/cuentas', {'name':'Saldo imposible','type':'SAVINGS','initial_balance':'-1'}, error=True)
    assert one("SELECT COUNT(*) n FROM accounts WHERE user_id=%s AND name='Saldo imposible'", (user,))['n'] == 0
    expense = {'category_id':exp,'amount':'1','payment_method':'ACCOUNT:'+cash,'payment_amount':'1','occurred_at':when}
    c.pedir('/gastos', expense, error=True)
    assert balance(cash) == 0 and count() == 0
    c.pedir('/deudas', {'direction':'RECEIVABLE','contact_name':'Entrega sin fondos','original_amount':'6000000','disbursement_account_id':cash,'issued_on':when}, error=True)
    assert one('SELECT COUNT(*) n FROM debts WHERE created_by_user_id=%s', (user,))['n'] == 0
    suite.ok('Primer uso, saldo inicial negativo y salidas sin fondos rechazadas sin escrituras')

    c.pedir('/cuentas', {'name':'Caja de ahorro del préstamo','type':'SAVINGS'})
    bank = one("SELECT id FROM accounts WHERE user_id=%s AND name='Caja de ahorro del préstamo'", (user,))['id']
    loan = {'direction':'PAYABLE','contact_name':'GNB de prueba','original_amount':'6000000','issued_on':when,
            'repayment_mode':'FIXED','loan_installment_count':'12','loan_installment_amount':'550000',
            'loan_frequency':'MONTHLY','first_due_on':when,'disbursement_account_id':bank,'description':'Préstamo de prueba con cuotas'}
    for bad in [{'loan_installment_count':'0'}, {'loan_installment_amount':'1'}, {'first_due_on':(today-timedelta(days=1)).isoformat()}, {'loan_frequency':'INVALID'}]:
        c.pedir('/deudas', {**loan, **bad}, error=True)
    assert balance(bank) == 0 and count() == 0
    key = str(uuid4())
    c.pedir('/deudas', {**loan, '_request_id':key}); c.pedir('/deudas', {**loan, '_request_id':key})
    debt = one('SELECT id,disbursement_transaction_id FROM debts WHERE created_by_user_id=%s', (user,))
    s = state(debt['id'])
    assert s['principal'] == 6000000 and s['interest'] == 600000 and len(s['installments']) == 12
    assert balance(bank) == 6000000
    c.pedir('/'); assert '₲ 6.000.000' in c.last_html
    # El capital recibido no debe aparecer como ingreso ni gasto económico.
    from balance.domain.analytics import eventos
    assert eventos(user, today, today+timedelta(days=1)) == []
    other.pedir('/deudas/'+debt['id']+'/cancelar', {}, error=True)
    assert state(debt['id'])['pending'] == 6600000
    suite.ok('Préstamo recibido desde saldo cero, 12 cuotas exactas, validaciones, duplicados y aislamiento')

    endpoint='/deudas/'+debt['id']+'/pagar'
    def pay(amount):
        c.pedir(endpoint, {'account_id':bank,'amount':str(amount),'occurred_at':when})
    pay(275000)
    p=one('SELECT * FROM debt_payments WHERE debt_id=%s',(debt['id'],))
    assert p['interest_amount']==50000 and p['principal_amount']==225000
    assert state(debt['id'])['installments'][0]['status']=='Parcial'
    pay(275000)
    assert state(debt['id'])['installments'][0]['status']=='Pagada'
    pay(1100000)
    assert sum(i['status']=='Pagada' for i in state(debt['id'])['installments'])==3
    c.pedir('/deudas/'+debt['id']+'/cancelar', {}, error=True)
    c.pedir('/movimientos/'+p['transaction_id']+'/anular', {'reason':'Orden incorrecto'}, error=True)
    for p in sql('SELECT transaction_id FROM debt_payments WHERE debt_id=%s ORDER BY payment_order DESC',(debt['id'],)):
        c.pedir('/movimientos/'+p['transaction_id']+'/anular', {'reason':'Corregir pago'})
    assert state(debt['id'])['pending']==6600000 and balance(bank)==6000000
    suite.ok('Pagos parciales, varias cuotas, capital/interés y anulación en orden inverso')

    # No se permite cancelar dinero ya utilizado ni dejar saldos negativos.
    c.pedir('/transferencias', {'source_account_id':bank,'destination_account_id':cash,'amount':'100','occurred_at':when})
    c.pedir('/deudas/'+debt['id']+'/cancelar', {}, error=True)
    assert state(debt['id'])['status']=='OPEN'
    c.pedir('/transferencias', {'source_account_id':cash,'destination_account_id':bank,'amount':'100','occurred_at':when})
    c.pedir('/deudas/'+debt['id']+'/cancelar', {})
    assert balance(bank)==0 and state(debt['id'])['status']=='CANCELLED'
    assert 'GNB de prueba' not in c.last_html
    c.pedir('/deudas?cerradas=1'); assert 'GNB de prueba' in c.last_html and 'Cancelada' in c.last_html
    suite.ok('Anulación directa revierte depósito, conserva historial y oculta acuerdos cerrados')

    c.pedir('/ingresos', {'account_id':cash,'category_id':inc,'amount':'1000','occurred_at':when,'description':'Fondos para categorías'})
    income=one("SELECT id FROM financial_transactions WHERE user_id=%s AND description='Fondos para categorías'",(user,))['id']
    c.pedir('/gastos', {**expense,'amount':'100','payment_amount':'100','description':'Gasto histórico'})
    c.pedir('/categorias/'+exp+'/disponibilidad', {'enabled':'0'})
    c.pedir('/gastos'); assert f'value="{exp}"' not in c.last_html
    other.pedir('/gastos'); assert f'value="{exp}"' in other.last_html
    before=count(); c.pedir('/gastos', expense, error=True); assert count()==before
    c.pedir('/historial'); assert 'Gasto histórico' in c.last_html
    assert sum(e['amount'] for e in eventos(user,today,today+timedelta(days=1)) if e['kind']=='expense')==100
    c.pedir('/movimientos/'+income+'/editar', {'revision':'1','amount':'50','account_id':cash,'category_id':inc,'occurred_at':when}, error=True)
    c.pedir('/movimientos/'+income+'/anular', {'reason':'Ingreso ya gastado'}, error=True)
    assert balance(cash)==900
    c.pedir('/categorias/'+exp+'/disponibilidad', {'enabled':'1'})
    c.pedir('/gastos'); assert f'value="{exp}"' in c.last_html
    suite.ok('Categorías por usuario, historia intacta y correcciones que respetan saldo disponible')

    # El día 31 se conserva al pasar por febrero y la última cuota ajusta centavos.
    from balance.domain.defense import plan_cuotas
    plan=plan_cuotas({'repayment_mode':'FIXED','loan_installment_count':'3','loan_installment_amount':'40',
                     'loan_frequency':'MONTHLY','first_due_on':'2028-01-31'}, Decimal('100'),date(2028,1,1))
    assert [i['due_on'] for i in plan]==[date(2028,1,31),date(2028,2,29),date(2028,3,31)]
    assert sum(i['principal'] for i in plan)==100 and sum(i['interest'] for i in plan)==20
    suite.ok('Calendario de fin de mes, año bisiesto y redondeo exacto')

    # Evidencia de interfaz con datos sintéticos; reutiliza el servidor de la base temporal.
    c.pedir('/deudas', {**loan,'description':'Préstamo para capturas de la defensa'})
    output=Path('backups/defensa'); output.mkdir(parents=True,exist_ok=True)
    email=one('SELECT email FROM users WHERE id=%s',(user,))['email']
    config={'base':suite.BASE,'email':email,'password':'PruebaFase1-2026','output':str(output.resolve())}
    (output/'contexto.json').write_text(json.dumps(config),encoding='utf-8')
    subprocess.run(['node','qa/verificar_defensa_ui.cjs',str(output/'contexto.json')],check=True)
    suite.ok('Interfaz real, formularios, móvil y capturas del manual')


if __name__ == '__main__':
    suite.run_tests=probar
    suite.main()
