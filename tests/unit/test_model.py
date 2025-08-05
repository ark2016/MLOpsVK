import pytest
from fastapi.testclient import TestClient
from src.dz5.model_service import app, PredictRequest, Item

@pytest.fixture
def client():
    return TestClient(app)

def test_model_initialization(client):
    """Test that FastAPI app initializes correctly"""
    response = client.get("/")
    assert response.status_code == 200
    assert "Zero-Shot Model Service" in response.json()["title"]

def test_model_prediction(client):
    """Test model prediction endpoint"""
    test_data = {"items": [{"text": "Качественный увлажняющий крем для лица"}]}
    response = client.post("/predict/", json=test_data)
    assert response.status_code == 200
    assert "predictions" in response.json()

def test_model_metadata(client):
    """Test model metadata endpoint"""
    response = client.get("/metadata/")
    assert response.status_code == 200
    assert "model_name" in response.json()
