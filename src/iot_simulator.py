import pandas as pd
import numpy as np

# --- 1. Definición de Parámetros ---
ESPACIOS_CARROS = 100
ESPACIOS_MOTOS = 50
DIAS_HISTORICO = 365 # Un año de datos

# Patrones de ocupación (simulados)
def get_occupancy(hour, day_of_week, weather, is_weekend):
    # Lógica de simulación basada en los patrones descritos
    base_car = 0.0
    base_moto = 0.0

    # Simulación de picos (8-10 AM, 5-7 PM)
    if 8 <= hour <= 10 or 17 <= hour <= 19:
        base_car = 0.85
        base_moto = 0.75
    elif 10 <= hour < 17 and hour not in (12, 13):
        base_car = 0.88
        base_moto = 0.78
    # ... (lógica completa de simulación basada en el README)

    # Ajuste por clima
    if weather == 'lluvia':
        base_car += 0.20
        base_moto -= 0.40

    car_spaces = min(ESPACIOS_CARROS, int(base_car * ESPACIOS_CARROS + np.random.randint(-5, 5)))
    moto_spaces = min(ESPACIOS_MOTOS, int(base_moto * ESPACIOS_MOTOS + np.random.randint(-3, 3)))

    return car_spaces, moto_spaces

# --- 2. Generación del DataFrame Histórico ---
def generate_historical_data():
    data = []
    start_date = pd.to_datetime('2024-01-01')

    for i in range(DIAS_HISTORICO * 24 * 4): # Cada 15 minutos
        timestamp = start_date + pd.Timedelta(minutes=15 * i)

        hour = timestamp.hour
        day_of_week = timestamp.day_name()
        is_weekend = timestamp.weekday() >= 5

        # Simulación de clima
        weather = np.random.choice(['soleado', 'nublado', 'lluvia'], p=[0.6, 0.3, 0.1])

        car_occ, moto_occ = get_occupancy(hour, day_of_week, weather, is_weekend)

        data.append({
            'timestamp': timestamp,
            'hour': hour,
            'day_of_week': day_of_week,
            'weather': weather,
            'car_occupied': car_occ,
            'moto_occupied': moto_occ
        })

    df = pd.DataFrame(data)
    df.to_csv('../data/historical_data.csv', index=False)
    print("Datos históricos generados en data/historical_data.csv")
    return df

if __name__ == '__main__':
    generate_historical_data()