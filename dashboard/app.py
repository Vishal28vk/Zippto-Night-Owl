import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl | Night vs Day Economics")
st.caption("Place the cleaned launch-delivered extract at data/cleaned/launch_delivered_orders.csv.")
DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "cleaned" / "launch_delivered_orders.csv"
if not DATA_FILE.exists():
    st.error(f"Data file not found: {DATA_FILE}. Run the notebook and place the cleaned launch extract here.")
    st.stop()

df = pd.read_csv(DATA_FILE, parse_dates=["ts"])
df["band"] = np.where(df["night"].astype(str).str.lower().isin(["true", "1"]), "Night", "Day")
st.sidebar.header("Filters")
cities = ["All"] + sorted(df.city_clean.dropna().unique().tolist())
city = st.sidebar.selectbox("City", cities)
bands = st.sidebar.multiselect("Hour band", ["Night", "Day"], default=["Night", "Day"])
groups = ["All"] + sorted(df.experiment_group.dropna().unique().tolist())
group = st.sidebar.selectbox("Experiment group", groups)
weeks = sorted(df.week.dropna().unique().tolist())
selected_weeks = st.sidebar.multiselect("Week", weeks, default=weeks)
f = df[df.band.isin(bands) & df.week.isin(selected_weeks)]
if city != "All":
    f = f[f.city_clean == city]
if group != "All":
    f = f[f.experiment_group == group]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Delivered orders", f"{len(f):,}")
c2.metric("GMV", f"₹{f.gmv.sum():,.0f}")
c3.metric("AOV", f"₹{f.gmv.mean():,.2f}" if len(f) else "—")
c4.metric("On-time %", f"{(f.delivered_minutes <= f.promised_minutes).mean()*100:.1f}%" if len(f) else "—")
st.subheader("Orders and GMV by hour band")
st.bar_chart(f.groupby("band").agg(orders=("order_id", "count"), gmv=("gmv", "sum")))
st.subheader("City × hour-band")
st.dataframe(f.groupby(["city_clean", "band"]).agg(
    orders=("order_id", "count"), gmv=("gmv", "sum"), avg_aov=("gmv", "mean")
).reset_index(), use_container_width=True)
