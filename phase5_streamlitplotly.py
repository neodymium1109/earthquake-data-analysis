"""
app.py  –  Global Seismic Trends: Data-Driven Earthquake Insights
=================================================================
Streamlit dashboard covering all 30 analyst tasks.

Run:
    cd <project-root>
    streamlit run dashboard/app.py

Requirements (pip install):
    streamlit pandas plotly sqlalchemy pymysql
"""

import os, re
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Global Seismic Trends",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {background:#1e2130;border-radius:10px;padding:16px;margin:4px;}
    .section-title {font-size:1.3rem;font-weight:700;color:#f0a500;margin:16px 0 8px 0;}
    div[data-testid="stMetricValue"] {font-size:1.8rem;}
</style>
""", unsafe_allow_html=True)

# ── Data loading ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "usgs_earthquakes_clean.csv")

MONTH_NAMES = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
               7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}

def _assign_continent(lat, lon):
    if lat < -60:
        return "Antarctica"
    if -90 <= lat <= 90 and -170 <= lon <= -30:
        if lat >= 15:
            return "North America"
        return "South America"
    if 35 <= lat <= 72 and -25 <= lon <= 45:
        return "Europe"
    if -35 <= lat <= 38 and -20 <= lon <= 55:
        return "Africa"
    if -50 <= lat <= 10 and 100 <= lon <= 180:
        return "Oceania"
    if 5 <= lat <= 80 and 25 <= lon <= 180:
        return "Asia"
    return "Unknown"

def _alert_from_sig(sig):
    if pd.isna(sig):
        return None
    if sig >= 800:
        return "red"
    if sig >= 500:
        return "orange"
    if sig >= 100:
        return "yellow"
    return "green"

@st.cache_data(show_spinner="Loading earthquake data …")
def load_data():
    df = pd.read_csv(CSV_PATH, parse_dates=["time", "updated"])
    if "month_name" not in df.columns:
        df["month_name"] = df["month"].map(MONTH_NAMES)
    if "continent" not in df.columns:
        df["continent"] = df.apply(lambda r: _assign_continent(r["latitude"], r["longitude"]), axis=1)
    if "alert" not in df.columns:
        df["alert"] = df["sig"].apply(_alert_from_sig)
    return df

# ── Optional MySQL connection ─────────────────────────────────────────────────
def get_engine():
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "3306"))
    user = os.getenv("DB_USER", "root")
    pw   = os.getenv("DB_PASS", "Nirmala1109@")
    db   = os.getenv("DB_NAME", "earthquake1_db")
    try:
        eng = create_engine(f"mysql+pymysql://{user}:{quote_plus(pw)}@{host}:{port}/{db}?charset=utf8mb4", pool_pre_ping=True)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        return eng
    except Exception:
        return None

df = load_data()
engine = get_engine()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/1/17/USGS_logo_green.svg/200px-USGS_logo_green.svg.png", width=120)
    st.title("🌍 Seismic Insights")
    st.caption(f"Dataset: {len(df):,} events | {df['year'].min()}–{df['year'].max()}")

    if engine:
        st.success("✅ MySQL connected")
    else:
        st.info("📄 Running from CSV (no MySQL)")

    st.divider()
    min_mag = st.slider("Min magnitude filter", 2.5, 8.0, 2.5, 0.5)
    sel_years = st.multiselect("Filter by year", sorted(df["year"].unique()), default=[])
    sel_continent = st.multiselect("Filter by continent",
                                   sorted(df["continent"].dropna().unique()), default=[])
    st.divider()
    page = st.radio("📂 Section", [
        "🏠 Overview",
        "📏 Magnitude & Depth",
        "⏱ Time Analysis",
        "🌊 Tsunamis & Alerts",
        "🗺 Geographic Map",
        "📊 Quality Metrics",
        "📈 Seismic Trends",
        "🔍 SQL Query Viewer",
    ])

# ── Apply filters ─────────────────────────────────────────────────────────────
fdf = df[df["mag"] >= min_mag].copy()
if sel_years:
    fdf = fdf[fdf["year"].isin(sel_years)]
if sel_continent:
    fdf = fdf[fdf["continent"].isin(sel_continent)]

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("🌍 Global Seismic Trends Dashboard")
    st.markdown("**Data-Driven Earthquake Insights** — USGS API | 2021–2026")
    st.divider()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Events",    f"{len(fdf):,}")
    c2.metric("Max Magnitude",   f"{fdf['mag'].max():.1f}")
    c3.metric("Avg Depth (km)",  f"{fdf['depth_km'].mean():.1f}")
    c4.metric("Tsunami Events",  f"{int(fdf['tsunami'].sum()):,}")
    c5.metric("Countries",       f"{fdf['country'].nunique():,}")

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<p class="section-title">Earthquakes per Year</p>', unsafe_allow_html=True)
        yc = fdf.groupby("year").size().reset_index(name="count")
        fig = px.bar(yc, x="year", y="count", color="count",
                     color_continuous_scale="Reds",
                     labels={"count":"Events","year":"Year"})
        fig.update_layout(showlegend=False, coloraxis_showscale=False, height=300)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Magnitude Category Distribution</p>', unsafe_allow_html=True)
        mc = fdf["mag_category"].value_counts().reset_index()
        mc.columns = ["Category","Count"]
        order = ["Minor","Light","Moderate","Strong","Major","Great"]
        mc["Category"] = pd.Categorical(mc["Category"], categories=order, ordered=True)
        mc = mc.sort_values("Category")
        fig = px.bar(mc, x="Category", y="Count",
                     color="Category", color_discrete_sequence=px.colors.sequential.Oranges)
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<p class="section-title">Events by Continent</p>', unsafe_allow_html=True)
        cc = fdf["continent"].value_counts().reset_index()
        cc.columns = ["Continent","Count"]
        fig = px.pie(cc, names="Continent", values="Count",
                     color_discrete_sequence=px.colors.qualitative.Set3)
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.markdown('<p class="section-title">Depth Category Breakdown</p>', unsafe_allow_html=True)
        dc = fdf["depth_category"].value_counts().reset_index()
        dc.columns = ["Depth Cat","Count"]
        fig = px.bar(dc, x="Depth Cat", y="Count",
                     color="Depth Cat",
                     color_discrete_map={"Shallow":"#FF6B6B","Intermediate":"#FFD93D","Deep":"#4ECDC4"})
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: MAGNITUDE & DEPTH  (Q1–Q5)
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📏 Magnitude & Depth":
    st.title("📏 Magnitude & Depth Analysis")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Q1 Top 10 Strongest","Q2 Top 10 Deepest",
        "Q3 Shallow & Major","Q4 Depth by Continent","Q5 Mag by Type"])

    with tab1:
        st.subheader("Top 10 Strongest Earthquakes")
        top10 = fdf.nlargest(10, "mag")[["id","place","country","time","mag","depth_km","magType"]].reset_index(drop=True)
        st.dataframe(top10, use_container_width=True)
        fig = px.bar(top10, x="place", y="mag", color="mag",
                     color_continuous_scale="Reds",
                     labels={"mag":"Magnitude","place":"Location"})
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Top 10 Deepest Earthquakes")
        top10d = fdf.nlargest(10, "depth_km")[["id","place","country","time","depth_km","mag"]].reset_index(drop=True)
        st.dataframe(top10d, use_container_width=True)
        fig = px.bar(top10d, x="place", y="depth_km", color="depth_km",
                     color_continuous_scale="Blues",
                     labels={"depth_km":"Depth (km)","place":"Location"})
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("Shallow (<50 km) Earthquakes with Magnitude > 7.5")
        shallow_major = fdf[(fdf["depth_km"] < 50) & (fdf["mag"] > 7.5)][
            ["id","place","country","time","mag","depth_km","tsunami","alert"]].reset_index(drop=True)
        st.metric("Count", len(shallow_major))
        st.dataframe(shallow_major, use_container_width=True)

    with tab4:
        st.subheader("Average Depth per Continent")
        adc = fdf.groupby("continent")["depth_km"].agg(["mean","count"]).reset_index()
        adc.columns = ["Continent","Avg Depth (km)","Events"]
        adc = adc[adc["Continent"].notna() & (adc["Continent"] != "Unknown")]
        adc = adc.sort_values("Avg Depth (km)", ascending=False)
        st.dataframe(adc, use_container_width=True)
        fig = px.bar(adc, x="Continent", y="Avg Depth (km)", color="Avg Depth (km)",
                     color_continuous_scale="Viridis")
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        st.subheader("Average Magnitude per Magnitude Type")
        amt = fdf.groupby("magType")["mag"].agg(["mean","count"]).reset_index()
        amt.columns = ["magType","Avg Magnitude","Events"]
        amt = amt.sort_values("Avg Magnitude", ascending=False)
        st.dataframe(amt, use_container_width=True)
        fig = px.bar(amt, x="magType", y="Avg Magnitude", color="Avg Magnitude",
                     color_continuous_scale="Oranges")
        st.plotly_chart(fig, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: TIME ANALYSIS  (Q6–Q10)
# ═════════════════════════════════════════════════════════════════════════════
elif page == "⏱ Time Analysis":
    st.title("⏱ Time Analysis")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Q6 By Year","Q7 By Month","Q8 By Weekday","Q9 By Hour","Q10 By Network"])

    with tab1:
        yc = fdf.groupby("year").size().reset_index(name="Count")
        st.subheader("Earthquakes per Year")
        fig = px.line(yc, x="year", y="Count", markers=True,
                      labels={"year":"Year","Count":"Events"})
        fig.update_traces(line_color="#FF6B6B", marker_size=8)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(yc.sort_values("Count", ascending=False), use_container_width=True)

    with tab2:
        MONTH_ORDER = ["January","February","March","April","May","June",
                       "July","August","September","October","November","December"]
        mc = fdf.groupby("month_name").size().reset_index(name="Count")
        mc["month_name"] = pd.Categorical(mc["month_name"], categories=MONTH_ORDER, ordered=True)
        mc = mc.sort_values("month_name")
        st.subheader("Earthquakes per Month")
        fig = px.bar(mc, x="month_name", y="Count", color="Count",
                     color_continuous_scale="Blues",
                     labels={"month_name":"Month"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        DAY_ORDER = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        dc = fdf.groupby("day_of_week").size().reset_index(name="Count")
        dc["day_of_week"] = pd.Categorical(dc["day_of_week"], categories=DAY_ORDER, ordered=True)
        dc = dc.sort_values("day_of_week")
        st.subheader("Earthquakes by Day of Week")
        fig = px.bar(dc, x="day_of_week", y="Count", color="Count",
                     color_continuous_scale="Greens")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        hc = fdf.groupby("hour").size().reset_index(name="Count")
        st.subheader("Earthquakes per Hour of Day")
        fig = px.bar(hc, x="hour", y="Count", color="Count",
                     color_continuous_scale="Purples",
                     labels={"hour":"Hour (UTC)"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        nc = fdf.groupby("net").size().reset_index(name="Reports").sort_values("Reports", ascending=False).head(10)
        st.subheader("Most Active Reporting Networks")
        fig = px.bar(nc, x="net", y="Reports", color="Reports",
                     color_continuous_scale="Teal")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(nc, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: TSUNAMIS & ALERTS  (Q19–Q20 + Q11–Q13)
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🌊 Tsunamis & Alerts":
    st.title("🌊 Tsunamis, Alerts & Impact")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Q19 Tsunamis/Year","Q20 Alert Levels",
        "Q11 Top Impact Places","Q12 Impact/Continent","Q13 Impact/Alert"])

    with tab1:
        ty = fdf.groupby("year")["tsunami"].agg(["sum","count"]).reset_index()
        ty.columns = ["Year","Tsunami Events","Total Events"]
        ty["Tsunami %"] = (ty["Tsunami Events"] / ty["Total Events"] * 100).round(3)
        st.subheader("Tsunami Events per Year")
        fig = px.bar(ty, x="Year", y="Tsunami Events", color="Tsunami Events",
                     color_continuous_scale="Teal")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(ty, use_container_width=True)

    with tab2:
        al = fdf["alert"].fillna("none").value_counts().reset_index()
        al.columns = ["Alert Level","Count"]
        COLOR_MAP = {"red":"#e74c3c","orange":"#e67e22","yellow":"#f1c40f",
                     "green":"#2ecc71","none":"#95a5a6"}
        st.subheader("Earthquakes by Alert Level")
        fig = px.pie(al, names="Alert Level", values="Count",
                     color="Alert Level", color_discrete_map=COLOR_MAP)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(al, use_container_width=True)

    with tab3:
        top5 = fdf.nlargest(5, "sig")[["place","country","time","mag","depth_km","sig"]].reset_index(drop=True)
        top5.rename(columns={"sig":"Impact Score"}, inplace=True)
        st.subheader("Top 5 Places by Impact Score (sig)")
        st.dataframe(top5, use_container_width=True)

    with tab4:
        ic = fdf.groupby("continent")["sig"].agg(["sum","mean","count"]).reset_index()
        ic.columns = ["Continent","Total Impact","Avg Impact","Events"]
        ic = ic[ic["Continent"].notna() & (ic["Continent"] != "Unknown")]
        ic = ic.sort_values("Total Impact", ascending=False)
        fig = px.bar(ic, x="Continent", y="Total Impact", color="Total Impact",
                     color_continuous_scale="Reds")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(ic, use_container_width=True)

    with tab5:
        ia = fdf.groupby(fdf["alert"].fillna("none"))["sig"].agg(["mean","count"]).reset_index()
        ia.columns = ["Alert","Avg Impact","Events"]
        fig = px.bar(ia, x="Alert", y="Avg Impact", color="Alert",
                     color_discrete_map=COLOR_MAP)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(ia, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: GEOGRAPHIC MAP
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🗺 Geographic Map":
    st.title("🗺 Geographic Distribution")

    c1, c2 = st.columns(2)
    sample_size = c1.slider("Number of events to plot", 1000, 20000, 5000, 1000)
    color_by    = c2.selectbox("Color by", ["mag","depth_km","depth_category","mag_category"])

    plot_df = fdf.sample(min(sample_size, len(fdf)), random_state=42)

    fig = px.scatter_geo(
        plot_df,
        lat="latitude", lon="longitude",
        color=color_by,
        size=plot_df["mag"].clip(2.5, 9) ** 2 / 10,
        hover_name="place",
        hover_data={"mag": True, "depth_km": True, "time": True,
                    "latitude": False, "longitude": False},
        color_continuous_scale="Plasma" if color_by in ["mag","depth_km"] else None,
        projection="natural earth",
        title=f"Earthquake Epicenters (colored by {color_by})",
        opacity=0.6,
    )
    fig.update_geos(showcoastlines=True, coastlinecolor="Gray",
                    showland=True, landcolor="#1e2130",
                    showocean=True, oceancolor="#0d1b2a",
                    showframe=False)
    fig.update_layout(height=600, paper_bgcolor="#0d1b2a", geo_bgcolor="#0d1b2a")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 15 Countries by Event Count")
    cc = fdf["country"].value_counts().head(15).reset_index()
    cc.columns = ["Country","Events"]
    fig2 = px.bar(cc, x="Country", y="Events", color="Events",
                  color_continuous_scale="Oranges")
    fig2.update_xaxes(tickangle=30)
    fig2.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig2, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: QUALITY METRICS  (Q14–Q18)
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📊 Quality Metrics":
    st.title("📊 Event Type & Quality Metrics")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Q14 Review Status","Q15 Event Types",
        "Q17 RMS & Gap","Q18 High Coverage","Q27 Tsunami Mag Diff"])

    with tab1:
        sc = fdf["status"].value_counts().reset_index()
        sc.columns = ["Status","Count"]
        sc["Pct"] = (sc["Count"] / sc["Count"].sum() * 100).round(2)
        fig = px.pie(sc, names="Status", values="Count",
                     color_discrete_sequence=["#2ecc71","#e74c3c"])
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(sc, use_container_width=True)

    with tab2:
        tc = fdf["type"].value_counts().reset_index()
        tc.columns = ["Type","Count"]
        st.dataframe(tc, use_container_width=True)
        fig = px.bar(tc, x="Type", y="Count", color="Count",
                     color_continuous_scale="Teal")
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        rm = fdf.groupby("continent")[["rms","gap"]].mean().reset_index()
        rm.columns = ["Continent","Avg RMS","Avg Gap"]
        rm = rm[rm["Continent"].notna() & (rm["Continent"] != "Unknown")]
        fig = px.scatter(rm, x="Avg RMS", y="Avg Gap", text="Continent",
                         size=[20]*len(rm), color="Continent")
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(rm, use_container_width=True)

    with tab4:
        high_cov = fdf[fdf["nst"] > 50].nlargest(20, "nst")[
            ["id","place","country","time","mag","nst","gap"]].reset_index(drop=True)
        st.subheader("Top 20 Events by Station Coverage (nst > 50)")
        st.dataframe(high_cov, use_container_width=True)
        fig = px.histogram(fdf["nst"].dropna(), nbins=50,
                           labels={"value":"# Stations"},
                           title="Distribution of Station Count (nst)")
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        tm = fdf.groupby("tsunami").agg(avg_mag=("mag","mean"),
                                         avg_depth=("depth_km","mean"),
                                         count=("mag","count")).reset_index()
        tm["tsunami"] = tm["tsunami"].map({0:"No Tsunami",1:"Tsunami"})
        st.subheader("Avg Magnitude: Tsunami vs Non-Tsunami Events (Q27)")
        fig = px.bar(tm, x="tsunami", y="avg_mag", color="tsunami",
                     color_discrete_map={"No Tsunami":"#3498db","Tsunami":"#e74c3c"},
                     labels={"avg_mag":"Avg Magnitude","tsunami":"Event Type"})
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(tm, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: SEISMIC TRENDS  (Q21–Q26, Q28–Q30)
# ═════════════════════════════════════════════════════════════════════════════
elif page == "📈 Seismic Trends":
    st.title("📈 Seismic Pattern & Trends Analysis")
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "Q21 Top Mag Countries","Q23 YoY Growth","Q24 Active Regions",
        "Q25 Equator Depth","Q26 Shallow/Deep Ratio","Q28 Low Reliability","Q30 Deep Focus"])

    with tab1:
        top5c = fdf.groupby("country").agg(avg_mag=("mag","mean"), count=("mag","count")).reset_index()
        top5c = top5c[top5c["count"] >= 10].nlargest(5, "avg_mag")
        st.subheader("Top 5 Countries – Highest Avg Magnitude")
        fig = px.bar(top5c, x="country", y="avg_mag", color="avg_mag",
                     color_continuous_scale="Reds",
                     labels={"avg_mag":"Avg Magnitude","country":"Country"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top5c, use_container_width=True)

    with tab2:
        yc = fdf.groupby("year").size().reset_index(name="total")
        yc["prev"] = yc["total"].shift(1)
        yc["yoy_growth_pct"] = ((yc["total"] - yc["prev"]) / yc["prev"] * 100).round(2)
        st.subheader("Year-over-Year Earthquake Growth Rate (Q23)")
        fig = px.bar(yc.dropna(subset=["yoy_growth_pct"]),
                     x="year", y="yoy_growth_pct",
                     color="yoy_growth_pct",
                     color_continuous_scale="RdYlGn",
                     labels={"yoy_growth_pct":"YoY Growth (%)"})
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(yc, use_container_width=True)

    with tab3:
        act = fdf.groupby("country").agg(freq=("mag","count"), avg_mag=("mag","mean")).reset_index()
        act["activity_score"] = (act["freq"] * act["avg_mag"]).round(1)
        top3 = act.nlargest(3, "activity_score")
        st.subheader("3 Most Seismically Active Regions (Q24)")
        st.dataframe(top3, use_container_width=True)
        all15 = act.nlargest(15, "activity_score")
        fig = px.scatter(all15, x="freq", y="avg_mag", size="activity_score",
                         text="country", color="activity_score",
                         color_continuous_scale="Plasma",
                         labels={"freq":"Event Frequency","avg_mag":"Avg Magnitude"})
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        eq = fdf[(fdf["latitude"].between(-5, 5)) & fdf["country"].notna()]
        eqd = eq.groupby("country")["depth_km"].agg(["mean","count"]).reset_index()
        eqd.columns = ["Country","Avg Depth (km)","Events"]
        eqd = eqd.sort_values("Avg Depth (km)", ascending=False).head(15)
        st.subheader("Avg Depth within ±5° of Equator (Q25)")
        fig = px.bar(eqd, x="Country", y="Avg Depth (km)", color="Avg Depth (km)",
                     color_continuous_scale="Blues")
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        sd = fdf.groupby("country").apply(
            lambda g: pd.Series({
                "shallow": (g["depth_category"] == "Shallow").sum(),
                "deep":    (g["depth_category"] == "Deep").sum(),
            })
        ).reset_index()
        sd["ratio"] = (sd["shallow"] / sd["deep"].replace(0, np.nan)).round(2)
        sd = sd.dropna(subset=["ratio"]).nlargest(15, "ratio")
        st.subheader("Highest Shallow-to-Deep Earthquake Ratio (Q26)")
        fig = px.bar(sd, x="country", y="ratio", color="ratio",
                     color_continuous_scale="YlOrRd",
                     labels={"ratio":"Shallow/Deep Ratio","country":"Country"})
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(sd, use_container_width=True)

    with tab6:
        fdf_q = fdf.copy()
        fdf_q["unreliability"] = (fdf_q["gap"] * 0.5 + fdf_q["rms"] * 100).round(2)
        low_rel = fdf_q.nlargest(20, "unreliability")[
            ["id","place","time","mag","gap","rms","unreliability"]].reset_index(drop=True)
        st.subheader("Events with Lowest Data Reliability (Q28)")
        st.dataframe(low_rel, use_container_width=True)
        fig = px.scatter(fdf_q.sample(5000, random_state=42),
                         x="gap", y="rms", color="unreliability",
                         color_continuous_scale="Reds",
                         labels={"gap":"Azimuthal Gap (°)","rms":"RMS Residual"})
        st.plotly_chart(fig, use_container_width=True)

    with tab7:
        df_deep = fdf[fdf["depth_km"] > 300]
        dfc = df_deep.groupby(["country","continent"]).agg(
            count=("mag","count"), avg_mag=("mag","mean"), avg_depth=("depth_km","mean")
        ).reset_index().nlargest(15, "count")
        st.subheader("Top Regions – Deep-Focus Earthquakes >300 km (Q30)")
        fig = px.bar(dfc, x="country", y="count", color="avg_mag",
                     color_continuous_scale="Plasma",
                     labels={"count":"Deep Events","country":"Country"})
        fig.update_xaxes(tickangle=30)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(dfc, use_container_width=True)

# ═════════════════════════════════════════════════════════════════════════════
# PAGE: SQL QUERY VIEWER
# ═════════════════════════════════════════════════════════════════════════════
elif page == "🔍 SQL Query Viewer":
    st.title("🔍 SQL Query Viewer")

    if engine is None:
        st.warning("⚠️ No MySQL connection. Set DB_HOST, DB_USER, DB_PASS, DB_NAME environment variables.")
        st.markdown("Showing equivalent Pandas results instead.")
        st.stop()

    SQL_FILE = os.path.join(BASE_DIR, "sql", "analytical_queries.sql")
    raw_sql  = open(SQL_FILE).read()

    # Parse queries into named blocks
    queries = {}
    current_name = None
    buf = []
    for line in raw_sql.splitlines():
        m = re.match(r"--\s*(Q\d+)\.\s*(.+)", line)
        if m:
            if current_name and buf:
                queries[current_name] = "\n".join(buf).strip()
            current_name = f"{m.group(1)}. {m.group(2)}"
            buf = []
        elif current_name:
            if line.strip().startswith("USE ") or line.strip().startswith("--"):
                continue
            buf.append(line)
    if current_name and buf:
        queries[current_name] = "\n".join(buf).strip()

    selected = st.selectbox("Select a query to run", list(queries.keys()))
    query_sql = queries[selected]

    # Replace CURDATE() with static value for safety
    query_sql_run = query_sql.replace("CURDATE()", f"'{pd.Timestamp.today().date()}'")

    st.code(query_sql, language="sql")
    if st.button("▶ Run Query"):
        try:
            with engine.connect() as conn:
                result = pd.read_sql(text(query_sql_run), conn)
            st.success(f"Returned {len(result):,} rows")
            st.dataframe(result, use_container_width=True)
        except Exception as e:
            st.error(f"Query error: {e}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.caption("🌍 Global Seismic Trends | Data source: USGS Earthquake API | Built with Streamlit + Plotly")
