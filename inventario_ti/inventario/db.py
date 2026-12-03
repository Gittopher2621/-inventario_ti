# Conexion a MariaDB y helpers para consultas preparadas
import secrets

import mysql.connector
from flask import g, session

import config

# las credenciales quedan en memoria del servidor,
# la cookie del navegador solo lleva un token aleatorio
_sesiones = {}


def conectar(usuario, clave):
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=usuario,
        password=clave,
        charset="utf8mb4",
        collation="utf8mb4_unicode_ci",
        use_pure=True,
    )


def guardar_sesion(usuario, clave):
    token = secrets.token_urlsafe(32)
    _sesiones[token] = (usuario, clave)
    return token


def borrar_sesion(token):
    _sesiones.pop(token, None)


def sesion_activa():
    return session.get("token") in _sesiones


def get_db():
    # una conexion por peticion, con el usuario que inicio sesion
    if "db" not in g:
        usuario, clave = _sesiones[session["token"]]
        g.db = conectar(usuario, clave)
    return g.db


def cerrar_db(e=None):
    con = g.pop("db", None)
    if con is not None:
        con.close()


def init_app(app):
    app.teardown_appcontext(cerrar_db)


def consultar(sql, params=(), uno=False):
    # SELECT con sentencia preparada, devuelve diccionarios
    cur = get_db().cursor(prepared=True, dictionary=True)
    try:
        cur.execute(sql, tuple(params))
        filas = cur.fetchall()
    finally:
        cur.close()
    if uno:
        return filas[0] if filas else None
    return filas


def ejecutar(sql, params=(), devolver_id=False):
    # INSERT / UPDATE / DELETE con sentencia preparada
    con = get_db()
    cur = con.cursor(prepared=True)
    try:
        cur.execute(sql, tuple(params))
        con.commit()
        return cur.lastrowid if devolver_id else cur.rowcount
    except mysql.connector.Error:
        con.rollback()
        raise
    finally:
        cur.close()


# mensajes entendibles para los errores mas comunes
MENSAJES_ERROR = {
    1142: "Permiso denegado por la base de datos: tu usuario no puede hacer esta acción.",
    1451: "No se puede eliminar porque tiene registros relacionados.",
    1452: "La categoría o el producto indicado no existe.",
    1062: "Ya existe un registro con ese nombre o prefijo.",
    1048: "Falta un dato obligatorio.",
    4025: "La base de datos rechazó el dato porque no cumple sus reglas.",
}


def mensaje_error(err):
    texto = MENSAJES_ERROR.get(err.errno, "Ocurrió un error en la base de datos.")
    return f"{texto} (error {err.errno})"
