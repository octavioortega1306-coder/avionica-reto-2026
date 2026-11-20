
import csv
from pathlib import Path
import matplotlib.pyplot as plt

# Rutas de los archivos
BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "flight_log.csv"

def read_flight_data(filename):
    """Lee el CSV y descarta registros corruptos."""

    valid_data = []
    discarded_rows = 0

    with open(filename, "r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)

        # Leer encabezados
        header = next(reader)

        for row in reader:
            # Comprobar número de columnas
            if len(row) != 4:
                discarded_rows += 1
                continue

            try:
                # Convertir los campos a números
                time_ms = int(row[0])
                altitude = float(row[1])
                acceleration = float(row[2])
                temperature = float(row[3])

                valid_data.append({
                    "time": time_ms / 1000.0,
                    "altitude": altitude,
                    "acceleration": acceleration,
                    "temperature": temperature
                })

            except ValueError:
                # Descartar valores vacíos o texto inválido
                discarded_rows += 1

    return valid_data, discarded_rows


def moving_average(values, window_size):
    """Calcula un promedio móvil sin NumPy ni Pandas."""

    if window_size < 1:
        raise ValueError("La ventana debe ser positiva")

    filtered = []
    running_sum = 0.0

    for i in range(len(values)):
        running_sum += values[i]

        if i >= window_size:
            running_sum -= values[i - window_size]

        count = min(i + 1, window_size)
        filtered.append(running_sum / count)

    return filtered


def calculate_velocity(times, altitudes):
    """Calcula velocidad vertical mediante diferencias finitas."""

    velocities = []
    n = len(times)

    for i in range(n):
        if i == 0:
            # Diferencia hacia adelante
            dt = times[1] - times[0]
            dh = altitudes[1] - altitudes[0]

        elif i == n - 1:
            # Diferencia hacia atrás
            dt = times[-1] - times[-2]
            dh = altitudes[-1] - altitudes[-2]

        else:
            # Diferencia central
            dt = times[i + 1] - times[i - 1]
            dh = altitudes[i + 1] - altitudes[i - 1]

        velocities.append(dh / dt)

    return velocities


def detect_events(times, altitudes, velocities):
    """Detecta despegue, apogeo y aterrizaje."""

    n = len(times)

    # Despegue: 3 muestras consecutivas en ascenso
    launch_index = None

    for i in range(n - 2):
        if all(
            altitudes[j] > 2.0 and velocities[j] > 2.0
            for j in range(i, i + 3)
        ):
            launch_index = i
            break

    if launch_index is None:
        raise ValueError("No se detectó el despegue")

    # Apogeo: máxima altitud filtrada después del despegue
    apogee_index = max(
        range(launch_index, n),
        key=lambda i: altitudes[i]
    )

    # Aterrizaje: cerca del suelo y velocidad estabilizada
    landing_index = None
    consecutive = 8

    for i in range(apogee_index + 1, n - consecutive + 1):
        stable = all(
            abs(altitudes[j]) < 2.0
            and abs(velocities[j]) < 2.0
            for j in range(i, i + consecutive)
        )

        if stable:
            landing_index = i
            break

    if landing_index is None:
        raise ValueError("No se detectó el aterrizaje")

    return launch_index, apogee_index, landing_index

# Programa principal
data, discarded = read_flight_data(INPUT_FILE)

times = [row["time"] for row in data]
altitudes = [row["altitude"] for row in data]

# Promedio móvil de 5 muestras
WINDOW_SIZE = 5
filtered_altitudes = moving_average(altitudes, WINDOW_SIZE)

# Velocidad vertical cruda y filtrada
raw_velocities = calculate_velocity(times, altitudes)
filtered_velocities = calculate_velocity(times, filtered_altitudes)

print("Procesamiento de telemetría")
print(f"Registros válidos: {len(data)}")
print(f"Registros descartados: {discarded}")
print(f"Ventana del promedio móvil: {WINDOW_SIZE}")

print("\nPrimeras 5 muestras:")
print("Tiempo | Altitud cruda | Altitud filtrada | Vel. filtrada")

for i in range(5):
    print(
        f"{times[i]:5.1f} s | "
        f"{altitudes[i]:10.3f} m | "
        f"{filtered_altitudes[i]:13.3f} m | "
        f"{filtered_velocities[i]:10.3f} m/s"
    )


# Detectar eventos del vuelo
launch, apogee, landing = detect_events(
    times, filtered_altitudes, filtered_velocities
)

# Métricas principales
apogee_altitude = filtered_altitudes[apogee]
apogee_time = times[apogee]

max_ascent_velocity = max(
    filtered_velocities[launch:apogee + 1]
)

# Velocidad media del descenso, obtenida de las altitudes
descent_duration = times[landing] - times[apogee]

average_descent_velocity = (
    filtered_altitudes[landing] - filtered_altitudes[apogee]
) / descent_duration

flight_duration = times[landing] - times[launch]

print("\n========== RESUMEN DEL VUELO ==========")

print(f"Despegue: {times[launch]:.2f} s")

print(
    f"Apogeo: {apogee_altitude:.2f} m "
    f"a los {apogee_time:.2f} s"
)

print(
    f"Velocidad máxima de ascenso: "
    f"{max_ascent_velocity:.2f} m/s"
)

print(
    f"Velocidad promedio de descenso: "
    f"{average_descent_velocity:.2f} m/s"
)

print(f"Aterrizaje: {times[landing]:.2f} s")

print(f"Tiempo total de vuelo: {flight_duration:.2f} s")

print(f"Registros descartados: {discarded}")


# Guardar los datos procesados en un segundo CSV
OUTPUT_FILE = BASE_DIR / "flight_processed.csv"

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "time_s",
        "altitude_raw_m",
        "altitude_filtered_m",
        "velocity_raw_ms",
        "velocity_filtered_ms"
    ])

    for i in range(len(times)):
        writer.writerow([
            round(times[i], 3),
            round(altitudes[i], 3),
            round(filtered_altitudes[i], 3),
            round(raw_velocities[i], 3),
            round(filtered_velocities[i], 3)
        ])

print(f"\nArchivo procesado generado: {OUTPUT_FILE}")


# Carpeta para guardar las gráficas
MEDIA_DIR = BASE_DIR.parent / "media"
MEDIA_DIR.mkdir(exist_ok=True)

# Gráfica 1: altitud contra tiempo
plt.figure(figsize=(10, 5))

plt.plot(times, altitudes, label="Altitud cruda",
         color="lightgray", linewidth=1)

plt.plot(times, filtered_altitudes,
         label=f"Altitud filtrada (N={WINDOW_SIZE})",
         color="blue", linewidth=1.5)

# Marcar los eventos detectados
events = [
    (launch, "Despegue", "green"),
    (apogee, "Apogeo", "red"),
    (landing, "Aterrizaje", "orange")
]

for index, name, color in events:
    plt.scatter(times[index], filtered_altitudes[index],
                color=color, s=55, zorder=5, label=name)

plt.xlabel("Tiempo (s)")
plt.ylabel("Altitud (m)")
plt.title("Telemetría: altitud durante el vuelo")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(MEDIA_DIR / "altitude_plot.png", dpi=200)
plt.close()

# Gráfica 2: velocidad vertical contra tiempo
plt.figure(figsize=(10, 5))

plt.plot(times, raw_velocities,
         label="Velocidad cruda",
         color="lightgray", linewidth=1)

plt.plot(times, filtered_velocities,
         label=f"Velocidad filtrada (N={WINDOW_SIZE})",
         color="blue", linewidth=1.5)

plt.axhline(0, color="black", linestyle="--", linewidth=0.8)

plt.xlabel("Tiempo (s)")
plt.ylabel("Velocidad vertical (m/s)")
plt.title("Telemetría: velocidad vertical")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(MEDIA_DIR / "velocity_plot.png", dpi=200)
plt.close()

print("Gráficas guardadas en la carpeta media/")


# Comparación de ventanas del promedio móvil
WINDOWS = [5, 15]

print("\n========== COMPARACIÓN DE FILTROS ==========")

plt.figure(figsize=(10, 5))

for window in WINDOWS:
    filtered = moving_average(altitudes, window)
    velocities = calculate_velocity(times, filtered)

    launch_i, apogee_i, landing_i = detect_events(
        times, filtered, velocities
    )

    print(f"\nVentana N={window}")
    print(f"Apogeo detectado: {filtered[apogee_i]:.2f} m")
    print(f"Tiempo de apogeo: {times[apogee_i]:.2f} s")
    print(f"Velocidad máxima: {max(velocities[launch_i:apogee_i + 1]):.2f} m/s")

    plt.plot(
        times,
        velocities,
        label=f"N={window}",
        linewidth=1.2
    )

plt.xlabel("Tiempo (s)")
plt.ylabel("Velocidad vertical (m/s)")
plt.title("Comparación de filtros de promedio móvil")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(MEDIA_DIR / "filter_comparison.png", dpi=200)
plt.close()

print("\nComparación guardada en media/filter_comparison.png")
