"""Schemathesis sobre el API del dashboard con sesión Flask auténtica.

Se ejecuta en proceso (WSGI): no necesita iniciar `python app.py` aparte.
Requiere DB_* apuntando a una base local de pruebas o exposición.
"""
import os
from contextlib import contextmanager
from decimal import Decimal
from uuid import uuid4

import schemathesis
from hypothesis import settings

from balance.application import app


schema = schemathesis.openapi.from_wsgi("/api/openapi.json", app)


@contextmanager
def authenticated_client():
    """Usa el login normal y conserva la cookie de sesión para Schemathesis."""
    correo = os.getenv("BALANCE_TEST_EMAIL", "demo@app-finanzas.local")
    clave = os.getenv("BALANCE_TEST_PASSWORD", "demo1234")
    with app.test_client() as navegador:
        assert navegador.get("/login").status_code == 200
        with navegador.session_transaction() as sesion:
            csrf = sesion["_csrf"]
        respuesta = navegador.post(
            "/login",
            data={
                "email": correo,
                "password": clave,
                "_csrf": csrf,
                "_request_id": str(uuid4()),
            },
            follow_redirects=False,
        )
        with navegador.session_transaction() as sesion:
            assert sesion.get("user_id"), (
                f"No se inició sesión para {correo}; revise "
                "BALANCE_TEST_EMAIL y BALANCE_TEST_PASSWORD. "
                f"HTTP {respuesta.status_code}"
            )
        yield navegador


@schema.auth()
class AutenticacionFlask:
    """Entrega la cookie al caso, sin un cliente con cookies persistentes."""

    def get(self, case, ctx):
        with authenticated_client() as client:
            cookie = client.get_cookie("session")
            assert cookie is not None, "El login no generó la cookie session"
            return cookie.value

    def set(self, case, data, ctx):
        case.cookies = case.cookies or {}
        case.cookies["session"] = data


@schema.parametrize()
@settings(max_examples=20, deadline=None)
def test_contrato_schemathesis(case):
    """Genera casos y verifica códigos, tipos y estructuras OpenAPI."""
    case.call_and_validate()


def test_seguridad_sin_sesion():
    """No debe publicarse información financiera de un visitante anónimo."""
    with app.test_client() as invitado:
        respuesta = invitado.get("/api/dashboard")
        assert respuesta.status_code == 401
        assert respuesta.is_json
        assert "error" in respuesta.get_json()


def test_parametros_invalidos():
    with authenticated_client() as client:
        for parametro in ("months=0", "months=7", "months=abc", "include_accounts=quizas"):
            respuesta = client.get("/api/dashboard?" + parametro)
            assert respuesta.status_code == 400, parametro
            assert respuesta.is_json


def test_consistencia_del_resumen():
    """Compara cantidades y saldos con el significado del dashboard."""
    with authenticated_client() as client:
        respuesta = client.get("/api/dashboard?months=3&include_accounts=false")
    assert respuesta.status_code == 200
    data = respuesta.get_json()
    assert data["currency"] == "PYG"
    assert len(data["monthly_chart"]) == 3
    assert data["accounts"] == []
    cifras = data["summary"]
    assert Decimal(cifras["available"]) == Decimal(cifras["balance"]) - Decimal(cifras["reserved"])
    for punto in data["monthly_chart"]:
        assert "/" in punto["month"]
        Decimal(punto["income"])
        Decimal(punto["expenses"])
