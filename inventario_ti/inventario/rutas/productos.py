# CRUD de productos
import mysql.connector
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from .. import db
from ..auth import login_requerido
from ..validaciones import validar_producto

bp = Blueprint("productos", __name__, url_prefix="/productos")

SQL_LISTA = """
    SELECT p.id_producto, p.codigo, p.nombre, p.precio, p.stock,
           p.stock_minimo, c.nombre AS categoria
      FROM productos p
      JOIN categorias c ON c.id_categoria = p.id_categoria
"""


def listar_categorias():
    return db.consultar("SELECT id_categoria, nombre, prefijo FROM categorias ORDER BY nombre")


def existe_categoria(id_categoria):
    return db.consultar(
        "SELECT id_categoria FROM categorias WHERE id_categoria = %s",
        (id_categoria,), uno=True,
    ) is not None


@bp.route("/")
@login_requerido
def lista():
    q = request.args.get("q", "").strip()[:100]
    categoria = request.args.get("categoria", "").strip()

    # el SQL es fijo, lo que escribe el usuario va como parametro
    filtros, params = [], []
    if q:
        filtros.append("(p.nombre LIKE %s OR p.codigo LIKE %s)")
        params += [f"%{q}%", f"%{q}%"]
    if categoria.isdigit():
        filtros.append("p.id_categoria = %s")
        params.append(int(categoria))

    sql = SQL_LISTA
    if filtros:
        sql += " WHERE " + " AND ".join(filtros)
    sql += " ORDER BY p.nombre"

    productos = db.consultar(sql, params)
    stock_bajo = [p for p in productos if p["stock"] <= p["stock_minimo"]]

    return render_template(
        "productos/lista.html",
        productos=productos,
        categorias=listar_categorias(),
        stock_bajo=stock_bajo,
        q=q,
        categoria=categoria,
    )


@bp.route("/nuevo", methods=["GET", "POST"])
@login_requerido
def nuevo():
    datos, errores = {}, []

    if request.method == "POST":
        datos, errores = validar_producto(request.form)
        if not errores and not existe_categoria(datos["id_categoria"]):
            errores.append("La categoría elegida no existe.")
        if not errores:
            try:
                # sin codigo: el trigger de la BD lo genera (RED-004, CAB-005...)
                nuevo_id = db.ejecutar(
                    """INSERT INTO productos
                       (nombre, precio, stock, stock_minimo, id_categoria)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (datos["nombre"], datos["precio"], datos["stock"],
                     datos["stock_minimo"], datos["id_categoria"]),
                    devolver_id=True,
                )
                codigo = db.consultar(
                    "SELECT codigo FROM productos WHERE id_producto = %s", (nuevo_id,), uno=True
                )["codigo"]
                flash(f"Producto {codigo} registrado.", "ok")
                return redirect(url_for(".lista"))
            except mysql.connector.Error as err:
                errores.append(db.mensaje_error(err))

    return render_template(
        "productos/form.html",
        titulo="Nuevo producto",
        producto=datos,
        categorias=listar_categorias(),
        errores=errores,
        editando=False,
    )


@bp.route("/<int:id_producto>/editar", methods=["GET", "POST"])
@login_requerido
def editar(id_producto):
    producto = db.consultar(
        "SELECT * FROM productos WHERE id_producto = %s", (id_producto,), uno=True
    )
    if producto is None:
        abort(404)
    errores = []

    if request.method == "POST":
        # el stock no se edita aqui, se mueve con entradas y salidas
        datos, errores = validar_producto(request.form, con_stock=False)
        if not errores and not existe_categoria(datos["id_categoria"]):
            errores.append("La categoría elegida no existe.")
        if not errores:
            try:
                # el codigo no se cambia aunque cambie la categoria
                db.ejecutar(
                    """UPDATE productos
                          SET nombre = %s, precio = %s,
                              stock_minimo = %s, id_categoria = %s
                        WHERE id_producto = %s""",
                    (datos["nombre"], datos["precio"],
                     datos["stock_minimo"], datos["id_categoria"], id_producto),
                )
                flash(f"Producto {producto['codigo']} actualizado.", "ok")
                return redirect(url_for(".lista"))
            except mysql.connector.Error as err:
                errores.append(db.mensaje_error(err))
        datos["stock"] = producto["stock"]
        datos["codigo"] = producto["codigo"]
        producto = datos

    return render_template(
        "productos/form.html",
        titulo="Editar producto",
        producto=producto,
        categorias=listar_categorias(),
        errores=errores,
        editando=True,
        id_producto=id_producto,
    )


@bp.route("/<int:id_producto>/eliminar", methods=["POST"])
@login_requerido
def eliminar(id_producto):
    try:
        filas = db.ejecutar("DELETE FROM productos WHERE id_producto = %s", (id_producto,))
        if filas:
            flash("Producto eliminado.", "ok")
        else:
            flash("El producto ya no existe.", "error")
    except mysql.connector.Error as err:
        if err.errno == 1451:
            flash("No se puede eliminar: el producto tiene movimientos registrados. (error 1451)", "error")
        else:
            flash(db.mensaje_error(err), "error")
    return redirect(url_for(".lista"))
