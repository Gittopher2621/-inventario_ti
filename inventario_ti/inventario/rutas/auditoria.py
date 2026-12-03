# Consulta del registro de auditoria (solo lectura)
from flask import Blueprint, render_template, request

from .. import db
from ..auth import login_requerido

bp = Blueprint("auditoria", __name__, url_prefix="/auditoria")


@bp.route("/")
@login_requerido
def lista():
    usuario = request.args.get("usuario", "")
    if usuario in ("admin_app", "viewer_app"):
        registros = db.consultar(
            "SELECT * FROM auditoria WHERE usuario = %s ORDER BY id_auditoria DESC LIMIT 200",
            (usuario,),
        )
    else:
        usuario = ""
        registros = db.consultar("SELECT * FROM auditoria ORDER BY id_auditoria DESC LIMIT 200")
    return render_template("auditoria/lista.html", registros=registros, usuario=usuario)
