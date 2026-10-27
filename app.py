"""Punto de entrada de Balance: `python app.py` en la raíz del proyecto."""
from balance.application import app


if __name__ == '__main__':
    from balance.domain.automation import iniciar_automatizacion

    iniciar_automatizacion()
    app.run(host='127.0.0.1', port=5000, debug=False)
