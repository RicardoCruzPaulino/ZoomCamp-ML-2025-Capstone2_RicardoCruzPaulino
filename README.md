# Forex Volatility Prediction Service

**ZoomCamp ML 2025 - Capstone Project 2**

A machine learning-powered REST API service for predicting EUR/USD forex market volatility using deep neural networks and FastAPI.

---

## 📋 Table of Contents

- [Project Description](#project-description)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Running the Project](#running-the-project)
- [API Endpoints](#api-endpoints)
- [Project Structure](#project-structure)
- [Development](#development)
- [Deployment](#deployment)
- [Testing](#testing)

---

## 📊 Project Description

### Overview

The **Forex Volatility Prediction Service** is a machine learning model deployed as a production-ready REST API. It predicts EUR/USD foreign exchange market volatility using historical forex data and deep learning techniques.

### Problem Statement

Forex traders and financial institutions need accurate volatility predictions to:
- Optimize trading strategies
- Manage risk exposure
- Price derivatives accurately
- Plan hedging strategies

This service provides real-time volatility predictions based on current market conditions.

### Dataset

- **Source**: Kaggle Foreign Exchange Rates Dataset (2020-2025)
- **Currency Pair**: EUR/USD
- **Features**: 
  - Open, High, Low, Close prices
  - Log Returns and Volatility (lagged)
  - Price Range
  - OHLC Average
- **Target**: Volatility prediction (next period)

### Model

- **Type**: Deep Neural Network (TensorFlow/Keras)
- **Architecture**: 
  - Input Layer: 9 features
  - Hidden Layer 1: 64 neurons (ReLU)
  - Hidden Layer 2: 32 neurons (ReLU)
  - Hidden Layer 3: 16 neurons (ReLU)
  - Output Layer: 1 neuron (Linear)
- **Performance**:
  - R² Score: 0.7513 (75.13% variance explained)
  - MSE: 0.000001
  - MAE: Good generalization on test data

---

## ✨ Features

✅ **Machine Learning**
- Pre-trained TensorFlow/Keras model
- StandardScaler normalization
- 9 input features for accurate predictions

✅ **REST API**
- FastAPI framework with async support
- Pydantic validation for requests/responses
- Auto-generated Swagger UI documentation
- Health check endpoint

✅ **Containerization**
- Production-ready Docker image
- Multi-stage build optimization
- Docker Compose support
- Non-root security model

✅ **Testing**
- Comprehensive pytest suite (31 tests)
- 100% endpoint coverage
- Integration testing with TestClient
- Input validation testing

✅ **Deployment Ready**
- AWS (ECS, App Runner) instructions
- Azure (ACI, Container Apps, AKS) instructions
- Google Cloud (Cloud Run, GKE) instructions
- Cloud deployment guide included

---

## 🏗️ Architecture

```
┌─────────────────┐
│   Client        │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│   FastAPI Service           │
│  - GET /                    │
│  - GET /health              │
│  - POST /predict            │
│  - POST /batch-predict      │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   TensorFlow/Keras Model    │
│   forex_volatility_model    │
│   (Pre-trained NN)          │
└─────────────────────────────┘
```

### Data Flow

```
Input Features (9)
    ↓
StandardScaler Normalization
    ↓
Neural Network Inference
    ↓
Volatility Prediction
    ↓
JSON Response
```

---

## 📋 Prerequisites

### System Requirements
- Python 3.12+
- Docker (for containerized deployment)
- 2GB RAM minimum
- 500MB disk space

### Python Dependencies
See [Pipfile](Pipfile) for complete list:
- **Core ML**: tensorflow, keras, scikit-learn, numpy, pandas
- **API**: fastapi, uvicorn, pydantic
- **Testing**: pytest, httpx
- **Data**: kagglehub

### Optional Tools
- `pipenv` - for virtual environment management
- `docker` & `docker-compose` - for containerization
- Cloud CLIs for deployment (aws-cli, azure-cli, gcloud)

---

## 🚀 Quick Start

### Option 1: Direct Python (Fastest)

```bash
# 1. Clone repository
git clone https://github.com/RicardoCruzPaulino/ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino.git
cd ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
python -m uvicorn predict:app --reload --host 0.0.0.0 --port 8000

# 4. Test the API
curl http://localhost:8000/docs
```

### Option 2: Using Pipenv (Recommended)

```bash
# 1. Clone repository
git clone https://github.com/RicardoCruzPaulino/ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino.git
cd ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino

# 2. Create virtual environment and install dependencies
pipenv install --dev

# 3. Activate environment
pipenv shell

# 4. Run the server
python -m uvicorn predict:app --reload --host 0.0.0.0 --port 8000
```

### Option 3: Docker (Production-Ready)

```bash
# 1. Clone repository
git clone https://github.com/RicardoCruzPaulino/ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino.git
cd ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino

# 2. Build image
docker build -t forex-predictor:latest .

# 3. Run container
docker run -p 8000:8000 forex-predictor:latest

# 4. Test the API
curl http://localhost:8000/health
```

---

## 🏃 Running the Project

### Training the Model

To retrain the model with new data:

```bash
# Install dependencies
pip install -r requirements.txt

# Run training script
python train.py
```

**Output:**
- Saves trained model to `forex_volatility_model.keras`
- Prints performance metrics (R², MSE, MAE)
- Trains on EUR/USD data from 2020-2025

### Running the API Server

```bash
# Start development server
python -m uvicorn predict:app --reload --host 0.0.0.0 --port 8000

# Start production server
python -m uvicorn predict:app --host 0.0.0.0 --port 8000 --workers 4
```

**Server runs at:** http://localhost:8000

### Running Tests

```bash
# Run all tests
pytest test_predict.py -v

# Run with coverage
pytest test_predict.py --cov=predict

# Run specific test class
pytest test_predict.py::TestPredictEndpoint -v
```

**Expected Output:** 31 tests passed, ~5 seconds

### Using Docker Compose

```bash
# Start service
docker-compose up -d

# View logs
docker-compose logs -f

# Stop service
docker-compose down
```

---

## 🔌 API Endpoints

### 1. Root Endpoint

```http
GET /
```

**Response:**
```json
{
  "message": "Forex Volatility Prediction API",
  "endpoints": {
    "predict": "/predict",
    "health": "/health",
    "docs": "/docs"
  }
}
```

### 2. Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

### 3. Single Prediction

```http
POST /predict
Content-Type: application/json

{
  "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
}
```

**Response:**
```json
{
  "predictions": [0.005069966893643141],
  "message": "Successfully predicted volatility for 1 sample(s)"
}
```

### 4. Batch Prediction

```http
POST /batch-predict
Content-Type: application/json

{
  "data": [
    [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75],
    [0.6, 1.3, 0.9, 0.4, 0.06, 0.3, 1.6, 0.5, 0.85]
  ]
}
```

**Response:**
```json
{
  "predictions": [0.005069966893643141, 0.004881520289927721],
  "message": "Successfully predicted volatility for 2 sample(s)"
}
```

### Input Features

| Index | Feature | Description |
|-------|---------|-------------|
| 0 | Open | Opening price |
| 1 | High | Highest price of the period |
| 2 | Low | Lowest price of the period |
| 3 | Close | Closing price |
| 4 | Log_Return | Logarithmic return |
| 5 | Volatility_lag_1 | Previous period volatility |
| 6 | Log_Return_lag_1 | Previous period log return |
| 7 | Range | High - Low |
| 8 | OHLC_Average | Average of OHLC |

### API Documentation

Interactive Swagger UI available at: **http://localhost:8000/docs**

---

## 📂 Project Structure

```
.
├── README.md                          # This file
├── train.py                           # Model training script
├── predict.py                         # FastAPI application
├── test_predict.py                    # Test suite
├── forex_volatility_model.keras       # Pre-trained model
├── forex_data_2020-2025.csv           # Training data
├── Dockerfile                         # Container configuration
├── docker-compose.yml                 # Compose orchestration
├── .dockerignore                      # Docker ignore file
├── Pipfile                            # Pipenv dependencies
├── requirements.txt                   # pip dependencies
├── CLOUD_DEPLOYMENT_GUIDE.md          # Cloud deployment instructions
├── DOCKER_SETUP.md                    # Docker setup guide
├── PIPENV_SETUP.md                    # Pipenv setup guide
└── INDEX.md                           # Project file index
```

---

## 👨‍💻 Development

### Project Setup for Development

```bash
# Clone and navigate
git clone <repo-url>
cd ZoomCamp-ML-2025-Capstone2_RicardoCruzPaulino

# Create virtual environment with pipenv
pipenv install --dev

# Activate environment
pipenv shell

# Install pre-commit hooks (optional)
pip install pre-commit
pre-commit install
```

### Code Quality

```bash
# Format code with black
black *.py

# Lint with flake8
flake8 *.py

# Type checking with mypy
mypy predict.py train.py

# Run all checks
black *.py && flake8 *.py && mypy *.py
```

### Adding New Features

1. Create feature branch: `git checkout -b feature/your-feature`
2. Make changes and test: `pytest test_predict.py -v`
3. Format and lint: `black *.py && flake8 *.py`
4. Commit and push: `git push origin feature/your-feature`
5. Create Pull Request

---

## 🚀 Deployment

### Docker Deployment

```bash
# Build image
docker build -t forex-predictor:latest .

# Run container
docker run -d -p 8000:8000 --name forex-api forex-predictor:latest

# View logs
docker logs -f forex-api

# Stop container
docker stop forex-api
```

### Cloud Deployment

See [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md) for:
- **AWS**: ECS, App Runner, Lambda
- **Azure**: Container Instances, Container Apps, AKS
- **GCP**: Cloud Run, GKE, Compute Engine

Quick deployment commands:

**AWS:**
```bash
aws ecs create-service --cluster forex-cluster --service-name forex-service ...
```

**Azure:**
```bash
az containerapp create --name forex-predictor --resource-group ... 
```

**GCP:**
```bash
gcloud run deploy forex-predictor --image gcr.io/project/forex-predictor:latest
```

---

## ✅ Testing

### Test Suite Overview

```
test_predict.py (12KB, 31 tests)
├── TestHealthEndpoint (3 tests)
├── TestRootEndpoint (2 tests)
├── TestPredictEndpoint (6 tests)
├── TestBatchPredictEndpoint (2 tests)
├── TestInputValidation (3 tests)
├── TestPredictionValues (3 tests)
├── TestErrorHandling (2 tests)
├── TestAPIDocumentation (3 tests)
├── TestLargeInputs (2 tests)
└── TestEdgeCases (5 tests)
```

### Run Tests

```bash
# Run all tests with verbose output
pytest test_predict.py -v

# Run specific test class
pytest test_predict.py::TestPredictEndpoint -v

# Run with coverage report
pytest test_predict.py --cov=predict --cov-report=html

# Run tests and show print statements
pytest test_predict.py -s -v
```

### Test Results

```
======================== 31 passed in 5.23s ========================
```

---

## 🔧 Configuration

### Environment Variables

```bash
# Model path (default: forex_volatility_model.keras)
MODEL_PATH=path/to/model.keras

# Server host (default: 0.0.0.0)
HOST=0.0.0.0

# Server port (default: 8000)
PORT=8000

# Python settings
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
```

### Model Configuration

Edit `train.py` to modify:
- Neural network architecture
- Training parameters (epochs, batch size, learning rate)
- Train/validation/test split ratio
- Feature scaling method

---

## 📊 Performance Metrics

### Model Performance

| Metric | Value |
|--------|-------|
| **R² Score** | 0.7513 |
| **Mean Squared Error** | 0.000001 |
| **Mean Absolute Error** | ~0.0008 |
| **Training Time** | ~30 seconds |
| **Model Size** | ~150KB |

### API Performance

| Metric | Value |
|--------|-------|
| **Response Time (Single)** | ~50ms |
| **Response Time (Batch 100)** | ~200ms |
| **Throughput** | ~500 predictions/sec |
| **Concurrent Connections** | Unlimited (Uvicorn) |

---

## 🐛 Troubleshooting

### Model Not Loading

```
Error: Model 'forex_volatility_model.keras' not found
```

**Solution:**
```bash
# Retrain the model
python train.py

# Verify file exists
ls -la forex_volatility_model.keras
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
python -m uvicorn predict:app --port 8001
```

### Docker Build Fails

```bash
# Clean Docker cache
docker system prune -a

# Rebuild image
docker build --no-cache -t forex-predictor:latest .
```

### Tests Failing

```bash
# Verify model is trained
python train.py

# Run tests with verbose output
pytest test_predict.py -v -s

# Check model file permissions
chmod 644 forex_volatility_model.keras
```

---

## 📚 Additional Resources

### Documentation Files
- [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md) - Cloud deployment instructions
- [DOCKER_SETUP.md](DOCKER_SETUP.md) - Docker setup and best practices
- [PIPENV_SETUP.md](PIPENV_SETUP.md) - Pipenv configuration guide
- [INDEX.md](INDEX.md) - Project file index

### External Links
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [TensorFlow/Keras Guide](https://www.tensorflow.org/)
- [Docker Documentation](https://docs.docker.com/)
- [Pipenv Documentation](https://pipenv.pypa.io/)

---

## 📄 License

This project is part of the ZoomCamp ML 2025 Capstone course.

---

## 👤 Author

**Ricardo Cruz Paulino**

---

## 📞 Support

For issues or questions:
1. Check [Troubleshooting](#troubleshooting) section
2. Review documentation files
3. Check API logs: `docker logs forex-api`
4. Run tests: `pytest test_predict.py -v`

---

**Last Updated**: January 21, 2026  
**Status**: Production Ready  
**Version**: 1.0
