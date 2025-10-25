import threading

class AppState:
    def __init__(self):
        self.lock = threading.Lock()
        # ¡CAMBIO! Ya no es 'bpms', ahora es 'track_data' para guardar objetos
        self.track_data = [] 

    def get_data(self):
        with self.lock:
            # Devuelve una copia para seguridad entre hilos
            return list(self.track_data)

    def set_data(self, data):
        with self.lock:
            self.track_data = data

# Instancia global única
app_state = AppState()
