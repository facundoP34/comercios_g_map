import requests
import pandas as pd
import time
import os
from dotenv import load_dotenv ## configuracion de la api de forma segura

load_dotenv()
exito_carga = load_dotenv()
print(f"¿Se encontró y cargó el archivo .env?: {exito_carga}")
API_KEY = os.getenv("GCP_API_KEY")
QUERY = "supermercados -Carrefour -Vea -Cencosud -Disco -Libertad -Maxi -Hipermercado in Córdoba, Argentina"
url_search = "https://maps.googleapis.com/maps/api/place/textsearch/json"

lista_negra = ['carrefour', 'vea', 'cencosud', 'disco', 'libertad', 'jumbo', 'chango mas', 'makro']

lista_comercios = []
#  Primera extracción (Primeros 20 casos)
params = {
    'query': QUERY,
    'key': API_KEY
}

response = requests.get(url_search, params=params)
data = response.json()

if data.get('status') == 'OK':
    resultados = data.get('results', []) 


    # Extracción de datos relevantes (desechando los que no cumplen con el criterio de PyMEs)
    
    
    for place in resultados:
        nombre_local = place.get('name', '').lower()
        # CHEQUEO DE SEGURIDAD: evito que me traiga atributos de cadenas multi
        if any(palabra in nombre_local for palabra in lista_negra):
            continue
        geometria = place.get('geometry', {})
        locacion = geometria.get('location', {})
        lista_comercios.append({
            'nombre': place.get('name'),
            'direccion': place.get('formatted_address'),
            'place_id': place.get('place_id'),
            'latitud': locacion.get('lat'),
            'longitud': locacion.get('lng')
            
        })

print(f" AHORRO REALIZADO: De {len(data.get('results', []))} resultados, solo {len(lista_comercios)} son PyMEs.")

    
    

## Paginación para obtener más resultados por consulta

url_details = "https://maps.googleapis.com/maps/api/place/details/json"

for comercio in lista_comercios:
    params_details = {
        'place_id': comercio['place_id'],
        'fields': 'formatted_phone_number',
        'key': API_KEY

    }

    res_details = requests.get(url_details, params=params_details)
    detalles = res_details.json()

    if detalles.get('status') == 'OK':
        #  Extraemos el teléfono y lo guardamos en nuestro diccionario existente
        info_extra = detalles.get('result', {})
        comercio['telefono'] = info_extra.get('formatted_phone_number', 'No disponible')
    
    # Un pequeño delay para no saturar la API y evitar bloqueos por exceso de solicitudes
    time.sleep(0.1)

df = pd.DataFrame(lista_comercios)
print(df)

df.to_excel("censo_supermercados_cba.xlsx", index=False)


## retomar con la paginación (next_page_token)