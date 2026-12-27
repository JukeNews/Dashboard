# Análisis de anuncios de venta de vehículos

Este proyecto consiste en una aplicación web interactiva para explorar anuncios de venta de vehículos usados en Estados Unidos. Su objetivo es visualizar la distribución del kilometraje y analizar su relación con el precio de venta de los automóviles.

## Funcionalidades

- Histograma de kilometraje.
- Gráfico de dispersión de precio frente al kilometraje.
- Filtros por tipo de vehículo.
- Casillas de verificación para mostrar u ocultar los gráficos.
- Estadísticas descriptivas y vista previa de los datos.

## Datos y herramientas

El conjunto de datos utilizado es `vehicles_us.csv`. El proyecto se desarrolló con Python, pandas, Plotly y Streamlit.

## Ejecución local

```bash
pip install -r requirements.lock
streamlit run app.py
```

To run the checks locally, install `requirements-dev.txt` and run `pytest`.

Para reproducir el análisis exploratorio desde la raíz del proyecto:

```python
import pandas as pd
car_data = pd.read_csv('vehicles_us.csv')
print(car_data.info())
print(car_data.describe())
print(car_data.isna().sum())
print(car_data[['odometer', 'price']].corr())
```

La aplicación conserva el histograma y el gráfico de dispersión originales; los valores ausentes se excluyen solo de las visualizaciones que los requieren.

## Aplicación web

https://vehicles-dashboard-sprint7.onrender.com/

## Support

If you find my open-source tools and projects useful, you can support ongoing development on [Ko-fi](https://ko-fi.com/juke). Donations are completely optional and never required.

- **[GoFundMe](https://gofund.me/267a0abd9)** — help me pay for my medical bills (optional and never required).


## Optional automatic update checks

Run `python -I update_check.py --watch` in a terminal with Python 3.10 or newer.
It checks GitHub immediately and every 24 hours while open. Stop with Ctrl+C.
Use `python -I update_check.py --check` for one read-only check.
The companion runs separately so using the app does not start this network check.

In a Git checkout, review the displayed comparison before typing `yes`.
Only a clean main branch can fast-forward to the exact commit you approved.
Rebuild or restart after updating. No dependencies are installed automatically.
In a downloaded copy, or with `--release`, only stable numeric releases are offered.
Approval opens the official release page. Choose and install the appropriate package there.
No response means no installation. The checker never asks for account details.
