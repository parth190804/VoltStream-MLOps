from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.database.connection import get_db
from backend.models.energy_data import EnergyForecastRecord
from backend.api import schemas
from backend.services.inference import inference_engine  # <-- Added Inference Import

router = APIRouter(
    prefix="/energy",
    tags=["Grid Energy Operations"]
)

@router.post("/forecast", response_model=schemas.EnergyRecordResponse)
def generate_live_grid_forecast(
    request_in: schemas.PredictionRequest, 
    lag_1h: float, 
    lag_2h: float, 
    lag_24h: float, 
    db: Session = Depends(get_db)
):
    """
    Exposes real-time model inference over REST API endpoints.
    Processes factors dynamically, saves the prediction metrics, and returns structural responses.
    """
    try:
        # Run inference through our optimized XGBoost engine
        predicted_mw, latency_ms = inference_engine.predict_consumption(
            timestamp=request_in.timestamp,
            temp_c=request_in.temperature_c,
            humidity_pct=request_in.humidity_pct,
            is_holiday=request_in.is_holiday,
            lag_1h=lag_1h,
            lag_2h=lag_2h,
            lag_24h=lag_24h
        )
        
        # Save the operational record directly to PostgreSQL for drifting audits
        db_record = EnergyForecastRecord(
            timestamp=request_in.timestamp,
            region="PJM_Regional",
            actual_consumption_mw=None, # Will be filled in later during validation updates
            predicted_consumption_mw=predicted_mw,
            temperature_c=request_in.temperature_c,
            humidity_pct=request_in.humidity_pct,
            is_holiday=request_in.is_holiday,
            model_version="XGB_V1.0",
            inference_latency_ms=latency_ms
        )
        
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        return db_record

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference execution failure: {str(e)}"
        )

@router.post("/ingest", response_model=schemas.EnergyRecordResponse, status_code=status.HTTP_201_CREATED)
def ingest_historical_record(record_in: schemas.EnergyRecordCreate, db: Session = Depends(get_db)):
    """Ingests official validation measurements or historical tracking rows."""
    existing_record = db.query(EnergyForecastRecord).filter(
        EnergyForecastRecord.timestamp == record_in.timestamp,
        EnergyForecastRecord.region == record_in.region
    ).first()
    
    if existing_record:
        raise HTTPException(
            status_code=400, 
            detail=f"A metric record for region '{record_in.region}' at timestamp {record_in.timestamp} already exists."
        )
        
    db_record = EnergyForecastRecord(
        timestamp=record_in.timestamp,
        region=record_in.region,
        actual_consumption_mw=record_in.actual_consumption_mw,
        temperature_c=record_in.temperature_c,
        humidity_pct=record_in.humidity_pct,
        is_holiday=record_in.is_holiday,
        model_version="GROUND_TRUTH"
    )
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@router.get("/history", response_model=List[schemas.EnergyRecordResponse])
def get_historical_metrics(limit: int = 100, db: Session = Depends(get_db)):
    """Retrieves the latest processed metrics rows from the database."""
    records = db.query(EnergyForecastRecord).order_by(EnergyForecastRecord.timestamp.desc()).limit(limit).all()
    return records