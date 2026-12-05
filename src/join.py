import glob
import pandas as pd

archivos = glob.glob('archivos_omie/marginalpdbc_*.1')
lista_dataframes = []

for archivo in archivos:
    try:
        # Leemos el archivo. 
        # skiprows=1 salta la cabecera "MARGINALPDBC;"
        # skipfooter=1 salta el asterisco final "*"
        df = pd.read_csv(archivo, sep=';', skiprows=1, skipfooter=1, engine='python', header=None)
        
        # Basado en tu imagen, las columnas son:
        # 0:Año, 1:Mes, 2:Día, 3:Hora, 4:Precio_PT, 5:Precio_ES, 6:Vacia
        df_filtrado = df.iloc[:, [0, 1, 2, 3, 5]].copy()
        df_filtrado.columns = ['Year', 'Month', 'Day', 'Hour', 'Precio_Mercado_Eur_MWh']
        
        # Arreglamos la hora (OMIE las marca de 1 a 24, Python necesita de 0 a 23)
        df_filtrado['Hour'] = df_filtrado['Hour'] - 1
        
        # Creamos una columna DateTime real uniendo Año, Mes, Día y Hora
        df_filtrado['Fecha_Hora'] = pd.to_datetime(df_filtrado[['Year', 'Month', 'Day', 'Hour']])
        
        # Nos quedamos solo con lo que necesitamos
        df_final = df_filtrado[['Fecha_Hora', 'Precio_Mercado_Eur_MWh']]
        lista_dataframes.append(df_final)
        
    except Exception as e:
        print(f"Error procesando {archivo}: {e}")

# Unimos todos los archivos en un solo DataFrame
df_total = pd.concat(lista_dataframes, ignore_index=True)

# Ordenamos cronológicamente
df_total.sort_values('Fecha_Hora', inplace=True)

# Exportamos a CSV
df_total.to_csv('datos_mercado_omie.csv', index=False)
print("¡Éxito! Todos los archivos se han unido en 'datos_mercado_omie.csv'")