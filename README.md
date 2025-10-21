🚗 PoC - Sistema de Parqueadero Inteligente Porvenir

✨ Descripción General del Proyecto

Esta Prueba de Concepto (PoC) implementa un Sistema de Gestión Inteligente de Parqueaderos diseñado para optimizar la eficiencia operativa y la toma de decisiones en el parqueadero corporativo de Porvenir Colombia.

El sistema integra tecnologías emergentes para:

Monitoreo en Tiempo Real: Simulación de sensores IoT para conocer la ocupación actual.

Predicción de Demanda: Uso de Inteligencia Artificial para predecir la ocupación futura.

Recomendaciones Proactivas: Generación de alertas y sugerencias de gestión basadas en las predicciones.

🎓 Contexto Académico

Aspecto

Detalle

Materia

Tendencias Emergentes en Software

Programa

Maestría en Arquitectura de Software

Actividad

Socialización y evaluación de la solución al reto (Etapa 5)

Objetivo

Aplicar IoT, Cloud Computing e IA para mejorar la competitividad de un proyecto existente.

💡 Tecnologías Clave y Tendencias Emergentes

Tecnología

Rol en la PoC

Tendencia

IoT (Simulado)

Recolección de datos de ocupación, clima y hora en tiempo real.

Edge Computing & Data Streams

Inteligencia Artificial

Predicción de ocupación futura (hasta 4 horas) mediante un modelo Híbrido (Random Forest + Gradient Boosting).

Machine Learning & Analytics

Cloud (Azure/Flask)

Simulación de una API RESTful con Flask, representando una Azure Function, para servir datos a la web.

Serverless & Cloud Functions

Frontend Web

Dashboard simple (HTML/CSS/JS) para visualización de métricas en tiempo real y predicciones.

Data Visualization & Real-Time Dashboards

🏗️ Arquitectura de la Solución (Vista Lógica)

El sistema opera con tres componentes principales, conectados por APIs REST:

IoT Simulator (iot_simulator.py): Genera datos históricos y simula la ocupación en tiempo real.

AI Service (ai_predictor.py y app.py): Carga los modelos de IA y expone el endpoint de predicción.

Dashboard Web: Consume datos en tiempo real y predicciones para la visualización.

graph LR
subgraph Python Backend (Servicio API)
A[iot_simulator.py / data/historical_data.csv] --> B(ai_predictor.py / Modelos PKL);
B --> C[app.py - API Flask (Endpoints /api/...)];
end
D[Web Browser (HTML/JS)] -- Consume datos y Predicciones --> C;
C -- Simulación de datos actuales --> E[IoT Data State (JSON en Memoria)];


💻 Estructura del Repositorio

```text
├── data/
│   ├── historical_data.csv     # Datos históricos generados por IoT Simulator
│   ├── car_rf_model.pkl        # Modelo entrenado para predicción de carros
│   └── moto_rf_model.pkl       # Modelo entrenado para predicción de motos
├── src/
│   ├── app.py                  # API Flask (Servidor de Backend y Dashboard)
│   ├── ai_predictor.py         # Script de entrenamiento y guardado de modelos
│   └── iot_simulator.py        # Script para generar datos históricos
├── web/
│   ├── index.html              # Interfaz de usuario (Dashboard)
│   ├── script.js               # Lógica de consumo de API y gráficos (Chart.js)
│   ├── style.css               # Estilos del Dashboard
│   └── porv.png                # Logo de Porvenir (asset)
└── README.md                   # Este archivo
```

⚙️ Guía de Instalación y Ejecución Local

Siga estos pasos para levantar el entorno completo de la Prueba de Concepto.

Paso 1: Configuración del Entorno

Asegúrese de tener Python 3.x instalado.

Clonar el repositorio (si aplica).

Instalar dependencias: Navegue al directorio src/ y use el siguiente comando:

pip install pandas scikit-learn numpy flask flask-cors joblib


Paso 2: Generación de Datos Históricos (IoT Simulator)

Este script crea el archivo base para entrenar los modelos de IA.

Asegúrese de que la carpeta data/ exista.

Ejecute el simulador:

```text
python3 src/iot_simulator.py
```


Resultado Esperado: Creación del archivo data/historical_data.csv.

Paso 3: Entrenamiento de la Inteligencia Artificial (AI Predictor)

Este script entrena los modelos Híbridos (Random Forest) y los guarda en archivos .pkl para su uso posterior en el servicio API.

Ejecute el script de entrenamiento:

```text
python3 src/ai_predictor.py
```

Resultado Esperado: Creación de data/car_rf_model.pkl y data/moto_rf_model.pkl.

Paso 4: Inicialización del Servicio API y Dashboard

Este script inicia la API de Flask, que carga los modelos .pkl y sirve la interfaz web (Dashboard).

Ejecute la aplicación:

```text
python3 src/app.py
```

Acceder al Dashboard: Abra su navegador y navegue a la URL indicada por Flask, que usualmente es:

[http://127.0.0.1:7071/](http://127.0.0.1:7071/)


El Dashboard se actualizará automáticamente cada 15 segundos con nuevos datos simulados.

🚀 Endpoints de la API (Flask)

La API permite desacoplar la lógica del backend del frontend, siguiendo principios de microservicios:

Endpoint

Método

Descripción

Respuesta Ejemplo

```text
/
```

GET

Sirve la interfaz web principal (index.html).

HTML del Dashboard.

```text
/api/health
```

GET

Verifica el estado del servicio API.

```text
{"status": "healthy"}
```

```text
/api/sensor-data
```

GET

Obtiene la ocupación actual simulada por IoT.

```text
{"car_occupied": 75, "moto_occupied": 35}
```

```text
/api/predictions
```

GET

Devuelve las predicciones de ocupación para las próximas 4 horas (IA).

```text
{"predictions": [{" +1h": "🚗 78/100, 🏍️ 32/50"}, ... ]}
```

🛡️ Licencia y Uso

Este proyecto se proporciona bajo la licencia MIT para fines académicos y de prueba de concepto.

Créditos:

Autor(es): grupo 8

Programa: Maestría en Arquitectura de Software

Universidad: Universidad de La Sabana

Uso Permitido: Fines educativos, investigación, y demostraciones de PoC.