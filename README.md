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

## Comprobador CSV experimental en Blood (evidencia de desarrollo)

El comprobador opcional [`blood/dashboard_csv`](blood/dashboard_csv/README.md) revisa la estructura de un CSV explícito por stdin (límite de 8 MiB, UTF-8, encabezados y filas). Devuelve un recuento estructural o un error fijo; **no sustituye la validación autorizada de pandas ni la aplicación Streamlit**. Todas las pruebas siguientes usaron datos sintéticos, sin abrir el conjunto de datos real.

### Blood 0.0.30: paridad nativa del componente

El manifiesto histórico [`blood/qa/dashboard_csv/manifest.json`](blood/qa/dashboard_csv/manifest.json) conserva **0.0.24** como versión primaria y **0.0.28** como regresión experimental. Los ensayos de [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) no cambian esos pines ni el código histórico en Git: cada ejecución verificó sus bytes y copió los ocho archivos `.blood` del proveedor CSV desde el [commit oficial `c28f0905`](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/csv) únicamente al espacio temporal de compilación. La fuente efectiva compartida tiene **14 archivos, 206 105 bytes**, y SHA-256 de inventario canónico `5a8861bbacea04825dd4399aab6f5f4e931ea435a63ee92cff7cf79938dde93a`.

| Plataforma nativa | Compilador / store vintage | Prueba |
| --- | --- | --- |
| Windows x64, sin emulación | `0.0.30 #29ac5249 / #0a10e4f8` | [CI 53094085834](https://github.com/JukeNews/Dashboard/actions/runs/53094085834), commit [`47522f20`](https://github.com/JukeNews/Dashboard/commit/47522f2083bb0e9718b8b76126c0cda0737830db): 9 pruebas del componente (VM, nativo dev y release), 690/690 casos del ejecutable extraído observados como PE AMD64. |
| macOS ARM64, sin Rosetta | `0.0.30 #76630ce8 / #0a10e4f8` | [CI 53099866781](https://github.com/JukeNews/Dashboard/actions/runs/53099866781), commit [`1a389257`](https://github.com/JukeNews/Dashboard/commit/1a38925716ab8adc4a128790caafbf243fc55e54): 15 pruebas del compilador, 9 del componente y 690/690 casos del ejecutable Mach-O ARM64 extraído. |
| Linux ARM64, aarch64 nativo | `0.0.30 #a0f93d20 / #0a10e4f8` | [CI 53100160829](https://github.com/JukeNews/Dashboard/actions/runs/53100160829), commit [`f7ab074c`](https://github.com/JukeNews/Dashboard/commit/f7ab074c1a98be62e6ff5bbf57773954a2b402fe): 15 pruebas del compilador, 9 del componente y 690/690 casos del ejecutable ELF64 AArch64 extraído. |

Los tres resultados comparten 229 casos aceptados y 461 rechazados, resumen de salida SHA-256 `74e7efa5c5c413fdd83ac5b1626d775ad7864cc820bd33cf9fbbc0ea10768904`, e inventario de resultados SHA-256 `e97ca35e43aae4d0bd035974b8777c83e243f039c54d110a7b9f34dfb0f53ba2`. Windows normaliza únicamente los finales CRLF al comparar la salida; macOS y Linux ARM64 compararon stdout/stderr exactos sin normalización. Las huellas de los ejecutables son de arquitectura distinta, no se espera que coincidan:

- Windows x64: `05d690b2ff0ab383184ec4a37c28a74d7e2a2e6e4ed8b655032fd49750a957bf`.
- macOS ARM64: `ec6e239a4670313e8e7e9951365eaa095e61d5f613c629d46d762b7af02fe194`.
- Linux ARM64: `c7e2566f43dcce212e677f005496af76ba67edf9858d36770e5f39607e524ce0`.

**Linux x86_64 — evidencia anterior separada.** Una verificación local aislada de la fuente histórica [`1ac854c0`](https://github.com/JukeNews/Dashboard/commit/1ac854c09a865ba7d7eb0917dd4cbaf24651ff8c) usó el compilador oficial 0.0.30 `#b47e811c`, store vintage `#0a10e4f8` y Clang 19.1.7. Pasaron las 3 pruebas VM y 3 nativas; dos compilaciones independientes generaron un ELF x86-64 idéntico (SHA-256 `f30a560ac92549aab561c797567ad8a6f162d304c3dc1c1c67bb41f0459283ff`) y 690/690 casos cada una. Sin embargo, esa fuente conservaba el proveedor CSV **0.0.24**, no los ocho archivos del proveedor 0.0.30 empleados arriba. Es compatibilidad con el compilador nuevo, no prueba de paridad de la misma fuente efectiva. El recibo local de casos es `dad44e26f33bc3be1f6c29fde7adaac7945a149858831723f6879887fe737feb` y no corresponde a un CI público de 0.0.30 con el proveedor actualizado.

El siguiente objetivo es calificar esa misma fuente efectiva en Linux x86_64. Windows ARM64 nativo con 0.0.30 también permanece sin verificar. **El alcance es el comprobador experimental**, no una migración a Blood de la aplicación completa, ni una release, un instalador o un despliegue. Las pruebas empaquetaron los ejecutables solo en el runner temporal; las licencias y avisos se conservaron. `main` y la aplicación publicada no cambiaron.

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
