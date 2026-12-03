# Validacion de formularios (del lado del servidor)
import re
from decimal import Decimal

RE_PREFIJO = re.compile(r"[A-Z]{3}")
RE_ENTERO = re.compile(r"\d{1,6}")
RE_PRECIO = re.compile(r"\d{1,7}(\.\d{1,2})?")


def texto(valor, campo, minimo, maximo, errores, obligatorio=True):
    valor = (valor or "").strip()
    if not valor:
        if obligatorio:
            errores.append(f"{campo} es obligatorio.")
        return valor
    if not minimo <= len(valor) <= maximo:
        errores.append(f"{campo} debe tener entre {minimo} y {maximo} caracteres.")
    return valor


def entero(valor, campo, minimo, maximo, errores):
    valor = (valor or "").strip()
    if not RE_ENTERO.fullmatch(valor):
        errores.append(f"{campo} debe ser un número entero.")
        return None
    numero = int(valor)
    if not minimo <= numero <= maximo:
        errores.append(f"{campo} debe estar entre {minimo} y {maximo}.")
    return numero


def precio(valor, errores):
    valor = (valor or "").strip().replace(",", ".")
    if not RE_PRECIO.fullmatch(valor):
        errores.append("Precio debe ser un número con máximo 2 decimales (ej. 12.50).")
        return None
    numero = Decimal(valor)
    if numero <= 0:
        errores.append("Precio debe ser mayor que 0.")
    return numero


def validar_producto(form, con_stock=True):
    # el codigo no se valida: lo genera la base de datos
    errores = []
    datos = {
        "nombre": texto(form.get("nombre"), "Nombre", 2, 100, errores),
        "precio": precio(form.get("precio"), errores),
        "stock_minimo": entero(form.get("stock_minimo"), "Stock mínimo", 0, 100000, errores),
        "id_categoria": entero(form.get("id_categoria"), "Categoría", 1, 999999, errores),
    }
    if con_stock:
        datos["stock"] = entero(form.get("stock"), "Stock inicial", 0, 100000, errores)
    return datos, errores


def validar_categoria(form, con_prefijo=True):
    errores = []
    datos = {
        "nombre": texto(form.get("nombre"), "Nombre", 2, 50, errores),
        "descripcion": texto(form.get("descripcion"), "Descripción", 0, 150, errores, obligatorio=False),
    }
    # el prefijo solo se pide al crear, despues no se cambia
    if con_prefijo:
        prefijo = form.get("prefijo", "").strip().upper()
        if not RE_PREFIJO.fullmatch(prefijo):
            errores.append("Prefijo debe ser de 3 letras sin tildes (ej. RED).")
        datos["prefijo"] = prefijo
    return datos, errores


def validar_movimiento(form):
    errores = []
    tipo = form.get("tipo", "")
    if tipo not in ("ENTRADA", "SALIDA"):
        errores.append("Tipo de movimiento no válido.")
    datos = {
        "id_producto": entero(form.get("id_producto"), "Producto", 1, 999999, errores),
        "tipo": tipo,
        "cantidad": entero(form.get("cantidad"), "Cantidad", 1, 100000, errores),
        "nota": texto(form.get("nota"), "Nota", 0, 150, errores, obligatorio=False),
    }
    return datos, errores
