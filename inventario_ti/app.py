# Punto de entrada: python app.py
import threading
import webbrowser

from inventario import create_app

URL = "http://127.0.0.1:5000"

app = create_app()

if __name__ == "__main__":
    print(f"App corriendo en {URL}  (Ctrl+C para apagarla)")
    # abre el navegador un segundo despues de arrancar
    threading.Timer(1, lambda: webbrowser.open(URL)).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
