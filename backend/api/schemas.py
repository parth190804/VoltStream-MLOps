from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class EnergyRecordBase(BaseModel):
    """Base structural metrics shared across requests and responses."""
    timestamp: datetime = Field(..., description="The date and hour of the recorded metrics")
    region: str = Field(default="PJM_Regional", description="The power grid regional identifier")
    temperature_c: float = Field(..., description="Hourly temperature in Celsius", geo=-50, le=60)
    humidity_pct: float = Field(..., description="Hourly relative humidity percentage", geo=0, le=100)
    is_holiday: bool = Field(default=False, description="Flag indicating if the date is a public holiday")

class PredictionRequest(BaseModel):
    """Validation schema for incoming live client smart-meter inference requests."""
    timestamp: datetime
    temperature_c: float = Field(..., geo=-50, le=60)
    humidity_pct: float = Field(..., geo=0, le=100)
    is_holiday: bool = False

class EnergyRecordCreate(EnergyRecordBase):
    """Schema used to explicitly insert or ingest ground-truth records into the database."""
    actual_consumption_mw: float = Field(..., description="The real recorded power usage in Megawatts", gt=0)

class EnergyRecordResponse(EnergyRecordBase):
    """The polished structured response returned back to your application clients or frontend dashboards."""
    id: int
    actual_consumption_mw: Optional[float] = None
    predicted_consumption_mw: Optional[float] = None
    model_version: Optional[str] = None
    inference_latency_ms: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True  # Enables seamless mapping from SQLAlchemy ORM models