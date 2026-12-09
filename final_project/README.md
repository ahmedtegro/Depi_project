# SQL Part

`renewable_solar_energy_sql.sql` holds the SQL (SQLite 3): tables, indexes, data quality checks, 15 analysis queries and 4 views.

`renewable_sql_analysis.ipynb` runs the same queries in Jupyter with `%%sql` cells, and the results are saved inside it.

## Run
1. `pip install -r requirements.txt`
2. `jupyter notebook renewable_sql_analysis.ipynb`
3. Run the cells from top to bottom. The first cells create `renewable_solar_energy.db` and load `renewable_clean.csv` and `renewable_daily.csv` from the `EDA` folder.

## Alternative: one command without Jupyter
`pip install pandas`, then `python build_database.py`. This creates `renewable_solar_energy.db` from the SQL file and the CSVs in the `EDA` folder.
