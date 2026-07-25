import logging

import joblib
import pandas as pd

logger = logging.getLogger(__name__)


class ModelService:
    """Loads the trained pipeline once and exposes a predict() method.
    Instantiated once in the FastAPI lifespan, not on every request.
    """

    def __init__(self, model_path: str):
        logger.info("Loading model from %s", model_path)
        self.model = joblib.load(model_path)
        logger.info("Model loaded successfully")

    def predict(self, df: pd.DataFrame) -> float:
        prediction = self.model.predict(df)[0]
        return float(prediction)
