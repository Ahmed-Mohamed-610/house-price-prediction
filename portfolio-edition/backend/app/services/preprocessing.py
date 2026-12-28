import numpy as np
import pandas as pd
from app.schemas.prediction import PredictionRequest

def request_to_dataframe(payload:PredictionRequest,known_locations:set[str])->pd.DataFrame:
    '''Exactly match the re-trained pipeline's feature names; missing values use np.nan.'''
    row={
        'carpet_area_sqft':payload.carpet_area_sqft,'floor_num':payload.floor_num,
        'bathroom':payload.bathroom,'balcony':payload.balcony,'car_parking':payload.car_parking,
        'location_grouped':payload.location if payload.location in known_locations else 'other',
        'Furnishing':payload.furnishing,'Transaction':payload.transaction,'Ownership':payload.ownership,
        'facing':payload.facing if payload.facing is not None else np.nan,
        'overlooking':payload.overlooking if payload.overlooking is not None else np.nan,
        'Status':payload.status,
    }
    return pd.DataFrame([row])
