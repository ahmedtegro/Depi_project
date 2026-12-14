# Solar Output Fluctuation Analysis

**Graduation Project 2026 / 2027** — Information Technology Colleague (ITC)
**Scholarship:** Digital Egypt Pioneers Initiative (DEPI) · Data Scientist track
**Supervisor:** Doha Mohamed

A data science project that studies why solar energy output fluctuates and how weather conditions affect it, then estimates daily energy production with machine learning. The data covers **196,776 readings taken every 15 minutes, from 2017-01-01 to 2022-08-31**.

## Team

| # | Name | Role |
|---|---|---|
| 1 | Ahmed Hossam Ahmed Abotoggar | Team Leader — data, EDA, visualization |
| 2 | Mahmoud Salem | SQL Developer |
| 3 | Kareem Mohamed | Dashboard Developer |
| 4 | Omar Ghanem | ML Engineer |
| 5 | Abdullah Ashraf | ML Engineer |

## Key findings

- A summer day gives about **4.2×** the energy of a winter day (81.0 vs 19.1 kWh).
- Sunlight (GHI) is the strongest driver (correlation 0.88 on daytime readings).
- Daytime output under 81–100% cloud cover is **55% lower** than under 0–20% cloud cover (748 vs 1,660 Wh).
- **Extra Trees** estimates daily energy on an untouched, later test period (2021-07-04 to 2022-08-30) with **MAE 6.72 kWh, RMSE 11.49 kWh and R² 0.909**. The monthly seasonal baseline has MAE 22.66 kWh.

## Repository structure

| Folder | Content |
|---|---|
| `EDA/` | Data cleaning and exploratory analysis notebook, raw and cleaned data |
| `ML/` | Daily energy models, training script, metrics and predictions |
| `Dashboard/` | Streamlit dashboard with filters, KPIs, charts and a live simulator |
| `Sql/` | SQLite database script, 15 analysis queries and 4 views |
| `primary_docs/` | Original project document, early presentation and video |

Root files: `README.md`, `Project_Booklet.pdf` (project booklet), `Infographic.png` (project infographic), `Video_3min.mp4` (intro video) and the final presentation `.pptx`.

## Requirements

- Python 3.10 or newer
- Internet access for the first installation of dependencies
- Main libraries: pandas, NumPy, scikit-learn, joblib, Plotly, Streamlit, Matplotlib, Jupyter

## How to run

### 1. EDA
Open `EDA/renewable_cleaning_eda22.ipynb` in Jupyter. The data files are in the same folder.

### 2. Machine learning
```bash
cd ML
pip install -r requirements.txt
python train_model.py
```
The script is reproducible (random seed 42). It compares five models on a chronological validation period, retrains the best one and writes `model_comparison.csv`, `metrics.csv`, `test_predictions.csv` and `feature_importance.csv`. The notebook `renewable_machine_learning.ipynb` shows the same steps with outputs.

### 3. SQL database
```bash
cd Sql
pip install pandas
python build_database.py
```
This creates `renewable_solar_energy.db` (2 tables, 5 indexes and 4 views) from the SQL file and the CSV files in `EDA/`. You can also run `renewable_sql_analysis.ipynb`. The `.db` file is listed in `.gitignore`, so each person builds it locally.

### 4. Dashboard
- Windows: double-click `Dashboard/run_dashboard.bat`
- macOS / Linux: `cd Dashboard && bash run_dashboard.sh`

The launcher creates a virtual environment, installs the dependencies and starts the app in the browser.

## Methodology

We followed CRISP-DM: business understanding, data understanding, data preparation, modeling, evaluation and deployment.

- **Data quality:** no missing values, no duplicates, no invalid values, energy is exactly zero at night, and 10 time gaps (up to 5 days) that were kept as they are.
- **Daily model:** the target is daily energy (`total_kwh`). Features are daily average GHI, temperature, humidity, wind and cloud cover, plus the month as sine and cosine. The split is chronological (never shuffled): the newest 20% of days are the final test.
- **Models compared:** Linear Regression, Decision Tree, Random Forest, Extra Trees, Hist Gradient Boosting. Extra Trees had the lowest validation MAE (5.50 kWh).

## Important notes

- The daily model uses weather averages of the same date, so it **estimates** production once the weather is known. It is not a day-ahead forecast.
- The dashboard simulator uses a separate Hist Gradient Boosting model for single 15-minute readings. Its errors are in Wh and are not comparable with the daily model in kWh.
- Weather effects are observed associations, not proven causes: rain, clouds and humidity often occur together.
- Results describe this test period only and do not guarantee future performance.

## Data source

Kaggle — "Renewable Power Generation and weather Conditions" dataset.

## Deliverables

| Deliverable | Location |
|---|---|
| Intro video (3 min) | `Video_3min.mp4` in this folder |
| Infographic | `Infographic.png` in this folder |
| Presentation | `Solar_Energy_Output_Fluctuation_Analysis.pptx` in this folder |
| Project booklet (PDF) | `Project_Booklet.pdf` in this folder |
