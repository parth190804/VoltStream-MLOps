# 📚 Smart Grid MLOps Platform System Documentation

## System Topology
This project acts as an automated time-series telemetry processing loop:
1. **`backend/`**: FastAPI engine hosting production-grade XGBoost microservice endpoints.
2. **`frontend/`**: Streamlit control panel tracking real-time data drift metrics and dual-model baseline evaluations.
3. **`ml-pipeline/`**: Training data parsing, lifecycle scheduling, and tracking scripts.
4. **`infrastructure/`**: Deployment configurations for Docker container boundaries.