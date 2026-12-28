import hashlib
import json
import logging
import math
from pathlib import Path
import joblib
import pandas as pd
import sklearn

from app.schemas.metadata import API_CATEGORIES, CATEGORICAL_FIELDS, NUMERIC_FIELDS, ModelMetadata

logger = logging.getLogger(__name__)


class ModelService:
    """Load a locally trained artifact once; never load a user-supplied pickle.

    The digest detects accidental mixing of training runs. It is not a trust
    boundary: train from known data in this repository; never accept unknown pickles.
    """
    def __init__(self, model_path: str):
        path = Path(model_path)
        logger.info('Loading locally trained model artifact: %s', path.name)
        try:
            self.metadata = ModelMetadata.model_validate_json(path.with_name('metadata.json').read_text(encoding='utf-8'))
            if self.metadata.sklearn_version != sklearn.__version__:
                raise ValueError('scikit-learn version mismatch')
            if hashlib.sha256(path.read_bytes()).hexdigest() != self.metadata.model_sha256:
                raise ValueError('Model and metadata fingerprint mismatch')
            self.known_locations = set(self.metadata.locations)
            if json.loads(path.with_name('locations.json').read_text(encoding='utf-8')) != self.metadata.locations:
                raise ValueError('Location catalog does not match metadata')
            self.model = joblib.load(path)
            if list(self.model.feature_names_in_) != list(NUMERIC_FIELDS + CATEGORICAL_FIELDS):
                raise ValueError('Unexpected model feature schema')
            encoder = self.model.named_steps['prep'].named_transformers_['cat'].named_steps['encoder']
            learned = {name: sorted(map(str, choices)) for name, choices in zip(CATEGORICAL_FIELDS, encoder.categories_)}
            if learned['location_grouped'] != self.metadata.locations:
                raise ValueError('Location catalog does not match fitted encoder')
            if any(learned[feature] != self.metadata.categories[name] for name, feature in API_CATEGORIES.items()):
                raise ValueError('Category catalog does not match fitted encoder')
        except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
            raise RuntimeError('Model bundle unavailable or inconsistent. Re-run the documented local training step.') from exc

    def predict(self, df: pd.DataFrame) -> float:
        prediction = float(self.model.predict(df)[0])
        if not math.isfinite(prediction) or prediction <= 0:
            raise ValueError('No valid positive prediction for these inputs. Try a more typical property.')
        return round(prediction, 2)
