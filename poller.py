import logging
import sqlite3 as sql
import os
import sys
import time
import runtime  # type: ignore
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - (Poller) %(message)s')

# --- Estado Global ---
app_state = runtime.app_state

# --- Lógica de la Base de Datos ---

def get_mixxx_db_path():
    """Intenta encontrar el archivo mixxxdb.sqlite en las rutas comunes."""
    home_dir = Path.home() # Usa pathlib para la ruta de inicio

    if sys.platform == "win32":
        # C:\Users\<usuario>\AppData\Local\Mixxx\mixxxdb.sqlite
        db_path = home_dir / "AppData" / "Local" / "Mixxx" / "mixxxdb.sqlite"
    elif sys.platform == "darwin": # macOS
        db_path = home_dir / "Library" / "Application Support" / "Mixxx" / "mixxxdb.sqlite"
    else: # Linux
        db_path = home_dir / ".mixxx" / "mixxxdb.sqlite"

    if db_path.exists():
        logging.info(f"Base de datos de Mixxx encontrada en: {db_path}")
        return str(db_path)
    else:
        logging.error(f"No se pudo encontrar la base de datos de Mixxx en la ruta: {db_path}")
        return None

def poll_mixxx_db(db_path):
    """
    Se ejecuta en un bucle, consultando la BD de Mixxx cada 5 segundos.
    """
    logging.info("Iniciando el hilo de sondeo de la base de datos...")
    
    if db_path is None:
        db_path = get_mixxx_db_path()

    if db_path is None:
        logging.error("No se pudo iniciar el poller: Ruta de base de datos no encontrada.")
        return # Detiene el hilo

    # Preparamos la conexión Read-Only
    try:
        db_path_obj = Path(db_path)
        if not db_path_obj.exists():
            logging.error(f"La ruta de la base de datos no existe: {db_path}")
            return
            
        # Crea el URI: file:C:/path/to/db?mode=ro
        db_uri = db_path_obj.as_uri() + "?mode=ro"
        logging.info(f"Conectando a la base de datos en modo Read-Only: {db_uri}")
    
    except Exception as e:
        logging.error(f"Error al crear el URI de la base de datos: {e}")
        return
    # --- Fin de la preparación ---

    while True:
        playlist_id = None
        playlist_name = None
        # ¡CAMBIO! De current_bpms a current_track_data
        current_track_data = []
        conn = None # Asegurarse de que conn esté definido

        try:
            # Conectar usando el URI de solo lectura
            conn = sql.connect(db_uri, uri=True)
            cursor = conn.cursor()

            # 1. Encontrar la playlist más reciente por fecha
            query_playlist = """
                SELECT id, name
                FROM Playlists
                WHERE (
                    name LIKE '____-__-__' OR 
                    name LIKE '____-__-__ (%)' OR 
                    name LIKE '____-__-__ #%'
                )
                ORDER BY date_created DESC
                LIMIT 1
            """
            cursor.execute(query_playlist)
            result = cursor.fetchone()

            if result:
                playlist_id, playlist_name = result
                #logging.info(f"Usando playlist: {playlist_name}") 
            else:
                logging.info("Esperando datos de historial (no se encontraron playlists con formato de fecha)...")
                # ¡CAMBIO! Usar la nueva función set_data
                app_state.set_data([]) 

            # 2. Si encontramos una playlist, buscar sus tracks
            if playlist_id:
                # ¡CAMBIO! Seleccionar bpm, artist, y title
                query_tracks = """
                    SELECT T.bpm, T.artist, T.title
                    FROM library T
                    JOIN PlaylistTracks PT ON T.id = PT.track_id
                    WHERE PT.playlist_id = ?
                    ORDER BY PT."position" ASC;
                """
                cursor.execute(query_tracks, (playlist_id,))
                
                rows = cursor.fetchall()
                if rows:
                    for row in rows:
                        bpm = row[0]
                        artist = row[1] or "Artista Desconocido" # Fallback
                        title = row[2] or "Título Desconocido"  # Fallback
                        
                        if bpm > 0:
                            # ¡CAMBIO! Añadir un diccionario (objeto)
                            current_track_data.append({
                                "bpm": bpm,
                                "artist": artist,
                                "title": title
                            })
                    
                   # logging.info(f"Encontrados {len(current_track_data)} tracks con BPM > 0.")
                
                # ¡CAMBIO! Actualizar el estado global con la lista de objetos
                app_state.set_data(current_track_data)

        except sql.Error as e:
            logging.error(f"Error de SQLite en el bucle principal: {e}")
        
        finally:
            if conn:
                conn.close()

        # Esperar 5 segundos antes de la siguiente consulta
        time.sleep(5)

