import json
import logging
import math
from pathlib import Path
import joblib
import pandas as pd

logger=logging.getLogger(__name__)

class ModelService:
    '''Load the locally trained artifact once. Never load a user-supplied pickle.'''
    def __init__(self, model_path:str):
        path=Path(model_path)
        logger.info('Loading local model artifact: %s',path.name)
        self.metadata=json.loads(path.with_name('metadata.json').read_text())
        self.known_locations=set(json.loads(path.with_name('locations.json').read_text()))
        self.model=joblib.load(path)

    def predict(self, df:pd.DataFrame)->float:
        prediction=float(self.model.predict(df)[0])
        if not math.isfinite(prediction) or prediction<=0:
            raise ValueError('No valid positive prediction for these inputs. Try a more typical property.')
        return round(prediction,2)
