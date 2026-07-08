from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func
from backend.database.connection import Base

class EnergyForecastRecord(Base):
    __tablename__ = "energy_forecast_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, nullable=False)
    region = Column(String, nullable=False)
    actual_consumption_mw = Column(Float, nullable=True)
    predicted_consumption_mw = Column(Float, nullable=False)
    temperature_c = Column(Float, nullable=False)
    humidity_pct = Column(Float, nullable=False)
    is_holiday = Column(Integer, default=0)
    model_version = Column(String, nullable=False)
    inference_latency_ms = Column(Float, nullable=True)
    
    # 🔑 Add this missing line to satisfy the API validation rules!
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)