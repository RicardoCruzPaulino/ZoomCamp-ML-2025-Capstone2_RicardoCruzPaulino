import tensorflow as tf
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import os

# Initialize FastAPI app
app = FastAPI(
    title="Forex Volatility Prediction API",
    description="API for predicting forex volatility using Neural Network",
    version="1.0.0"
)

# Global variables for model and scaler
loaded_model = None
scaler = None

# Load model on startup
@app.on_event("startup")
async def load_model():
    global loaded_model
    model_path = 'forex_volatility_model.keras'
    
    try:
        loaded_model = tf.keras.models.load_model(model_path)
        print(f"Model '{model_path}' loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}")
        loaded_model = None

# Pydantic model for input validation
class PredictionInput(BaseModel):
    """Input data for volatility prediction"""
    data: List[List[float]]
    
    class Config:
        schema_extra = {
            "example": {
                "data": [
                    [0.5, 1.2, 0.8, 0.3, 0.2, 1.5],
                    [0.4, 1.1, 0.7, 0.25, 0.15, 1.4]
                ]
            }
        }

class PredictionResponse(BaseModel):
    """Response model for predictions"""
    predictions: List[float]
    message: str

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Forex Volatility Prediction API",
        "endpoints": {
            "predict": "/predict",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if loaded_model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )
    return {
        "status": "healthy",
        "model_loaded": loaded_model is not None
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(input_data: PredictionInput):
    """
    Make predictions on new data.
    
    Input data should be preprocessed and scaled to match training data format.
    Expected 9 features: [Open, High, Low, Close, Log_Return, Volatility_lag_1, Log_Return_lag_1, Range, OHLC_Average]
    
    Args:
        input_data: PredictionInput containing list of feature arrays
        
    Returns:
        PredictionResponse with predictions and status message
    """
    if loaded_model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Cannot make predictions."
        )
    
    try:
        # Convert input to numpy array
        data_array = np.array(input_data.data)
        
        # Validate input shape
        if data_array.ndim != 2:
            raise HTTPException(
                status_code=400,
                detail="Input data must be a 2D array (samples, features)"
            )
        
        # Make predictions
        predictions = loaded_model.predict(data_array, verbose=0)
        pred_list = predictions.flatten().tolist()
        
        return PredictionResponse(
            predictions=pred_list,
            message=f"Successfully predicted volatility for {len(pred_list)} sample(s)"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error during prediction: {str(e)}"
        )

@app.post("/batch-predict", response_model=PredictionResponse)
async def batch_predict(input_data: PredictionInput):
    """
    Batch prediction endpoint for multiple samples.
    
    Args:
        input_data: PredictionInput containing list of feature arrays
        
    Returns:
        PredictionResponse with all predictions
    """
    return await predict(input_data)

if __name__ == "__main__":
    import uvicorn
    
    # Run the API server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )