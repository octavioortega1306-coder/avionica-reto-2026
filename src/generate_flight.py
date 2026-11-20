
import csv
import math
import random
from pathlib import Path

# Parámetros de la simulación
DT = 0.1
G = 9.81
THRUST_ACCEL = 60.0
DESCENT_SPEED = 6.0
TEMP_INITIAL = 20.0
LAPSE_RATE = 0.0065
NOISE_SIGMA = 0.5

random.seed(42)

OUTPUT = Path(__file__).resolve().parent / "flight_log.csv"

# Duración de las primeras fases
RAMP_END = 2.0
BURN_END = 3.5

# Condiciones al finalizar la propulsión
burn_duration = BURN_END - RAMP_END
burn_velocity = THRUST_ACCEL * burn_duration
burn_altitude = 0.5 * THRUST_ACCEL * burn_duration**2

# Apogeo: momento en que la velocidad llega a cero
coast_duration = burn_velocity / G
apogee_time = BURN_END + coast_duration
apogee_altitude = burn_altitude + burn_velocity**2 / (2 * G)

# Descenso y aterrizaje
landing_time = apogee_time + apogee_altitude / DESCENT_SPEED
end_time = landing_time + 3.0

data = []
sample_count = math.ceil(end_time / DT) + 1

for i in range(sample_count):
    time = i * DT

    if time < RAMP_END:
        # Cohete en reposo
        altitude = 0.0
        accel_sensor = G

    elif time < BURN_END:
        # Ascenso propulsado
        t = time - RAMP_END
        altitude = 0.5 * THRUST_ACCEL * t**2
        accel_sensor = THRUST_ACCEL + G

    elif time < apogee_time:
        # Ascenso balístico bajo gravedad
        t = time - BURN_END
        altitude = (burn_altitude + burn_velocity * t
                    - 0.5 * G * t**2)
        accel_sensor = 0.0

    elif time < landing_time:
        # Descenso idealizado con paracaídas
        t = time - apogee_time
        altitude = apogee_altitude - DESCENT_SPEED * t
        accel_sensor = G

    else:
        # Cohete nuevamente en tierra
        altitude = 0.0
        accel_sensor = G

    altitude = max(0.0, altitude)

    # Ruido gaussiano del sensor barométrico
    measured_altitude = altitude + random.gauss(0, NOISE_SIGMA)

    # Temperatura según gradiente atmosférico
    temperature = TEMP_INITIAL - LAPSE_RATE * altitude

    data.append([
        round(time * 1000),
        round(measured_altitude, 3),
        round(accel_sensor, 3),
        round(temperature, 3)
    ])

# Guardar los datos en formato CSV
with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "time_ms",
        "altitude_m",
        "accel_z_ms2",
        "temp_c"
    ])
 
    # Registros corruptos que se insertarán durante el vuelo
    corrupt_rows = {
        15000: ["15000", "", "0.0", "16.9"],
        25000: ["25000", "ERR", "9.81", "17.2"],
        35000: ["35000", "350.0", "9.81"]
    }

    for row in data:
        writer.writerow(row)

        # Inserta un registro corrupto después de uno válido
        if row[0] in corrupt_rows:
            writer.writerow(corrupt_rows[row[0]])


print("Simulación completada")
print(f"Muestras generadas: {len(data)}")
print(f"Apogeo teórico: {apogee_altitude:.2f} m")
print(f"Tiempo de apogeo: {apogee_time:.2f} s")
print(f"Tiempo de aterrizaje: {landing_time:.2f} s")
print(f"Duración total simulada: {(sample_count - 1) * DT:.1f} s")
print(f"Archivo guardado en: {OUTPUT}")
