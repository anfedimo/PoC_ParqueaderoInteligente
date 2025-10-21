from flask import send_from_directory, Flask, jsonify, request
from flask_cors import CORS
import joblib
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import os # Importamos 'os' para manejar rutas de archivos

# --- 1. CONFIGURACIÓN DE RUTAS Y APP ---

# Definición de la ruta a la carpeta 'web' de forma ABSOLUTA, 
# independientemente de dónde se ejecute app.py.
# BASE_DIR es '.../src', STATIC_FILES_DIR es '.../web'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_FILES_DIR = os.path.join(BASE_DIR, '..', 'web')

# Inicialización de la aplicación Flask
app = Flask(__name__)
# Aplicamos CORS INMEDIATAMENTE para permitir peticiones del dashboard
CORS(app)

# --- 2. CONSTANTES ---
ESPACIOS_CARROS = 100
ESPACIOS_MOTOS = 50

# --- LISTA DE FEATURES REQUERIDAS (11 CARACTERÍSTICAS) ---
# Esta lista COINCIDE con las columnas generadas por pd.get_dummies() en ai_predictor.py
REQUIRED_FEATURES = [
    'hour', 'minute', 'month',
    'day_of_week_Tuesday', 'day_of_week_Wednesday', 'day_of_week_Thursday',
    'day_of_week_Friday', 'day_of_week_Saturday', 'day_of_week_Sunday',
    'weather_nublado', 'weather_soleado'
]

# --- 3. CARGA DE MODELOS Y ESTADO SIMULADO ---
car_model_rf = None
moto_model_rf = None

try:
    # La ruta relativa es correcta si app.py se ejecuta desde 'src/'
    car_model_rf = joblib.load('../data/car_rf_model.pkl')
    moto_model_rf = joblib.load('../data/moto_rf_model.pkl')
    print("Modelos IA cargados exitosamente.")
except Exception as e:
    # Se añade el detalle del error para facilitar la depuración
    print(f"ADVERTENCIA: Modelos IA no encontrados o error de carga: {e}. Ejecute ai_predictor.py primero.")

# Estado actual simulado (reemplaza Cosmos DB en la PoC local)
CURRENT_OCCUPANCY = {'car_occupied': 75, 'moto_occupied': 35}

# --- 4. RUTAS ESTÁTICAS (FRONTEND) CORREGIDAS ---

# Ruta Raíz: Sirve el index.html (Dashboard)
@app.route('/')
def serve_dashboard():
    # Usamos send_from_directory con la ruta absoluta
    response = send_from_directory(STATIC_FILES_DIR, 'index.html')
    # Añadimos cabeceras para evitar problemas de caché en el navegador
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

# Ruta Estática General: Sirve CSS, JS, e Imágenes (ej: /style.css, /script.js, /porv.png)
@app.route('/<path:filename>')
def static_files(filename):
    # Esta ruta intercepta /style.css, /script.js, /porv.png, etc.
    return send_from_directory(STATIC_FILES_DIR, filename)

# --- 5. ENDPOINTS DE LA API (BACKEND) ---

@app.route('/api/health')
def health_check():
    # Este endpoint se usará en el frontend para validar la conexión
    return jsonify({"status": "healthy", "timestamp": datetime.now()})

@app.route('/api/sensor-data', methods=['GET'])
def sensor_data():
    # En un sistema real, esto leería de un archivo/DB actualizado por el simulador IoT
    return jsonify({
        "car_occupied": CURRENT_OCCUPANCY['car_occupied'],
        "moto_occupied": CURRENT_OCCUPANCY['moto_occupied'],
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/predictions', methods=['GET'])
def get_predictions():
    # Parámetro para determinar cuántas horas hacia el futuro predecir (default: 4h)
    hours = int(request.args.get('hours', 4))

    predictions = []
    current_time = pd.to_datetime(datetime.now())

    # Simulación de la IA Híbrida: Predicción de demanda para las X horas futuras
    for h in range(1, hours + 1):
        future_time = current_time + pd.Timedelta(hours=h)

        # 1. Inicializar el Feature Vector con Ceros
        feature_vector = {f: 0 for f in REQUIRED_FEATURES}

        # 2. Asignar las variables de tiempo (Numéricas)
        feature_vector['hour'] = future_time.hour
        feature_vector['minute'] = future_time.minute
        feature_vector['month'] = future_time.month

        # 3. Asignar los valores DUMMY (Día de la semana)
        day_name = future_time.day_name()
        day_key = f'day_of_week_{day_name}'
        if day_key in feature_vector:
            feature_vector[day_key] = 1 # Si es el día, se setea a 1

        # 4. Simular y asignar los valores DUMMY (Clima Futuro)
        # Simulación simple, consistente con los patrones del IoT Simulator (soleado 60%, nublado 30%, lluvia 10%)
        r = np.random.rand()
        if r < 0.3:
            feature_vector['weather_nublado'] = 1
        elif r < 0.4:
            pass # Lluvia (base/dropped) queda en 0
        else:
            feature_vector['weather_soleado'] = 1

        # Crear el DataFrame, asegurando que las columnas COINCIDAN con REQUIRED_FEATURES
        # Esto es CRÍTICO para la compatibilidad con el modelo de ML
        feature_df = pd.DataFrame([feature_vector], columns=REQUIRED_FEATURES)

        # 5. Predicción
        car_pred, moto_pred = 0, 0
        if car_model_rf is not None and moto_model_rf is not None:
            car_pred = int(car_model_rf.predict(feature_df)[0])
            moto_pred = int(moto_model_rf.predict(feature_df)[0])

        predictions.append({
            f'+{h}h': f'🚗 {car_pred}/{ESPACIOS_CARROS}, 🏍️ {moto_pred}/{ESPACIOS_MOTOS}'
        })

    return jsonify({"predictions": predictions, "timestamp": datetime.now()})


@app.route('/api/history', methods=['GET'])
def get_history():
    # Simulación de datos históricos de las últimas 4 horas
    history_data = []
    now = datetime.now()

    # Genera datos cada 15 minutos (16 puntos en 4 horas)
    for i in range(16):
        time_point = now - timedelta(minutes=15 * (15 - i))

        # Simulación: ocupación base alta, con fluctuaciones
        base_car = 70 + 3 * np.sin(time_point.hour + time_point.minute / 60)
        base_moto = 30 + 1.5 * np.cos(time_point.hour + time_point.minute / 60)

        car_occ = int(np.clip(base_car + np.random.randint(-5, 5), 0, ESPACIOS_CARROS))
        moto_occ = int(np.clip(base_moto + np.random.randint(-3, 3), 0, ESPACIOS_MOTOS))

        history_data.append({
            "time": time_point.strftime("%H:%M"),
            "car": car_occ,
            "moto": moto_occ
        })

    return jsonify(history_data)


# --- 6. INICIO DEL SERVIDOR ---
if __name__ == '__main__':
    # La aplicación se ejecuta en el puerto 7071 (el que usa el frontend en script.js)
    app.run(debug=True, port=7071)
