// web/script.js

// La URL base apunta al puerto donde se ejecuta Flask (app.py)
const API_BASE_URL = 'http://127.0.0.1:7071/api';
const ESPACIOS_CARROS = 100; // Debe coincidir con app.py
const ESPACIOS_MOTOS = 50;   // Debe coincidir con app.py

let occupancyChart; // Variable para la instancia del gráfico

// --- FUNCIÓN PARA INICIALIZAR Y ACTUALIZAR GRÁFICO (Chart.js) ---
function initializeChart(labels, carData, motoData) {
    const ctx = document.getElementById('occupancyChart').getContext('2d');

    // 1. Cálculo del valor máximo para el eje Y (DINÁMICO)
    // Encuentra la ocupación máxima entre carros y motos en los datos históricos
    const maxCar = Math.max(...carData);
    const maxMoto = Math.max(...motoData);
    const overallMax = Math.max(maxCar, maxMoto);

    // El máximo del eje Y será el máximo de los datos + 10 (para dar espacio),
    // o el máximo de los espacios totales, el que sea menor (para no exceder 100/50 innecesariamente).
    const yAxisMax = Math.min(
        Math.max(overallMax + 10, 20), // Asegura un mínimo de 20 si la ocupación es baja
        Math.max(ESPACIOS_CARROS, ESPACIOS_MOTOS)
    );

    // Si el gráfico ya existe, lo destruye antes de recrear (para evitar conflictos)
    if (occupancyChart) {
        occupancyChart.destroy();
    }

    occupancyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels, // Horas (ej: 07:15, 08:15, etc.)
            datasets: [{
                label: 'Carros Ocupados',
                data: carData,
                borderColor: '#005691', // Azul oscuro de Porvenir
                backgroundColor: 'rgba(0, 86, 145, 0.2)',
                tension: 0.4, // Suavizado de la línea
                fill: true,
                pointRadius: 5, // Hacer los puntos visibles para mayor claridad
                pointHoverRadius: 7
            }, {
                label: 'Motos Ocupadas',
                data: motoData,
                borderColor: '#ff8c00', // Naranja de Porvenir
                backgroundColor: 'rgba(255, 140, 0, 0.2)',
                tension: 0.4, // Suavizado de la línea
                fill: true,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Ocupación por Vehículo (Últimas Horas)'
                },
                legend: {
                    position: 'bottom', // Mover leyenda a la parte inferior
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: yAxisMax, // USANDO EL MÁXIMO DINÁMICO
                    title: {
                        display: true,
                        text: 'Espacios Ocupados'
                    },
                    ticks: {
                        stepSize: 5 // Asegurar que los ticks son amigables
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Hora del Registro'
                    }
                }
            }
        }
    });
}

// --- FUNCIÓN PRINCIPAL DE ACTUALIZACIÓN ---
async function updateDashboard() {
    try {
        // 1. Cargar Datos de Ocupación Actual, Predicciones e Historial
        const [sensorResponse, predResponse, historyResponse] = await Promise.all([
            fetch(`${API_BASE_URL}/sensor-data`),
            fetch(`${API_BASE_URL}/predictions?hours=4`),
            fetch(`${API_BASE_URL}/history`)
        ]);

        if (!sensorResponse.ok || !predResponse.ok || !historyResponse.ok) {
            throw new Error(`Error en el servidor: ${sensorResponse.status}, ${predResponse.status}, ${historyResponse.status}`);
        }

        const sensorData = await sensorResponse.json();
        const predData = await predResponse.json();
        // Aseguramos que los datos históricos estén ordenados por tiempo
        const historyData = (await historyResponse.json()).sort((a, b) => new Date(`2000/01/01 ${a.time}`) - new Date(`2000/01/01 ${b.time}`));

        // 2. Actualizar Ocupación Actual
        document.getElementById('car-occupancy').innerHTML =
            `🚗 Carros Ocupados: <strong>${sensorData.car_occupied} / ${ESPACIOS_CARROS}</strong>`;
        document.getElementById('moto-occupancy').innerHTML =
            `🏍️ Motos Ocupadas: <strong>${sensorData.moto_occupied} / ${ESPACIOS_MOTOS}</strong>`;

        // 3. Actualizar Predicciones IA
        const predDiv = document.getElementById('ia-predictions');
        predDiv.innerHTML = '';
        predData.predictions.forEach(p => {
            const key = Object.keys(p)[0];
            const value = Object.values(p)[0];
            // Usamos una clase para estilizar mejor las predicciones
            predDiv.innerHTML += `<p class="prediction-item"><strong>${key}</strong>: ${value}</p>`;
        });

        // 4. Recomendaciones y Alertas (Lógica de Decisión)
        const carPercent = sensorData.car_occupied / ESPACIOS_CARROS;
        const recommendationsDiv = document.getElementById('recommendations');

        // Predicción de ALERTA: Si la predicción a 1 hora supera el 85% de ocupación de carros
        const oneHourPredText = predData.predictions[0]['+1h'];
        const carPredMatch = oneHourPredText.match(/(\d+)\//); // Extraer el primer número
        const carPred = carPredMatch ? parseInt(carPredMatch[1], 10) : 0;
        const predPercent = carPred / ESPACIOS_CARROS;

        if (carPercent >= 0.9 || predPercent >= 0.85) {
            // Condición de ALERTA Crítica
            recommendationsDiv.className = 'alert critical';
            recommendationsDiv.innerHTML = '🚨 **ALERTA CRÍTICA**: Ocupación actual/futura (1h) superior al 85%. Evalúe desvío de personal a parqueaderos alternos.';
        } else if (carPercent >= 0.8) {
            // Condición de ALERTA
            recommendationsDiv.className = 'alert warning';
            recommendationsDiv.innerHTML = '⚠️ **ALERTA**: Alta ocupación de Carros. Sugerencia: Notificar al personal de seguridad y preparar plan de contingencia.';
        } else {
            // Condición Normal
            recommendationsDiv.className = 'alert success';
            recommendationsDiv.innerHTML = '✅ **NORMAL**: Ocupación estable. No se requieren acciones de gestión.';
        }

        // 5. Actualizar Gráfico Histórico
        const labels = historyData.map(d => d.time);
        const carData = historyData.map(d => d.car);
        const motoData = historyData.map(d => d.moto);
        initializeChart(labels, carData, motoData);

        // 6. Actualizar Estado de Conexión
        document.getElementById('status-check').innerHTML = `✅ Conexión Exitosa (${new Date().toLocaleTimeString()})`;
        document.getElementById('status-check').className = 'status-success';

    } catch (error) {
        console.error("Error al actualizar el dashboard:", error);
        document.getElementById('status-check').innerHTML = `❌ Error de Conexión. Revisa app.py: ${error.message}`;
        document.getElementById('status-check').className = 'status-error';
    }
}

// Iniciar la primera actualización inmediatamente y luego establecer el intervalo
updateDashboard();
setInterval(updateDashboard, 15000); // Actualiza cada 15 segundos
