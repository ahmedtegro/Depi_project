from pathlib import Path
import numpy as np,pandas as pd,plotly.express as px,plotly.graph_objects as go,streamlit as st
from joblib import load
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import Pipeline
st.set_page_config(page_title="Solar Energy Dashboard",page_icon="☀️",layout="wide")
ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "renewable_clean.csv"
MODEL_PATH = ROOT / "best_solar_model.joblib"
@st.cache_data
def load_data():
 d=pd.read_csv(ROOT/"renewable_clean.csv",parse_dates=["time","date"]).sort_values("time")
 d["total_kwh"]=d.energy_wh/1000
 return d
@st.cache_resource
def load_model():
    p = ROOT / "best_solar_model.joblib"
    try:
        if not p.is_file(): raise FileNotFoundError("Packaged model is absent")
        bundle = load(p)
        if not isinstance(bundle, dict) or not callable(getattr(bundle.get("model"), "predict", None)):
            raise TypeError("Unexpected model artifact format")
        probe = pd.read_csv(DATA_PATH, nrows=1, parse_dates=["time", "date"])
        bundle["model"].predict(features(probe, bundle["feature_list"]))
        bundle["source"] = "packaged model"
        return bundle
    except Exception as exc:
        d = pd.read_csv(DATA_PATH, parse_dates=["time", "date"]).sort_values("time").reset_index(drop=True)
        x = features(d, None); train = (d.year <= 2021) & (d.is_sun == 1)
        if not train.any(): raise ValueError("No daytime training rows through 2021 in renewable_clean.csv") from exc
        estimator = HistGradientBoostingRegressor(max_iter=160, learning_rate=0.08, max_leaf_nodes=31, l2_regularization=1, random_state=42)
        estimator.fit(x.loc[train], d.loc[train, "energy_wh"])
        return {"model": Pipeline([("estimator", estimator)]), "feature_list": x.columns.tolist(),
            "model_name": "RandomForest (local fallback)", "source": "trained from renewable_clean.csv",
            "load_note": "Packaged model unavailable (" + type(exc).__name__ + "); trained a compatible model locally."}
def features(z,names):
 z=z.copy(); z["hour_sin"]=np.sin(2*np.pi*z.hour/24); z["hour_cos"]=np.cos(2*np.pi*z.hour/24)
 z["month_sin"]=np.sin(2*np.pi*z.month/12); z["month_cos"]=np.cos(2*np.pi*z.month/12)
 z["day_of_year"]=pd.to_datetime(z.time).dt.dayofyear; z["ghi_sunlight"]=z.ghi*z.sunlight_ratio
 z["temp_clouds"]=z.temp*z.clouds_all; z["clear_sky_index"]=z.ghi/(z.sunlight_ratio+1e-5)
 ns=["ghi","temp","pressure","humidity","wind_speed","rain_1h","snow_1h","clouds_all","sunlight_time","day_length","sunlight_ratio","hour_sin","hour_cos","month_sin","month_cos","day_of_year","ghi_sunlight","temp_clouds","clear_sky_index"]
 cat=pd.get_dummies(z[["weather_type","season"]].astype(str),prefix=["weather_type","season"],dtype=float)
 x = pd.concat([z[ns].astype(float).reset_index(drop=True),cat.reset_index(drop=True)],axis=1)
 return x if names is None else x.reindex(columns=names,fill_value=0)
def fallback(r): return max(0,float(r.ghi)*(1-float(r.clouds_all)/130)*max(.15,1-.004*max(0,float(r.temp)-25))*5)
d=load_data(); st.title("☀ Renewable Solar Energy"); st.caption(f"15-minute observations: {d.time.min():%Y-%m-%d} — {d.time.max():%Y-%m-%d}")
with st.sidebar:
 st.header("Filters"); years=sorted(d.year.unique()); sy=st.multiselect("Year",years,years)
 ss=st.multiselect("Season",sorted(d.season.unique()),sorted(d.season.unique()))
 sw=st.multiselect("Weather type",sorted(d.weather_type.unique()),sorted(d.weather_type.unique()))
f=d[d.year.isin(sy)&d.season.isin(ss)&d.weather_type.isin(sw)]
if f.empty: st.warning("No rows match these filters."); st.stop()
daily=f.groupby("date",as_index=False).agg(total_kwh=("total_kwh","sum")); daily["rolling_7d"]=daily.total_kwh.rolling(7,min_periods=1).mean()
means=f.groupby("date").total_kwh.sum(); peak=f.loc[f.energy_wh.idxmax()]; ph=int(f.groupby("hour").energy_wh.mean().idxmax())
k=st.columns(4); k[0].metric("Total MWh",f"{f.energy_wh.sum()/1e6:,.3f}"); k[1].metric("Peak 15-min Wh",f"{f.energy_wh.max():,.0f}",help=str(peak.time)); k[2].metric("Avg Daily kWh",f"{means.mean():,.2f}"); k[3].metric("Peak Hour",f"{ph:02d}:00")
t1,t2,t3=st.tabs(["Production","Weather","Simulator"])
with t1:
 a,b=st.columns(2)
 with a:
  g=go.Figure(); g.add_scatter(x=daily.date,y=daily.total_kwh,name="Daily"); g.add_scatter(x=daily.date,y=daily.rolling_7d,name="Rolling 7d"); g.update_layout(title="Daily energy and 7-day rolling mean",yaxis_title="kWh"); st.plotly_chart(g,use_container_width=True)
 with b:
  mo=f.assign(month_start=f.time.dt.to_period("M").dt.to_timestamp()).groupby("month_start",as_index=False).total_kwh.sum()
  st.plotly_chart(px.bar(mo,x="month_start",y="total_kwh",title="Monthly energy"),use_container_width=True)
 hr=f.groupby(["season","hour"],as_index=False).energy_wh.mean()
 st.plotly_chart(px.line(hr,x="hour",y="energy_wh",color="season",markers=True,title="Hourly energy curve by season"),use_container_width=True)
with t2:
 color=st.selectbox("Scatter color",["temp","clouds_all"])
 st.plotly_chart(px.scatter(f.sample(min(12000,len(f)),random_state=42),x="ghi",y="energy_wh",color=color,title="GHI vs energy"),use_container_width=True)
 wt=f.groupby("weather_type",as_index=False).energy_wh.mean()
 st.plotly_chart(px.bar(wt,x="weather_type",y="energy_wh",title="Mean energy by weather type 1–5"),use_container_width=True)
with t3:
 st.subheader("Live simulator"); model=load_model()
 with st.form("simulator"):
  a,b,c=st.columns(3)
  date=a.date_input("Date",pd.Timestamp("2022-06-21").date()); hour=b.slider("Hour",0,23,12); ghi=c.slider("GHI",0.,230.,150.)
  temp=a.slider("Temperature °C",-16.6,35.8,20.); clouds=b.slider("Cloud cover %",0,100,25); sunlight=c.slider("Sunlight ratio",0.,1.,.7)
  rain=a.number_input("Rain",min_value=0.,value=0.); snow=b.number_input("Snow",min_value=0.,value=0.); weather=c.selectbox("Weather type",[1,2,3,4,5],index=1)
  season=["Winter","Spring","Summer","Autumn"][(date.month%12)//3]
  submit=st.form_submit_button("Estimate")
 if submit:
  sun=(ghi>10 and sunlight>0 and 6<=hour<=18)
  row=pd.DataFrame([dict(time=pd.Timestamp(date)+pd.Timedelta(hours=hour),date=pd.Timestamp(date),year=date.year,month=date.month,hour=hour,ghi=ghi,temp=temp,pressure=1015,humidity=70,wind_speed=3.5,rain_1h=rain,snow_1h=snow,clouds_all=clouds,sunlight_time=sunlight*600,day_length=720,sunlight_ratio=sunlight,weather_type=weather,season=season,is_sun=int(sun))])
  if not sun: pred=0.; label="Night gate"
  else:
   try:
    model=load_model()
    pred=max(0,float(model["model"].predict(features(row,model["feature_list"]))[0])); label=model.get("source","trained model")
    if model.get("load_note"): st.caption(model["load_note"])
   except Exception as exc:
    pred=fallback(row.iloc[0]); label="Heuristic fallback: "+type(exc).__name__
  st.metric("Estimated energy",f"{pred:,.0f} Wh / 15 min"); st.caption(label+"; scenario estimate, not a guaranteed forecast.")
