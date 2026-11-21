
# Reto de Reclutamiento AAIAQ 2026

## Ruta 1: Telemetría y adquisición de datos

**Autor:** José Octavio Ortega Penagos  
**Carrera:** Licenciatura en Tecnología  
**Institución:** UNAM ENES Juriquilla

## Descripción

Este proyecto simula un vuelo de una carga útil y procesa
los datos de telemetría para identificar los principales
eventos del vuelo.

La simulación considera las fases de rampa, propulsión,
vuelo balístico, descenso con paracaídas y aterrizaje.

El procesamiento incluye validación de registros,
filtrado mediante promedio móvil, cálculo de velocidad
vertical y detección de despegue, apogeo y aterrizaje.

## Herramientas

- Python 3.13.1
- Matplotlib
- Visual Studio Code
- Git y GitHub
- LaTeX mediante Overleaf

No se utilizan NumPy, Pandas ni SciPy para los cálculos.

## Estructura del proyecto

- `src/generate_flight.py`: genera el vuelo simulado.
- `src/process_flight.py`: procesa los datos.
- `src/flight_log.csv`: registro generado del vuelo.
- `src/flight_processed.csv`: resultados procesados.
- `media/`: gráficas del análisis.
- `docs/`: reporte técnico y código LaTeX.

## Instalación

Se requiere Python 3 y Matplotlib.

Instalar Matplotlib:

```bash
python -m pip install matplotlib
```

## Ejecución

Desde la carpeta principal del proyecto:

Generar los datos del vuelo:

```bash
python src/generate_flight.py
```

Procesar los datos y generar las gráficas:

```bash
python src/process_flight.py
```

## Resultados

Con una ventana de promedio móvil N=5:

- Apogeo detectado: 480.54 m
- Tiempo de apogeo: 12.80 s
- Velocidad máxima de ascenso: 87.96 m/s
- Velocidad media de descenso: -5.95 m/s
- Registros descartados: 3

## Comparación de filtros

Se compararon las ventanas N=5 y N=15.

El filtro con N=15 reduce las fluctuaciones de velocidad,
pero también introduce mayor retraso y reduce los
valores máximos estimados.

## Gráficas

- `media/altitude_plot.png`
- `media/velocity_plot.png`
- `media/filter_comparison.png`

## Limitaciones

El despliegue del paracaídas se modela como un cambio
instantáneo a velocidad de descenso constante.

La telemetría incorpora ruido gaussiano, pero no representa
todos los efectos aerodinámicos de un vuelo real.

## Estado

Implementación principal de la Ruta 1 completada.
