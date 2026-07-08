import os
import logging
import pandas as pd
import pickle
from xgboost import XGBRegressor
# Updated imports for modern Scikit-Learn versions
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

# Set up clean logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ml_training_pipeline")

TRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(TRAIN_DIR, "..", "data", "processed_energy_data.csv")
MODEL_OUTPUT_PATH = os.path.join(TRAIN_DIR, "energy_xgboost_model.pkl")

def train_forecasting_model():
    logger.info("Starting advanced machine learning training routine...")
    
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Processed feature matrix not found at {DATA_PATH}. Run preprocessing first.")
        
    # Load our engineered feature matrix
    df = pd.read_csv(DATA_PATH)
    
    # Split sequentially based on time to prevent data leakage
    df = df.sort_values(by="DATETIME").reset_index(drop=True)
    
    features = [
        'HOUR', 'DAY_OF_WEEK', 'MONTH', 'QUARTER', 'YEAR', 
        'IS_WEEKEND', 'IS_PEAK_HOUR', 'TEMPERATURE_C', 
        'HUMIDITY_PCT', 'IS_HOLIDAY', 'LAG_1H', 'LAG_2H', 'LAG_24H'
    ]
    target = 'CONSUMPTION_MW'
    
    # 80% Training data, 20% Testing data sequentially
    split_idx = int(len(df) * 0.8)
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]
    
    X_train, y_train = train_df[features], train_df[target]
    X_test, y_test = test_df[features], test_df[target]
    
    logger.info(f"Data split executed successfully. Training samples: {len(X_train)} | Evaluation samples: {len(X_test)}")
    
    # Initialize XGBoost Regressor
    model = XGBRegressor(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1 
    )
    
    logger.info("Fitting XGBoost regression trees to time-series parameters...")
    model.fit(X_train, y_train)
    
    # Calculate performance metrics using updated Scikit-Learn syntax
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    rmse = root_mean_squared_error(y_test, predictions) # <-- Native modern RMSE calculation
    r2 = r2_score(y_test, predictions)
    
    logger.info(f"--- Model Performance Evaluations ---")
    logger.info(f"Mean Absolute Error (MAE): {mae:.2f} MW")
    logger.info(f"Root Mean Squared Error (RMSE): {rmse:.2f} MW")
    logger.info(f"R-squared Score (Variance Explained): {r2*100:.2f}%")
    
    # Save the trained model binary artifact
    logger.info(f"Exporting model binary artifact to: {MODEL_OUTPUT_PATH}")
    with open(MODEL_OUTPUT_PATH, "wb") as f:
        pickle.dump(model, f)
        
    logger.info("Model Training cycle finalized with 100% compliance!")

if __name__ == "__main__":
    train_forecasting_model()