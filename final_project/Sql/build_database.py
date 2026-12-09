import sqlite3
from pathlib import Path
import pandas as pd

here = Path(__file__).parent
data_dir = here.parent / 'EDA'
db_path = here / 'renewable_solar_energy.db'

sql = (here / 'renewable_solar_energy_sql.sql').read_text(encoding='utf-8')
marker = '-- 2. DATA QUALITY CHECKS'
split_at = sql.rfind('-- ====', 0, sql.index(marker))
create_part = sql[:split_at]
query_part = sql[split_at:]

if db_path.exists():
    db_path.unlink()

con = sqlite3.connect(db_path)
con.executescript(create_part)
pd.read_csv(data_dir / 'renewable_clean.csv').to_sql('renewable_energy', con, if_exists='append', index=False)
pd.read_csv(data_dir / 'renewable_daily.csv').to_sql('renewable_daily', con, if_exists='append', index=False)
con.executescript(query_part)
con.commit()

print('renewable_energy rows:', con.execute('SELECT COUNT(*) FROM renewable_energy').fetchone()[0])
print('renewable_daily rows:', con.execute('SELECT COUNT(*) FROM renewable_daily').fetchone()[0])
print('Database created:', db_path)
con.close()
