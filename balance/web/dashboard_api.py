"""API JSON del dashboard, destinada también a pruebas de contrato OpenAPI.

Reutiliza el cálculo del resumen HTML; no modifica movimientos contables.
"""
import json
import re
from decimal import Decimal
from pathlib import Path

from flask import Blueprint, jsonify, request, session

from balance.domain.analytics import datos, panel


dashboard_api = Blueprint("dashboard_api", __name__, url_prefix="/api")


def _importe(value):
    """JSON monetario exacto como texto decimal, sin errores de coma flotante."""
    return format(Decimal(value), ".2f")


@dashboard_api.get("/openapi.json")
def openapi():
    ruta = Path(__file__).resolve().parents[2] / "openapi" / "dashboard.json"
    return jsonify(json.loads(ruta.read_text(encoding="utf-8")))


@dashboard_api.get("/dashboard")
def resumen_dashboard():
    meses = request.args.get("months", "6")
    if not re.fullmatch(r"[1-6]", meses):
        return jsonify(error="months debe ser un entero entre 1 y 6"), 400
    incluir = request.args.get("include_accounts", "true").lower()
    if incluir not in {"true", "false"}:
        return jsonify(error="include_accounts debe ser true o false"), 400

    usuario = session["user_id"]  # la validación de sesión la hace exigir_sesion()
    registro = datos(
        "SELECT COUNT(*) n FROM financial_transactions "
        "WHERE user_id=%s AND voided_at IS NULL",
        (usuario,),
        True,
    )
    resumen = panel(usuario)
    montos = {
        "net_worth": "patrimonio",
        "balance": "saldo",
        "available": "disponible",
        "reserved": "reservado",
        "monthly_income": "ingresos",
        "monthly_expenses": "gastos",
        "credit_card_debt": "credito",
        "loans_payable": "por_pagar",
        "loans_receivable": "por_cobrar",
        "group_balance": "en_vaquitas",
    }
    cuentas = [
        {
            "name": cuenta["name"],
            "type": cuenta["type"],
            "balance": _importe(cuenta["balance"]),
            "reserved": _importe(cuenta["reserved"]),
            "available": _importe(cuenta["balance"] - cuenta["reserved"]),
        }
        for cuenta in resumen["cuentas"]
        if cuenta["status"] == "ACTIVE" and cuenta["currency_code"] == "PYG"
    ]
    return jsonify({
        "currency": "PYG",
        "first_use": not bool(registro["n"]),
        "summary": {nombre: _importe(resumen[origen]) for nombre, origen in montos.items()},
        "monthly_chart": [
            {
                "month": punto["month"],
                "income": _importe(punto["income"]),
                "expenses": _importe(punto["expense"]),
            }
            for punto in resumen["series"][-int(meses):]
        ],
        "expense_categories": [
            {"name": nombre, "amount": _importe(importe)}
            for nombre, importe in resumen["por_categoria"]
        ],
        "accounts": cuentas if incluir == "true" else [],
    })
