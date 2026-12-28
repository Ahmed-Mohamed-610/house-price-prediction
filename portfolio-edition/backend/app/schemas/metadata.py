"""Versioned interface between the offline trainer and inference service."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.schemas.prediction import PredictionRequest

NUMERIC_FIELDS = ('carpet_area_sqft', 'floor_num', 'bathroom', 'balcony', 'car_parking')
CATEGORICAL_FIELDS = ('location_grouped', 'Furnishing', 'Transaction', 'Ownership', 'facing', 'overlooking', 'Status')
API_CATEGORIES = {
    'furnishing': 'Furnishing', 'transaction': 'Transaction', 'ownership': 'Ownership',
    'facing': 'facing', 'overlooking': 'overlooking', 'status': 'Status',
}


class Metrics(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra='forbid')
    mae_inr: float = Field(ge=0)
    rmse_inr: float = Field(ge=0)
    r2: float


class ModelMetadata(BaseModel):
    """Public aggregate evidence, supported inputs and reproducibility identifiers."""
    model_config = ConfigDict(allow_inf_nan=False, extra='forbid')
    schema_version: Literal[1]
    data_source: Literal['synthetic', 'real']
    model_name: str = Field(min_length=1)
    raw_rows: int = Field(gt=0)
    usable_rows: int = Field(gt=0)
    train_rows: int = Field(gt=0)
    validation_rows: int = Field(gt=0)
    test_rows: int = Field(gt=0)
    validation_scores: dict[str, Metrics]
    test_metrics: Metrics
    test_median_baseline: Metrics
    area_range_sqft: tuple[float, float]
    numeric_ranges: dict[str, tuple[float, float]]
    locations: list[str]
    categories: dict[str, list[str]]
    model_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    source_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    sklearn_version: str
    selection_metric: str
    evaluation_limit: str

    @model_validator(mode='after')
    def consistent(self):
        if self.usable_rows != self.train_rows + self.validation_rows + self.test_rows or self.raw_rows < self.usable_rows:
            raise ValueError('Inconsistent data partitions')
        if self.model_name not in self.validation_scores:
            raise ValueError('Selected model missing from validation evidence')
        if self.model_name != min(self.validation_scores, key=lambda n: self.validation_scores[n].mae_inr):
            raise ValueError('Selected model does not minimize validation MAE')
        if set(self.numeric_ranges) != set(NUMERIC_FIELDS):
            raise ValueError('Missing numeric feature bounds')
        if any(lo > hi for lo, hi in self.numeric_ranges.values()) or self.numeric_ranges['carpet_area_sqft'] != self.area_range_sqft:
            raise ValueError('Inconsistent feature bounds')
        if not self.locations or len(set(self.locations)) != len(self.locations):
            raise ValueError('Duplicate or empty location catalog')
        if set(self.categories) != set(API_CATEGORIES):
            raise ValueError('Incomplete categorical feature catalog')
        # Ensure the public form can submit at least one accepted option per required field.
        for field in ('furnishing', 'transaction', 'ownership', 'status'):
            allowed = PredictionRequest.model_json_schema()['properties'][field]['enum']
            if not set(allowed).intersection(self.categories[field]):
                raise ValueError(f'No supported options for {field}')
        return self
