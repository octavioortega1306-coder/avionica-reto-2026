
import csv
import math
import random
from pathlib import Path

# Configuración
DT = 0.1  # Intervalo de muestreo: 100 ms
G = 9.81
ACCEL = 60.0
random.seed(42)

# Guardaremos el CSV en la carpeta src
OUTPUT = Path(__file__).resolve().parent / "flight_log.csv"

datos = []
altura = 0.0
velocidad = 0.0

# Primera versión: rampa, propulsión y ascenso balístico
for i in range(150):
    tiempo = i * DT

    if tiempo < 2.0:
        aceleracion = 0.0

    elif tiempo < 3.5:
        aceleracion = ACCEL

    else:
        aceleracion = -G

    # Integración de la aceleración
    if tiempo >= 2.0:
        altura += velocidad * DT + 0.5 * aceleracion * DT**2
        velocidad += aceleracion * DT

    altura_real = max(0.0, altura)
    altura_medida = altura_real + random.gauss(0, 0.5)

    # Gradiente térmico aproximado
    temperatura = 20.0 - 0.0065 * altura_real

    # Lectura idealizada de acelerómetro
    acelerometro = aceleracion + G

    datos.append([
        round(tiempo * 1000),
        round(altura_medida, 3),
        round(acelerometro, 3),
        round(temperatura, 3)
    ])

with open(OUTPUT, "w", newline="", encoding="utf-8") as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow([
        "time_ms",
        "altitude_m",
        "accel_z_ms2",
        "temp_c"
    ])
    escritor.writerows(datos)

print(f"Archivo generado: {OUTPUT}")
print(f"Muestras generadas: {len(datos)}")
