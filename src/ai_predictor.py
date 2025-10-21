import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib # Para guardar el modelo
import numpy as np

# --- 1. Carga y Feature Engineering ---
df = pd.read_csv('../data/historical_data.csv')

# Creación de 18 características (ej. One-Hot Encoding de día y clima)
df = pd.get_dummies(df, columns=['day_of_week', 'weather'], drop_first=True)

# Variables de tiempo y estacionales
df['month'] = pd.to_datetime(df['timestamp']).dt.month
df['minute'] = pd.to_datetime(df['timestamp']).dt.minute

FEATURES = [col for col in df.columns if col not in ['timestamp', 'car_occupied', 'moto_occupied']]

X = df[FEATURES]
y_car = df['car_occupied']
y_moto = df['moto_occupied']

X_train, X_test, y_car_train, y_car_test = train_test_split(X, y_car, test_size=0.2, random_state=42)
# ... (Split para motos)

# --- 2. Entrenamiento del Modelo IA Híbrido ---
def train_and_evaluate(X_train, y_train, X_test, y_test, vehicle_type):
    # Combinación de Random Forest y Gradient Boosting (Híbrido)
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    gbr_model = GradientBoostingRegressor(n_estimators=100, random_state=42)

    # Entrenamiento (la "hibridez" se maneja en el pipeline de predicción)
    rf_model.fit(X_train, y_train)
    gbr_model.fit(X_train, y_train)

    # Predicciones de prueba (usando RF como principal para el ejemplo)
    y_pred = rf_model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"{vehicle_type} - MAE: {mae:.2f}, R2: {r2:.2f}")

    # Guardar ambos modelos (para la API)
    joblib.dump(rf_model, f'../data/{vehicle_type}_rf_model.pkl')
    joblib.dump(gbr_model, f'../data/{vehicle_type}_gbr_model.pkl')

if __name__ == '__main__':
    train_and_evaluate(X_train, y_car_train, X_test, y_car_test, 'car')
    # ... (Llamar para 'moto')