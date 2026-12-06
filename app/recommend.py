from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "crop_model.joblib"

NUMERIC_FEATURES = [
    "N_mg_kg",
    "P_mg_kg",
    "K_mg_kg",
    "temperature_C",
    "humidity_pct",
    "pH",
    "rainfall_mm_growing_season",
    "soil_moisture_pct",
    "organic_carbon_pct",
    "electrical_conductivity_dS_m",
]

CATEGORICAL_FEATURES = [
    "soil_type",
    "irrigation",
    "season",
]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Initial display filter; this is not a validated agricultural suitability threshold.
MIN_SCORE = 0.10
MAX_RECOMMENDATIONS = 3


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Crop model not found. Please run the training notebook "
            "in the notebooks folder first."
        )

    return joblib.load(MODEL_PATH)


def recommend_crops(values):
    row = {}

    for feature in NUMERIC_FEATURES:
        value = values.get(feature)

        if value is None or value == "":
            raise ValueError(f"Please provide {feature}.")

        try:
            row[feature] = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{feature} must be a valid number.")

    for feature in CATEGORICAL_FEATURES:
        value = values.get(feature)

        if value is None or value == "":
            raise ValueError(f"Please provide {feature}.")

        row[feature] = str(value).strip().title()

    frame = pd.DataFrame([row], columns=FEATURES)
    model = load_model()
    probabilities = model.predict_proba(frame)[0]

    ranked = sorted(
        zip(model.classes_, probabilities),
        key=lambda item: item[1],
        reverse=True,
    )

    suitable = [
        {
            "crop": str(crop),
            "score": float(score),
        }
        for crop, score in ranked
        if score >= MIN_SCORE
    ][:MAX_RECOMMENDATIONS]

    return suitable