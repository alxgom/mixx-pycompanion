import sys
import threading
import time
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

# Importar las funciones de inicio de los otros módulos
from server import start_server
from poller import poll_mixxx_db  # <-- CORREGIDO: 'start_polling' ahora es 'poll_mixxx_db'
import runtime

# Variable global para la ventana (para poder cerrarla desde el servidor)
main_window = None

def main():
    """
    Función principal de la aplicación.
    """
    global main_window

    # --- PASO 1: Encontrar la BD de Mixxx ---
    # El poller se encargará de encontrarla, aquí solo pasamos 'None'
    # para que la función start_polling lo gestione.
    # (Edit: 'poll_mixxx_db' ahora la busca él mismo)
    db_path = None 

    # --- PASO 2: Iniciar Hilos de Fondo ---
    
    # Hilo para el servidor web Flask
    # 'daemon=True' asegura que el hilo se cierre cuando cerremos la app
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Hilo para el sondeo de la BD
    poller_thread = threading.Thread(target=poll_mixxx_db, args=(db_path,), daemon=True) # <-- CORREGIDO
    poller_thread.start()

    # --- PASO 3: Crear la Aplicación PyQt ---
    app = QApplication(sys.argv)
    
    main_window = QMainWindow()
    main_window.setWindowTitle("Analizador Mixxx en Vivo")
    main_window.setGeometry(100, 100, 1000, 700) # (x, y, ancho, alto)

    browser = QWebEngineView()
    
    # Dar tiempo al servidor Flask para que se inicie antes de conectar
    time.sleep(1) 
    
    browser.setUrl(QUrl("http://127.0.0.1:5000/"))
    
    main_window.setCentralWidget(browser)
    main_window.show()
    
    # --- PASO 4: Ejecutar el bucle de la aplicación ---
    # sys.exit() asegura una salida limpia
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

