import numpy as np
import pandas as pd
from sqlalchemy import create_engine

class DataDriftMonitor:
    def __init__(self, baseline_csv_path="ml-pipeline/data/processed_energy_data.csv", db_url="sqlite:///./energy_db.db"):
        self.db_engine = create_engine(db_url)
        
        # Safe default baselines (Means and Expected Standard Deviations)
        self.expected_temp_mean = 25.0
        self.expected_temp_std = 6.0
        self.expected_humid_mean = 65.0
        self.expected_humid_std = 12.0

    def calculate_drift(self):
        try:
            live_df = pd.read_sql_query(
                "SELECT temperature_c, humidity_pct FROM energy_forecast_records ORDER BY id DESC LIMIT 30", 
                self.db_engine
            )
            
            if len(live_df) < 5:
                return {"status": "INITIALIZING", "temp_drift": 0.00, "humid_drift": 0.00, "msg": "Acquiring live data packets..."}
            
            # Extract live features
            live_temp_mean = live_df['temperature_c'].mean()
            live_humid_mean = live_df['humidity_pct'].mean()
            
            # Calculate variations safely (Absolute Z-Score deviation)
            temp_drift_score = abs(live_temp_mean - self.expected_temp_mean) / self.expected_temp_std
            humid_drift_score = abs(live_humid_mean - self.expected_humid_mean) / self.expected_humid_std
            
            # Handle Edge Cases where calculation returns empty
            if np.isnan(temp_drift_score): temp_drift_score = 0.0
            if np.isnan(humid_drift_score): humid_drift_score = 0.0
            
            if temp_drift_score > 1.2 or humid_drift_score > 1.2:
                return {
                    "status": "DRIFT DETECTED",
                    "temp_drift": round(temp_drift_score, 2),
                    "humid_drift": round(humid_drift_score, 2),
                    "msg": "⚠️ Data distribution anomaly: Current weather conditions breaking training baseline thresholds!"
                }
                
            return {
                "status": "HEALTHY",
                "temp_drift": round(temp_drift_score, 2),
                "humid_drift": round(humid_drift_score, 2),
                "msg": "🟢 Input values are stable. Models performing with maximum precision."
            }
            
        except Exception as e:
            return {"status": "ERROR", "temp_drift": 0.0, "humid_drift": 0.0, "msg": f"Offline: {str(e)}"}