# SQL Part

File: `renewable_solar_energy_sql.sql` (SQLite 3)

It contains the table definitions, indexes, data quality checks, 15 analysis queries and 4 reusable views.

## Option 1: one command
1. Install Python 3.10+ and pandas: `pip install pandas`
2. Run from this folder: `python build_database.py`

This creates `renewable_solar_energy.db`, loads `renewable_clean.csv` and `renewable_daily.csv` from the `EDA` folder, and creates the tables and views. Open the .db file in DB Browser for SQLite to run the queries.

## Option 2: DB Browser for SQLite
1. Create a new database and run the `CREATE TABLE` and `CREATE INDEX` statements from the top of the SQL file.
2. File > Import > Table from CSV file: import `EDA/renewable_clean.csv` into `renewable_energy` and `EDA/renewable_daily.csv` into `renewable_daily`.
3. Run the rest of the SQL file.
