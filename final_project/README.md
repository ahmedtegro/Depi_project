# Renewable Energy: Solar Output Fluctuation Analysis

A data science project that studies why solar energy output fluctuates and how weather conditions affect it. The data covers 196,776 readings taken every 15 minutes, from 2017-01-01 to 2022-08-31.

## Repository structure

| Folder | Content |
|---|---|
| `EDA` | Data cleaning and exploratory analysis notebook, raw and cleaned data |
| `ML` | Daily energy prediction models, training script, results |
| `Dashboard` | Streamlit dashboard with filters, KPIs, trends and a live simulator |
| `SQL` | SQLite database script, analysis queries and views |

## How to run

- Dashboard: open the `Dashboard` folder and run `run_dashboard.bat` (Windows) or `bash run_dashboard.sh` (macOS/Linux). Python 3.10+ is required.
- ML: open the `ML` folder, run `pip install -r requirements.txt`, then `python train_model.py`.
- SQL: open the `SQL` folder and follow its README.
- EDA: open `EDA/renewable_cleaning_eda22.ipynb` in Jupyter. The data files are in the same folder.

## Main ML result

Extra Trees was selected on validation MAE. On the final chronological test period (2021-07-04 to 2022-08-30) it reached MAE 6.715 kWh, RMSE 11.487 kWh and R2 0.909. The model uses daily weather averages of the same date, so it is an estimate once the weather is known, not a forecast made before the day starts.

## Team

Add the team members and the supervisor here.
