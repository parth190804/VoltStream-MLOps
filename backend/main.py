import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from backend.database.connection import engine, Base
from backend.api.routes import router as energy_router  # <-- Added Import

# Set up clean professional logging configurations
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("energy_backend")

# Initialize database tables on startup if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Automated Energy Consumption Forecasting System",
    description="Production-grade API for predicting smart grid loads, monitoring drift, and tracking latency.",
    version="1.0.0"
)

# Enable CORS for frontend dashboard connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register endpoints into the application routing loop
app.include_router(energy_router)  # <-- Added Router Registration

# Custom Performance Monitoring Middleware
@app.middleware("http")
async def log_performance_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    
    logger.info(f"Path: {request.url.path} | Latency: {process_time:.2f}ms | Status: {response.status_code}")
    response.headers["X-Inference-Latency-MS"] = f"{process_time:.2f}"
    return response

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "Energy Consumption Forecasting API",
        "version": "1.0.0"
    }