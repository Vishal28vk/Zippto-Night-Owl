import io, zipfile, requests
import streamlit as st
import pandas as pd
import numpy as np

URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
st.set_page_config(page_title="Zippto Night Owl Analytics", page_icon="🦉", layout="wide")
st.title("🦉 Zippto Night Owl | Midnight Delivery Analytics")
st.caption("Night: 00:00–04:00 IST | Launch: 28 September 2026")

@st.cache_data(show_spinner="Loading and cleaning assessment data…")
def load_data():
    res = requests.get(URL, timeout=90)
    res.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(res.content))
    o = pd.read_csv(z.open("orders.csv"))
    a = pd.read_csv(z.open("experiment_assignment.csv"))
    o = o.drop_duplicates("order_id", keep="first").copy()
    aliases = {"bombay":"Mumbai","mumbai":"Mumbai","bengaluru":"Bengaluru","bangalore":"Bengaluru","blr":"Bengaluru","gurgaon":"Gurugram","gurugram":"Gurugram","hyderabad":"Hyderabad","hyd":"Hyderabad"}
    o["city_clean"] = o.city.astype(str).str.strip().str.lower().map(aliases)
    utc = pd.to_datetime(o.created_at, errors="coerce", utc=True)
    app = o.source_system.eq("app")
    local_app = pd.to_datetime(o.loc[app, "created_at"], errors="coerce")
    ts = pd.Series(pd.NaT, index=o.index, dtype="datetime64[ns]")
    ts.loc[app] = local_app.values
    ts.loc[~app] = utc.loc[~app].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None).values
    o["ts"] = ts
    test = o.is_test.astype(str).str.lower().isin(["true","1"])
    d = o[o.status.eq("DELIVERED") & ~test & o.city_clean.notna() & o.ts.ge(pd.Timestamp("2026-09-28"))].copy()
    d["night"] = d.ts.dt.hour.lt(4)
    d["band"] = np.where(d.night, "Night", "Day")
    d["week"] = d.ts.dt.to_period("W").astype(str)
    d = d.merge(a[["customer_id","experiment_group"]], on="customer_id", how="left")
    return d, a

try:
    df, assignments = load_data()
except Exception as e:
    st.error(f"Could not load source dataset: {e}")
    st.stop()

st.sidebar.header("Filters")
cities = ["All"] + sorted(df.city_clean.dropna().unique().tolist())
city = st.sidebar.selectbox("City", cities)
bands = st.sidebar.multiselect("Hour band", ["Night","Day"], default=["Night","Day"])
groups = ["All"] + sorted(df.experiment_group.dropna().unique().tolist())
group = st.sidebar.selectbox("Experiment group", groups)
weeks = sorted(df.week.dropna().unique().tolist())
selected_weeks = st.sidebar.multiselect("Week", weeks, default=weeks)
f = df[df.band.isin(bands) & df.week.isin(selected_weeks)]
if city != "All": f = f[f.city_clean.eq(city)]
if group != "All": f = f[f.experiment_group.eq(group)]

c1,c2,c3,c4 = st.columns(4)
c1.metric("Delivered orders", f"{len(f):,}")
c2.metric("GMV", f"₹{f.gmv.sum():,.0f}")
c3.metric("AOV", f"₹{f.gmv.mean():,.2f}" if len(f) else "—")
c4.metric("On-time delivery", f"{f.delivered_minutes.le(f.promised_minutes).mean()*100:.1f}%" if len(f) else "—")
left,right = st.columns(2)
left.subheader("Orders by hour band")
left.bar_chart(f.groupby("band").size().rename("Orders"))
right.subheader("GMV by hour band")
right.bar_chart(f.groupby("band").gmv.sum().rename("GMV (₹)"))
st.subheader("City × hour-band performance")
summary = f.groupby(["city_clean","band"]).agg(orders=("order_id","count"),gmv=("gmv","sum"),aov=("gmv","mean")).reset_index()
st.dataframe(summary.round(2), use_container_width=True, hide_index=True)
st.subheader("Weekly order trend")
st.line_chart(f.groupby(["week","band"]).size().unstack(fill_value=0))
st.subheader("Night experiment")
night = df[df.night].groupby("experiment_group").agg(night_orders=("order_id","count")).reset_index()
sizes = assignments.groupby("experiment_group").customer_id.nunique().rename("assigned_users")
night = night.merge(sizes,on="experiment_group",how="left")
night["night_orders_per_assigned_user"] = night.night_orders / night.assigned_users
st.dataframe(night.round(4), use_container_width=True, hide_index=True)
st.caption("Source: Zippto Night Owl assessment dataset v1.1. Delivered-order metrics exclude refunds, cancellations, duplicates and test orders.")
