import secrets

from flask import Flask, redirect, url_for

from . import auth, db
from .rutas import auditoria, categorias, movimientos, productos


def create_app():
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)

    # cookie de sesion mas segura
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    db.init_app(app)

    app.register_blueprint(auth.bp)
    app.register_blueprint(productos.bp)
    app.register_blueprint(categorias.bp)
    app.register_blueprint(movimientos.bp)
    app.register_blueprint(auditoria.bp)

    @app.route("/")
    def inicio():
        return redirect(url_for("productos.lista"))

    return app
