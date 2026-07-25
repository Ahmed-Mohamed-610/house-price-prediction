from fastapi.testclient import TestClient

from app.main import app

VALID_PAYLOAD = {
    "location": "Whitefield, Bangalore",
    "carpet_area_sqft": 1200,
    "floor_num": 4,
    "bathroom": 2,
    "balcony": 1,
    "car_parking": 1,
    "furnishing": "Furnished",
    "transaction": "Resale",
    "ownership": "Freehold",
    "facing": "East",
    "overlooking": "Garden/Park",
    "status": "Ready to Move",
}


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_happy_path():
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert "predicted_price" in body
    assert isinstance(body["predicted_price"], float)
    assert body["predicted_price"] > 0


def test_predict_invalid_input_returns_422():
    invalid_payload = dict(VALID_PAYLOAD)
    invalid_payload["carpet_area_sqft"] = -100  # must be > 0
    with TestClient(app) as client:
        response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422


def test_predict_missing_required_field_returns_422():
    invalid_payload = dict(VALID_PAYLOAD)
    del invalid_payload["location"]
    with TestClient(app) as client:
        response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422
