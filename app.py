"""Inicio de Balance desde PyCharm o desde la terminal."""
from balance.application import app


if __name__ == "__main__":
    from balance.domain.automation import iniciar_automatizacion

    iniciar_automatizacion()
    app.run(host="127.0.0.1", port=5000, debug=False)
