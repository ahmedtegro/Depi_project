# Renewable Solar Energy Dashboard

## Share and run on a teammate PC

1. Install Python 3.10 or newer. Keep the folder contents together. Internet access is needed for initial dependency installation.
2. On Windows double-click run_dashboard.bat. On macOS/Linux open a terminal in the folder and run bash run_dashboard.sh. The launcher creates a local virtual environment, installs dependencies, and starts the dashboard.

If the packaged joblib model is missing, corrupt, incompatible with the local scikit-learn, or cannot predict, the app trains and caches a replacement from renewable_clean.csv. All app data paths are relative to app.py.

## Included files and data

- renewable_clean.csv: normalized table used by the app and fallback training.
- best_solar_model.joblib: optional pretrained HistGradientBoosting artifact.
- The raw data, the cleaning/EDA notebook and the ML notebook are in the EDA and ML folders of this repository.
- app.py: Streamlit + Plotly dashboard.
- requirements.txt: six lightweight runtime dependencies.
- run_dashboard.bat and run_dashboard.sh: setup and launch scripts.

The dashboard provides year/season/weather filters, four KPI cards, daily and monthly trends, seasonal hourly curves, GHI/weather plots, and a live simulator. The simulator forces output to zero when its daylight gate is off. A heuristic is used only if local model training itself cannot run.

The supplied data spans 2017-01-01 to 2022-08-31. The benchmark trains on daytime rows through 2021 and tests on 2022. HistGradientBoosting achieved 249.885 Wh daytime MAE and 142.204 Wh full-day MAE in the compact rerun. The EDA reports 112.754 MWh total energy, 5,020 Wh peak interval, and 55.002 kWh mean daily output. EDA weather contrasts are observational, and energy/GHI is not physical module efficiency.
