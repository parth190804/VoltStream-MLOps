import os
import sys

# Core Path Configuration
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
ml_pipeline_root = os.path.join(project_root, "ml-pipeline")

for path in [project_root, ml_pipeline_root]:
    if path not in sys.path:
        sys.path.insert(0, path)

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import time

from evaluation.compare_models import ModelEvaluator
from monitoring.drift_detector import DataDriftMonitor

st.set_page_config(
    page_title="Smart Grid Control Platform", 
    page_icon="⚡", 
    layout="wide"
)

# Intelligent Database Path Scanner
possible_db_paths = [
    os.path.join(project_root, "energy_db.db"),
    os.path.join(os.getcwd(), "energy_db.db"),
    "energy_db.db"
]

selected_db = possible_db_paths[0]
for db_p in possible_db_paths:
    if os.path.exists(db_p):
        selected_db = db_p
        break

engine = create_engine(f"sqlite:///{selected_db}")

# --- SIDEBAR CONTROL PANEL ---
st.sidebar.subheader("🔋 System Control Unit")
st.sidebar.success("🟢 Simulation Stream: ACTIVE")
st.sidebar.info("The background data stream updates this dashboard every 3 seconds automatically.")

# --- MAIN CONTENT AREA ---
st.title("⚡ Automated Smart Grid Telemetry Control Platform")
st.caption("Industrial MLOps Data Pipelines running automated production-level XGBoost inferences.")
st.markdown("---")

# --- LIVE METRIC SUMMARY STRIP ---
try:
    latest_df = pd.read_sql_query("SELECT * FROM energy_forecast_records ORDER BY id DESC LIMIT 1", engine)
    if not latest_df.empty:
        row = latest_df.iloc[0]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric(label="🎯 Active XGBoost Forecast", value=f"{row['predicted_consumption_mw']:,.2f} MW")
        col2.metric(label="🌡️ Ambient Temperature", value=f"{row['temperature_c']:.1f} °C")
        col3.metric(label="💧 Relative Humidity", value=f"{row['humidity_pct']:.1f} %")
        col4.metric(label="⏱️ Latency Speed", value=f"{row['inference_latency_ms']:.2f} ms")
except Exception:
    pass

st.markdown("---")

# --- THE LIVE INTERACTIVE TIMELINE CHART ---
st.subheader("📈 Dual-Model Comparative Analytics Timeline")

try:
    # 🔑 FIX: Request the baseline columns that definitely exist first
    df = pd.read_sql_query("SELECT * FROM energy_forecast_records ORDER BY id DESC LIMIT 30", engine)
    
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%m-%d %H:%M')
        df = df.sort_values(by="id")
        
        # 🔑 DYNAMIC COLUMN SAFEGUARD: If lag_1h isn't in the database table yet, calculate it dynamically or use a smart baseline
        if 'lag_1h' not in df.columns:
            df['lag_1h'] = df['predicted_consumption_mw'].shift(1).fillna(3500.0)
        
        df['Baseline_Linear_Model'] = df.apply(
            lambda r: ModelEvaluator.get_baseline_prediction(r['temperature_c'], r['humidity_pct'], r['lag_1h']), 
            axis=1
        )
        
        chart_data = df.rename(columns={"predicted_consumption_mw": "Production_XGBoost"})
        st.line_chart(data=chart_data, x="timestamp", y=["Production_XGBoost", "Baseline_Linear_Model"], use_container_width=True)
    else:
        st.warning("⚠️ Database connected, but the 'energy_forecast_records' table is empty.")
except Exception as e:
    st.error(f"❌ Database Query Error: {str(e)}")

# --- INDUSTRIAL SYSTEM MONITORING LAYER ---
st.markdown("---")
st.subheader("🩺 Production MLOps Monitoring Control Panel")

try:
    monitor = DataDriftMonitor(db_url=f"sqlite:///{selected_db}")
    drift_metrics = monitor.calculate_drift()
    status = drift_metrics["status"]
    
    if status == "HEALTHY":
        st.success(f"### System Status: {status}")
    else:
        st.warning(f"### System Status: {status}")
        
    st.write(f"**Diagnostic Telemetry Summary:** {drift_metrics['msg']}")
    
    m_col1, m_col2 = st.columns(2)
    m_col1.metric(label="Temperature Variance Coefficient", value=f"{drift_metrics['temp_drift']:.2f}", delta="Alert Threshold: >1.20")
    m_col2.metric(label="Humidity Variance Coefficient", value=f"{drift_metrics['humid_drift']:.2f}", delta="Alert Threshold: >1.20")

except Exception as e:
    st.error(f"Monitoring module error: {e}")

# Automated hot-refresh execution rate loop
time.sleep(3)
st.rerun()