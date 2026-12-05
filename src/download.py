import os
import requests
import pandas as pd
from datetime import date, timedelta

# Crea la carpeta
os.makedirs('archivos_omie', exist_ok=True)

# Define el rango de fechas
fecha_inicio = date(2023, 1, 1)
fecha_fin = date.today()

# ¡IMPORTANTE! Copia la URL de descarga de uno de los archivos de la web
# Haz clic derecho en uno de ellos > "Copiar dirección de enlace"
# Reemplaza esta URL_BASE con la que te salga, dejando la parte del archivo al final
URL_BASE = "https://www.omie.es/es/file-download?parents%5B0%5D=marginalpdbc&filename="

current_date = fecha_inicio
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

while current_date <= fecha_fin:
    # Formateamos la fecha a AAAAMMDD (ej. 20230101)
    fecha_str = current_date.strftime('%Y%m%d')
    nombre_archivo = f"marginalpdbc_{fecha_str}.1"
    
    url = URL_BASE + nombre_archivo
    ruta_guardado = os.path.join('archivos_omie', nombre_archivo)
    
    # Solo descarga si no lo hemos descargado ya
    if not os.path.exists(ruta_guardado):
        respuesta = requests.get(url, headers=headers)
        if respuesta.status_code == 200:
            with open(ruta_guardado, 'wb') as f:
                f.write(respuesta.content)
            print(f"Descargado: {nombre_archivo}")
        else:
            print(f"Error {respuesta.status_code} al descargar {nombre_archivo}")
            
    current_date += timedelta(days=1)