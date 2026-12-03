# Entradas y salidas de stock
import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import db
from ..auth import login_requerido
from ..validaciones import validar_movimiento

bp = Blueprint("movimientos", __name__, url_prefix="/movimientos")

SQL_HISTORIAL = """
    SELECT m.id_movimiento, m.tipo, m.cantidad, m.fecha, m.nota,
           p.codigo, p.nombre
      FROM movimientos m
      JOIN productos p ON p.id_producto = m.id_producto
     ORDER BY m.fecha DESC, m.id_movimiento DESC
     LIMIT 100
"""


@bp.route("/", methods=["GET", "POST"])
@login_requerido
def lista():
    errores = []
    movimiento = {}

    if request.method == "POST":
        movimiento, errores = validar_movimiento(request.form)

        if not errores:
            producto = db.consultar(
                "SELECT nombre, stock FROM productos WHERE id_producto = %s",
                (movimiento["id_producto"],), uno=True,
            )
            if producto is None:
                errores.append("El producto elegido no existe.")
            elif movimiento["tipo"] == "SALIDA" and movimiento["cantidad"] > producto["stock"]:
                errores.append(f"Stock insuficiente: solo hay {producto['stock']} unidad(es).")

        if not errores:
            try:
                # el trigger de la BD actualiza el stock solo
                db.ejecutar(
                    "INSERT INTO movimientos (id_producto, tipo, cantidad, nota) VALUES (%s, %s, %s, %s)",
                    (movimiento["id_producto"], movimiento["tipo"],
                     movimiento["cantidad"], movimiento["nota"] or None),
                )
                flash(f"{movimiento['tipo'].capitalize()} registrada.", "ok")
                return redirect(url_for(".lista"))
            except mysql.connector.Error as err:
                if err.errno == 4025:
                    errores.append("Stock insuficiente para esa salida. (error 4025)")
                else:
                    errores.append(db.mensaje_error(err))

    productos = db.consultar(
        "SELECT id_producto, codigo, nombre, stock FROM productos ORDER BY nombre"
    )
    return render_template(
        "movimientos/lista.html",
        movimientos=db.consultar(SQL_HISTORIAL),
        productos=productos,
        movimiento=movimiento,
        errores=errores,
    )
