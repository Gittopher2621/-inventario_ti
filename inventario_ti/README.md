# Inventario TI

Mini inventario de equipos e insumos de TI. Proyecto semestral de Base de Datos.

- **Base de datos:** MariaDB (4 tablas, triggers de auditoría, roles y usuarios)
- **App:** Python + Flask
- **Seguridad:** usuarios con roles, consultas preparadas, validación de formularios, auditoría

## Estructura

```
inventario_ti/
├── app.py                 # arranca la app
├── config.py              # host, puerto y nombre de la BD
├── requirements.txt
├── database/
│   └── database.sql       # crea la BD, tablas, datos, triggers, roles y usuarios
├── respaldos/             # aquí se guardan los respaldos .sql
└── inventario/
    ├── __init__.py        # crea la app y registra las rutas
    ├── db.py              # conexión y consultas preparadas
    ├── auth.py            # login y logout
    ├── validaciones.py    # validación de formularios
    ├── rutas/             # productos, categorías, movimientos, auditoría
    ├── templates/         # páginas HTML
    └── static/css/        # estilos
```

## Cómo correrlo

1. Instalar **MariaDB** (con HeidiSQL) y **Python 3.10 o superior** (marcar "Add Python to PATH").
2. En HeidiSQL, conectado como root: **Archivo → Cargar archivo SQL** → `database/database.sql` (codificación UTF-8) → **F9**.
3. En una terminal dentro de la carpeta del proyecto:

   ```
   pip install -r requirements.txt
   python app.py
   ```

4. Abrir **http://127.0.0.1:5000**

## Usuarios

| Usuario | Rol | Permisos |
|---|---|---|
| `admin_app` | `rol_administrador` | SELECT, INSERT, UPDATE, DELETE |
| `viewer_app` | `rol_lector` | solo SELECT |

Las contraseñas están en `database/database.sql`. La app no permite entrar con root.

## Respaldo manual

```
"C:\Program Files\MariaDB 11.8\bin\mysqldump.exe" -u root -p --triggers inventario_ti > respaldos\respaldo_inventario_ti.sql
```
