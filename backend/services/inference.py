import os
import pickle
import time
import logging
import pandas as pd
from datetime import datetime

logger = logging.getLogger("energy_backend")

# Resolve absolute paths safely to look inside the ML pipeline directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "ml-pipeline", "training", "energy_xgboost_model.pkl"))

class EnergyInferenceService:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        """Loads the saved XGBoost binary into system memory safely."""
        try:
            logger.info(f"Attempting to load ML model artifact from: {MODEL_PATH}")
            with open(MODEL_PATH, "rb") as f:
                self.model = pickle.load(f)
            logger.info("XGBoost prediction engine loaded into memory successfully!")
        except Exception as e:
            logger.critical(f"Critical Failure: Could not load machine learning binary. Details: {str(e)}")
            self.model = None

    def predict_consumption(
        self, 
        timestamp: datetime, 
        temp_c: float, 
        humidity_pct: float, 
        is_holiday: bool,
        lag_1h: float,
        lag_2h: float,
        lag_24h: float
    ) -> tuple[float, float]:
        """Runs immediate inference on input factors and tracks operational speed."""
        if self.model is None:
            raise RuntimeError("Prediction request failed: Model artifact is uninitialized or missing.")

        start_time = time.time()

        # Reconstruct the feature structure matching our XGBoost training matrix exactly
        input_data = pd.DataFrame([{
            'HOUR': timestamp.hour,
            'DAY_OF_WEEK': timestamp.weekday(),
            'MONTH': timestamp.month,
            'QUARTER': (timestamp.month - 1) // 3 + 1,
            'YEAR': timestamp.year,
            'IS_WEEKEND': 1 if timestamp.weekday() in [5, 6] else 0,
            'IS_PEAK_HOUR': 1 if timestamp.hour in [8, 9, 10, 17, 18, 19, 20] else 0,
            'TEMPERATURE_C': temp_c,
            'HUMIDITY_PCT': humidity_pct,
            'IS_HOLIDAY': 1 if is_holiday else 0,
            'LAG_1H': lag_1h,
            'LAG_2H': lag_2h,
            'LAG_24H': lag_24h
        }])

        # Execute prediction
        predicted_mw = float(self.model.predict(input_data)[0])
        
        # Calculate localized latency in milliseconds
        latency_ms = (time.time() - start_time) * 1000
        
        return predicted_mw, latency_ms

# Initialize a single reusable instance across the API application loop (Singleton pattern)
inference_engine = EnergyInferenceService()