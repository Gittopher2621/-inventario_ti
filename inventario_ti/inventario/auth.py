# Login con los usuarios de MariaDB (admin_app / viewer_app)
from functools import wraps

import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, session, url_for

import config
from . import db

bp = Blueprint("auth", __name__)


def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not db.sesion_activa():
            session.clear()
            return redirect(url_for("auth.login"))
        return vista(*args, **kwargs)
    return envoltura


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")

        if not usuario or not clave:
            flash("Usuario y contraseña son obligatorios.", "error")
        elif usuario not in config.USUARIOS_PERMITIDOS:
            flash("Usuario no permitido en la aplicación.", "error")
        elif len(clave) > 64:
            flash("Contraseña demasiado larga.", "error")
        else:
            try:
                # si la clave esta mal, MariaDB rechaza la conexion
                con = db.conectar(usuario, clave)
                cur = con.cursor(prepared=True)
                cur.execute("SELECT CURRENT_ROLE()")
                rol = cur.fetchone()[0]
                cur.close()
                con.close()
            except mysql.connector.Error:
                flash("Usuario o contraseña incorrectos.", "error")
            else:
                session.clear()
                session["token"] = db.guardar_sesion(usuario, clave)
                session["usuario"] = usuario
                session["rol"] = rol or "sin rol"
                return redirect(url_for("productos.lista"))

    return render_template("login.html")


@bp.route("/logout")
def logout():
    db.borrar_sesion(session.get("token"))
    session.clear()
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("auth.login"))
