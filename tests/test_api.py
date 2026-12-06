from fastapi.testclient import TestClient

from app import routes
from app.main import app

client = TestClient(app)

VALID_FORM = {
    "N_mg_kg": "90",
    "P_mg_kg": "40",
    "K_mg_kg": "50",
    "temperature_C": "25",
    "humidity_pct": "60",
    "pH": "6.5",
    "rainfall_mm_growing_season": "800",
    "soil_moisture_pct": "35",
    "organic_carbon_pct": "0.8",
    "electrical_conductivity_dS_m": "0.5",
    "soil_type": "Loam",
    "irrigation": "Drip",
    "season": "Kharif",
    "latitude": "19.820974",
    "longitude": "77.387695",
    "location": "",
}


def test_home_page_opens():
    response = client.get("/")
    assert response.status_code == 200
    assert "Smart Crop Suitability" in response.text


def test_valid_form_shows_recommendation(monkeypatch):
    # Use a predictable result to test the page and API route.
    monkeypatch.setattr(
        routes,
        "recommend_crops",
        lambda inputs: [{"crop": "chili", "score": 0.871}],
    )

    response = client.post("/predict", data=VALID_FORM)

    assert response.status_code == 200
    assert "Chili" in response.text
    assert "87.1%" in response.text


def test_out_of_range_input_returns_error():
    invalid_form = VALID_FORM.copy()
    invalid_form["temperature_C"] = "100"

    response = client.post("/predict", data=invalid_form)

    assert response.status_code == 400
    assert "temperature_C must be between 8 and 42" in response.text