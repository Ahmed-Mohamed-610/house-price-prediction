import json
from pathlib import Path

import pandas as pd

from app.schemas.prediction import PredictionRequest

# Locations the model was actually trained on (exported from the notebook).
# Anything not in this set is mapped to "other", exactly like in training.
_LOCATIONS_PATH = Path(__file__).resolve().parent.parent.parent / "models" / "locations.json"
try:
    with open(_LOCATIONS_PATH) as f:
        _KNOWN_LOCATIONS = set(json.load(f))
except FileNotFoundError:
    _KNOWN_LOCATIONS = set()


def request_to_dataframe(payload: PredictionRequest) -> pd.DataFrame:
    """Build a one-row DataFrame with EXACTLY the column names used in training.
    The exported pipeline handles imputation/scaling/one-hot-encoding internally,
    so no manual encoding is needed here.
    """
    location_grouped = payload.location if payload.location in _KNOWN_LOCATIONS else "other"

    row = {
        "carpet_area_sqft": payload.carpet_area_sqft,
        "floor_num": payload.floor_num,
        "bathroom": payload.bathroom,
        "balcony": payload.balcony,
        "car_parking": payload.car_parking,
        "location_grouped": location_grouped,
        "Furnishing": payload.furnishing,
        "Transaction": payload.transaction,
        "Ownership": payload.ownership,
        "facing": payload.facing,
        "overlooking": payload.overlooking,
        "Status": payload.status,
    }
    return pd.DataFrame([row])
