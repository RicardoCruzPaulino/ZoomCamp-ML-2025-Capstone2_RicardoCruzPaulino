"""
Test module for the Forex Volatility Prediction API (predict.py)

This module contains unit and integration tests for the FastAPI prediction service.

Model expects 9 features: [Open, High, Low, Close, Log_Return, Volatility_lag_1, Log_Return_lag_1, Range, OHLC_Average]
"""

import pytest
import numpy as np
import json
import asyncio
from fastapi.testclient import TestClient
from predict import app, load_model

# Create a test client
client = TestClient(app)

# Fixtures
@pytest.fixture(scope="module", autouse=True)
def setup_model():
    """Setup: Load model before running tests"""
    # Load model synchronously using asyncio
    asyncio.run(load_model())
    yield

class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check_returns_200(self):
        """Test that health check returns 200 status code"""
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_check_response_structure(self):
        """Test health check response has correct structure"""
        response = client.get("/health")
        data = response.json()
        assert "status" in data
        assert "model_loaded" in data
        assert data["status"] == "healthy"
    
    def test_health_check_model_loaded(self):
        """Test that model is properly loaded"""
        response = client.get("/health")
        data = response.json()
        assert data["model_loaded"] is True

class TestRootEndpoint:
    """Test root endpoint"""
    
    def test_root_returns_200(self):
        """Test that root endpoint returns 200 status code"""
        response = client.get("/")
        assert response.status_code == 200
    
    def test_root_response_structure(self):
        """Test root response has correct structure"""
        response = client.get("/")
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
        assert "predict" in data["endpoints"]
        assert "health" in data["endpoints"]

class TestPredictEndpoint:
    """Test prediction endpoint"""
    
    def test_predict_single_sample(self):
        """Test prediction with a single sample"""
        # 9 features: [Open, High, Low, Close, Log_Return, Volatility_lag_1, Log_Return_lag_1, Range, OHLC_Average]
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert "message" in data
        assert len(data["predictions"]) == 1
        assert isinstance(data["predictions"][0], (int, float))
    
    def test_predict_multiple_samples(self):
        """Test prediction with multiple samples"""
        input_data = {
            "data": [
                [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75],
                [0.4, 1.1, 0.7, 0.25, 0.04, 0.15, 1.4, 0.35, 0.70],
                [0.6, 1.3, 0.9, 0.35, 0.06, 0.25, 1.6, 0.45, 0.80]
            ]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data["predictions"]) == 3
        assert all(isinstance(p, (int, float)) for p in data["predictions"])
    
    def test_predict_response_message(self):
        """Test that response message is correct"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        data = response.json()
        assert "Successfully predicted volatility for 1 sample(s)" in data["message"]
    
    def test_predict_invalid_input_shape_1d(self):
        """Test prediction with invalid 1D input"""
        input_data = {
            "data": [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]
        }
        response = client.post("/predict", json=input_data)
        # Pydantic returns 422 for invalid input shape
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data
    
    def test_predict_empty_data(self):
        """Test prediction with empty data"""
        input_data = {"data": []}
        response = client.post("/predict", json=input_data)
        # Empty array is caught as invalid shape
        assert response.status_code == 400
    
    def test_predict_response_model(self):
        """Test that response follows PredictionResponse model"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
        data = response.json()
        # Verify required fields
        assert isinstance(data["predictions"], list)
        assert isinstance(data["message"], str)

class TestBatchPredictEndpoint:
    """Test batch prediction endpoint"""
    
    def test_batch_predict_returns_200(self):
        """Test batch predict endpoint returns 200 status code"""
        input_data = {
            "data": [
                [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75],
                [0.4, 1.1, 0.7, 0.25, 0.04, 0.15, 1.4, 0.35, 0.70]
            ]
        }
        response = client.post("/batch-predict", json=input_data)
        assert response.status_code == 200
    
    def test_batch_predict_same_as_predict(self):
        """Test that batch-predict produces same results as predict"""
        input_data = {
            "data": [
                [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75],
                [0.4, 1.1, 0.7, 0.25, 0.04, 0.15, 1.4, 0.35, 0.70]
            ]
        }
        response_predict = client.post("/predict", json=input_data)
        response_batch = client.post("/batch-predict", json=input_data)
        
        assert response_predict.json() == response_batch.json()

class TestInputValidation:
    """Test input validation"""
    
    def test_missing_data_field(self):
        """Test that missing data field returns error"""
        input_data = {}
        response = client.post("/predict", json=input_data)
        assert response.status_code == 422  # Unprocessable Entity
    
    def test_invalid_json(self):
        """Test that invalid JSON returns error"""
        response = client.post("/predict", content="invalid json", headers={"Content-Type": "application/json"})
        assert response.status_code != 200
    
    def test_non_numeric_data(self):
        """Test that non-numeric data returns error"""
        input_data = {
            "data": [["a", "b", "c", "d", "e", "f", "g", "h", "i"]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 422

class TestPredictionValues:
    """Test prediction value properties"""
    
    def test_predictions_are_numeric(self):
        """Test that predictions are numeric values"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        data = response.json()
        for pred in data["predictions"]:
            assert isinstance(pred, (int, float))
            assert not np.isnan(pred)  # Check for NaN values
            assert not np.isinf(pred)  # Check for infinity values
    
    def test_predictions_reasonable_range(self):
        """Test that predictions are in reasonable range (positive volatility)"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        data = response.json()
        # Volatility should typically be positive
        for pred in data["predictions"]:
            assert pred >= 0, "Volatility should be non-negative"
    
    def test_consistent_predictions(self):
        """Test that same input produces same output (deterministic)"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response1 = client.post("/predict", json=input_data)
        response2 = client.post("/predict", json=input_data)
        
        data1 = response1.json()
        data2 = response2.json()
        
        # Predictions should be identical
        assert np.allclose(data1["predictions"], data2["predictions"])

class TestErrorHandling:
    """Test error handling"""
    
    def test_wrong_http_method(self):
        """Test that wrong HTTP method returns appropriate error"""
        response = client.get("/predict")
        assert response.status_code == 405  # Method Not Allowed
    
    def test_nonexistent_endpoint(self):
        """Test that nonexistent endpoint returns 404"""
        response = client.get("/nonexistent")
        assert response.status_code == 404

class TestAPIDocumentation:
    """Test API documentation endpoints"""
    
    def test_docs_endpoint_exists(self):
        """Test that Swagger docs endpoint is available"""
        response = client.get("/docs")
        assert response.status_code == 200
    
    def test_redoc_endpoint_exists(self):
        """Test that ReDoc endpoint is available"""
        response = client.get("/redoc")
        assert response.status_code == 200
    
    def test_openapi_schema_exists(self):
        """Test that OpenAPI schema is available"""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema

class TestLargeInputs:
    """Test with large inputs"""
    
    def test_large_batch_prediction(self):
        """Test prediction with large batch"""
        # Create 100 samples with 9 features each
        large_data = np.random.uniform(-1, 1, (100, 9)).tolist()
        input_data = {"data": large_data}
        print ("Testing large batch prediction with 100 samples.")  
        print("************************************************")
        with open("large_data.json", "w") as f:
            f.write( input_data.__str__() )
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
        data = response.json()
        assert len(data["predictions"]) == 100
    
    def test_many_features(self):
        """Test with 9 features (expected by model)"""
        input_data = {
            "data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200

class TestEdgeCases:
    """Test edge cases"""
    
    def test_all_zeros(self):
        """Test prediction with all zeros"""
        input_data = {
            "data": [[0, 0, 0, 0, 0, 0, 0, 0, 0]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
    
    def test_all_ones(self):
        """Test prediction with all ones"""
        input_data = {
            "data": [[1, 1, 1, 1, 1, 1, 1, 1, 1]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
    
    def test_negative_values(self):
        """Test prediction with negative values"""
        input_data = {
            "data": [[-0.5, -1.2, -0.8, -0.3, -0.05, -0.2, -1.5, -0.4, -0.75]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
    
    def test_very_large_values(self):
        """Test prediction with very large values"""
        input_data = {
            "data": [[1000, 2000, 1500, 500, 100, 300, 2500, 1000, 1500]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200
    
    def test_very_small_values(self):
        """Test prediction with very small values"""
        input_data = {
            "data": [[0.0001, 0.0002, 0.00015, 0.00005, 0.000001, 0.00003, 0.00025, 0.0001, 0.00015]]
        }
        response = client.post("/predict", json=input_data)
        assert response.status_code == 200

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
