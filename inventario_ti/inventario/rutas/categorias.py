# CRUD de categorias (todo en una sola pagina)
import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import db
from ..auth import login_requerido
from ..validaciones import validar_categoria

bp = Blueprint("categorias", __name__, url_prefix="/categorias")

SQL_LISTA = """
    SELECT c.id_categoria, c.nombre, c.prefijo, c.descripcion,
           COUNT(p.id_producto) AS productos
      FROM categorias c
      LEFT JOIN productos p ON p.id_categoria = c.id_categoria
     GROUP BY c.id_categoria, c.nombre, c.prefijo, c.descripcion
     ORDER BY c.nombre
"""


@bp.route("/", methods=["GET", "POST"])
@login_requerido
def lista():
    errores = []
    categoria = {}

    # ?editar=3 carga la categoria en el formulario
    id_editar = request.args.get("editar", "")
    if id_editar.isdigit():
        categoria = db.consultar(
            "SELECT * FROM categorias WHERE id_categoria = %s", (int(id_editar),), uno=True
        ) or {}

    if request.method == "POST":
        id_categoria = request.form.get("id_categoria", "")
        editando = id_categoria.isdigit()
        categoria, errores = validar_categoria(request.form, con_prefijo=not editando)
        if not errores:
            try:
                if editando:
                    db.ejecutar(
                        "UPDATE categorias SET nombre = %s, descripcion = %s WHERE id_categoria = %s",
                        (categoria["nombre"], categoria["descripcion"] or None, int(id_categoria)),
                    )
                    flash("Categoría actualizada.", "ok")
                else:
                    db.ejecutar(
                        "INSERT INTO categorias (nombre, prefijo, descripcion) VALUES (%s, %s, %s)",
                        (categoria["nombre"], categoria["prefijo"], categoria["descripcion"] or None),
                    )
                    flash("Categoría registrada.", "ok")
                return redirect(url_for(".lista"))
            except mysql.connector.Error as err:
                errores.append(db.mensaje_error(err))
        if editando:
            categoria["id_categoria"] = int(id_categoria)
            categoria["prefijo"] = request.form.get("prefijo_actual", "")

    return render_template(
        "categorias/lista.html",
        categorias=db.consultar(SQL_LISTA),
        categoria=categoria,
        errores=errores,
    )


@bp.route("/<int:id_categoria>/eliminar", methods=["POST"])
@login_requerido
def eliminar(id_categoria):
    try:
        filas = db.ejecutar("DELETE FROM categorias WHERE id_categoria = %s", (id_categoria,))
        if filas:
            flash("Categoría eliminada.", "ok")
        else:
            flash("La categoría ya no existe.", "error")
    except mysql.connector.Error as err:
        if err.errno == 1451:
            flash("No se puede eliminar: la categoría tiene productos. (error 1451)", "error")
        else:
            flash(db.mensaje_error(err), "error")
    return redirect(url_for(".lista"))
