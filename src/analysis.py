import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

print("1. Leyendo tus datos de OMIE para detectar los años disponibles...")
df_omie = pd.read_csv('datos_mercado_omie.csv')
df_omie['Fecha_Hora'] = pd.to_datetime(df_omie['Fecha_Hora'])
df_omie['Fecha'] = df_omie['Fecha_Hora'].dt.normalize()
df_omie_diario = df_omie.groupby('Fecha')['Precio_Mercado_Eur_MWh'].mean().reset_index()

# Detectamos los años únicos que tienes en tu archivo
df_omie_diario['Year'] = df_omie_diario['Fecha'].dt.year
anios = sorted(df_omie_diario['Year'].unique())
print(f"¡Años detectados listos para analizar!: {anios}")

print("\n2. Extrayendo datos eólicos diarios de REE para esos años (Tardará unos segundos)...")
url_ree = "https://apidatos.ree.es/es/datos/generacion/estructura-generacion"
headers = {'Accept': 'application/json', 'Content-Type': 'application/json', 'Host': 'apidatos.ree.es'}

datos_eolica = []

for anio in anios:
    # Dividimos en semestres para que la API no sufra
    periodos = [
        (f'{anio}-01-01T00:00', f'{anio}-06-30T23:59'),
        (f'{anio}-07-01T00:00', f'{anio}-12-31T23:59')
    ]
    for inicio, fin in periodos:
        parametros = {
            'start_date': inicio,
            'end_date': fin,
            'time_trunc': 'day',
            'geo_trunc': 'electric_system',
            'geo_limit': 'peninsular',
            'geo_ids': '8741'
        }
        try:
            respuesta = requests.get(url_ree, params=parametros, headers=headers)
            if respuesta.status_code == 200:
                datos = respuesta.json()
                for tecnologia in datos.get('included', []):
                    if tecnologia.get('type') == 'Eólica':
                        for valor in tecnologia['attributes']['values']:
                            datos_eolica.append({
                                'Fecha': valor['datetime'][:10],
                                'Produccion_MWh': valor['value']
                            })
                        break
                print(f"✅ Tramo {inicio[:10]} a {fin[:10]} descargado.")
        except Exception as e:
            print(f"❌ Error de conexión en {anio}: {e}")

df_ree = pd.DataFrame(datos_eolica)
df_ree['Fecha'] = pd.to_datetime(df_ree['Fecha'])

print("\n3. Cruzando datos y calculando la evolución del Efecto Canibalización...")
df_final = pd.merge(df_omie_diario, df_ree, on='Fecha', how='inner')
df_final['Year'] = df_final['Fecha'].dt.year

resultados = []
for anio in sorted(df_final['Year'].unique()):
    df_anio = df_final[df_final['Year'] == anio]
    # Exigimos un mínimo de 30 días cruzados para que la estadística sea rigurosa
    if len(df_anio) > 30:
        corr = df_anio['Produccion_MWh'].corr(df_anio['Precio_Mercado_Eur_MWh'])
        precio_medio = df_anio['Precio_Mercado_Eur_MWh'].mean()
        resultados.append({'Año': anio, 'Correlación': corr, 'Precio Medio (€/MWh)': precio_medio})

df_resultados = pd.DataFrame(resultados)

print("\n--- RESULTADOS ESTADÍSTICOS POR AÑO ---")
print(df_resultados.to_string(index=False))
print("---------------------------------------")

# --- GRÁFICA PARA EL DOCUMENTO LATEX ---
plt.style.use('seaborn-v0_8-whitegrid')
plt.figure(figsize=(8, 6))

# Creamos un gráfico de barras para ver cómo la correlación se hace más negativa
ax = sns.barplot(x='Año', y='Correlación', data=df_resultados, palette='Reds_r')

plt.title('Agravamiento del Efecto Canibalización Eólico (Evolución Anual)', fontsize=14)
plt.xlabel('Año de Mercado', fontsize=12)
plt.ylabel('Coeficiente de Correlación $\\rho$ (Viento vs Precio)', fontsize=12)
plt.axhline(0, color='black', linewidth=1.2)

# Escribimos el número exacto debajo de cada barra
for index, row in df_resultados.iterrows():
    plt.text(index, row['Correlación'] - 0.05, f"{row['Correlación']:.3f}", 
             color='black', ha="center", fontweight='bold')
    
plt.tight_layout()
plt.savefig('evolucion_canibalizacion_multianual.png', dpi=300)
print("\n✅ Gráfica final guardada como 'evolucion_canibalizacion_multianual.png'")