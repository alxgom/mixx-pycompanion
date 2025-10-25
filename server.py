import logging
from flask import Flask, jsonify, render_template, request
from threading import Thread
import runtime # type: ignore

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - (Server) %(message)s')

# --- Estado Global ---
app_state = runtime.app_state

# --- Configuración de Flask ---
app = Flask(__name__, template_folder='templates') # Asegúrate de que Flask busque en 'templates'

# Deshabilitar el logging de Flask para evitar duplicados con nuestro logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

@app.route('/')
def index():
    """Sirve el archivo index.html."""
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    """Endpoint de la API que devuelve los datos actuales."""
    
    # ¡CORREGIDO! Usar el método get_data() de AppState
    current_data = app_state.get_data() 
    
    response = jsonify(current_data)
    
    # Añadir cabeceras anti-caché
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

def start_server():
    """Inicia el servidor Flask en un hilo separado."""
    logging.info("Iniciando el servidor web Flask en http://127.0.0.1:5000...")
    # Usamos 127.0.0.1 para asegurarnos de que solo sea accesible localmente
    # debug=False es importante para producción/uso normal
    # use_reloader=False es crucial cuando se ejecuta en un hilo
    thread = Thread(target=lambda: app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False), daemon=True)
    thread.start()

