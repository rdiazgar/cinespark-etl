import requests
import json
import os
import time
from datetime import datetime

# --- CONFIGURACIÓN GENERAL ---
BASE_URL = 'https://api.themoviedb.org/3'
BRONZE_PATH = 'data/bronze' # Ruta de almacenamiento para la Capa Bronze

# --- FUNCIONES DE EXTRACCIÓN (Tu código, ligeramente ajustado para ser más limpio) ---

def get_genres_list(api_key):
    """Obtiene la lista de géneros de películas."""
    endpoint = f"{BASE_URL}/genre/movie/list"
    params = {
        "api_key": api_key,
        "language": "es-ES"
    }
    response = requests.get(endpoint, params=params)
    response.raise_for_status()
    return response.json()

def get_popular_movies_pages(api_key, num_pages=5):
    """Descarga las primeras `num_pages` de películas populares, devolviendo las respuestas de la API."""
    pages_data = [] 
    
    for page in range(1, num_pages + 1):
        endpoint = f"{BASE_URL}/movie/popular"
        params = {
            "api_key": api_key,
            "language": "es-ES",
            "page": page
        }
        print(f"Descargando página {page} de películas populares...")
        response = requests.get(endpoint, params=params)
        response.raise_for_status()
        
        # Guarda la respuesta JSON completa de la página
        pages_data.append(response.json())
        time.sleep(0.5)
        
    return pages_data

# --- LÓGICA DE EJECUCIÓN Y ALMACENAMIENTO BRONZE (La parte que faltaba) ---

if __name__ == "__main__":
    # --------------------------------------------------------------------------------
    # *** IMPORTANTE PARA EL COMMIT: NO DEFINIR API_KEY AQUÍ ***
    # La variable 'API_KEY' debe ser cargada desde un archivo de entorno (.env) o
    # una variable de entorno del sistema (os.environ.get("TMDB_API_KEY")) para poder
    # ejecutar este script localmente. NUNCA la pegues directamente en este archivo.
    # --------------------------------------------------------------------------------
    
    # Supongamos que la API_KEY ya fue cargada de forma segura para la ejecución
    # Si vas a subir este archivo a GitHub, asegúrate de que no tenga ninguna línea
    # que defina la API_KEY directamente.

    # --- INICIO DEL PROCESO ETL (E de Extracción) ---
    
    try:
        # Aquí DEBE estar definida la variable API_KEY. Si no lo está, fallará en la ejecución.
        # Para el propósito de subir el código, asumiremos que se define externamente.
        
        INGESTION_DATE = datetime.now().strftime("%Y-%m-%d")

        # 1. Crear carpetas
        os.makedirs(BRONZE_PATH, exist_ok=True)
        print(f"Estructura de carpetas de Bronze creada en: {BRONZE_PATH}")

        # 2. Extracción y Almacenamiento de Géneros
        genres_data = get_genres_list(API_KEY)
        
        # Añadir metadato de ingesta (REQUISITO DEL PROYECTO)
        genres_data['fecha_de_ingesta'] = INGESTION_DATE
        
        file_name_genres = f"tmdb_genres_{INGESTION_DATE}.json"
        file_path_genres = os.path.join(BRONZE_PATH, file_name_genres)
        
        with open(file_path_genres, 'w', encoding='utf-8') as f:
            json.dump(genres_data, f, ensure_ascii=False, indent=4)
            
        print(f"✅ Géneros guardados en: {file_path_genres}")

        # 3. Extracción y Almacenamiento de Películas Populares
        popular_movies_responses = get_popular_movies_pages(API_KEY, num_pages=5)
        
        for page_num, response in enumerate(popular_movies_responses, 1):
            
            # Añadir metadato de ingesta a CADA PELÍCULA (REQUISITO DEL PROYECTO)
            for movie in response.get('results', []):
                movie['fecha_de_ingesta'] = INGESTION_DATE
            
            file_name_movies = f"tmdb_movies_page_{page_num}_{INGESTION_DATE}.json"
            file_path_movies = os.path.join(BRONZE_PATH, file_name_movies)
            
            with open(file_path_movies, 'w', encoding='utf-8') as f:
                json.dump(response, f, ensure_ascii=False, indent=4)
                
            print(f"✅ Página {page_num} de películas guardada en: {file_path_movies}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error durante la extracción de la API: {e}")
    except NameError:
        print("❌ ERROR: API_KEY no está definida. Asegúrate de cargarla de forma segura antes de la ejecución.")
    except Exception as e:
        print(f"❌ Ocurrió un error inesperado: {e}")