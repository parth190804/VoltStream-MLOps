# ⚡ VoltStream-MLOps: Smart Grid Telemetry Forecasting Platform

An automated, end-to-end MLOps pipeline and telemetry dashboard for real-time Smart Grid energy consumption forecasting. The system deploys a high-performance XGBoost Regressor microservice via FastAPI, streams live environmental simulation feeds, persists historical data using SQLite, and implements a localized statistical monitoring layer to actively detect and flag data drift.

## 🏗️ System Architecture
The platform is built following decoupled microservice patterns across three distinct layers:
* **Inference Service (Backend):** A FastAPI microservice driving real-time matrix operations via an optimized XGBoost engine.
* **Telemetry Dashboard (Frontend):** A Streamlit layout engine showcasing live system performance indicators and dual-model tracking.
* **Simulation Loop (Scripts):** An automated data generator streaming real-time environmental vectors (temperature, humidity) to simulate industrial power grid loads.

## 📂 Repository Layout
```text
capstone-project/
├── .github/workflows/   # Automated CI/CD execution templates
├── backend/             # FastAPI inference services & prediction endpoints
├── frontend/            # Streamlit dashboard interface scripts
├── infrastructure/      # Terraform & Kubernetes orchestration blueprints
├── ml-pipeline/         # Model training, hyperparameter tuning & evaluation
├── monitoring/          # Alerting thresholds & system health configurations
├── scripts/             # Accelerated smart grid data simulation engines
└── tests/               # Automated unit and pipeline validation scripts
