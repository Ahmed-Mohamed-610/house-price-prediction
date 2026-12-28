from fastapi import APIRouter, Request, HTTPException
from app.schemas.metadata import ModelMetadata, NUMERIC_FIELDS, API_CATEGORIES
from app.schemas.prediction import HealthResponse, PredictionRequest, PredictionResponse
from app.services.preprocessing import request_to_dataframe
from app.services.inference import ModelService

router = APIRouter()


def ready_service(request: Request) -> ModelService:
    service = getattr(request.app.state, 'model_service', None)
    if service is None:
        raise HTTPException(503, 'Model unavailable. Re-run local training, then start the backend.')
    return service


@router.get('/health', response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    ready_service(request)
    return HealthResponse(status='ok')


@router.get('/metadata', response_model=ModelMetadata)
def metadata(request: Request) -> ModelMetadata:
    return ready_service(request).metadata


@router.post('/predict', response_model=PredictionResponse)
def predict(payload: PredictionRequest, request: Request) -> PredictionResponse:
    model = ready_service(request)
    meta = model.metadata
    lower, upper = meta.area_range_sqft
    for field in NUMERIC_FIELDS:
        lo, hi = meta.numeric_ranges[field]
        if not lo <= getattr(payload, field) <= hi:
            label = 'Area' if field == 'carpet_area_sqft' else field.replace('_', ' ').capitalize()
            raise HTTPException(422, f'{label} outside development-data range ({lo:g}–{hi:g}).')
    for field in API_CATEGORIES:
        value = getattr(payload, field)
        if value is not None and value not in meta.categories[field]:
            raise HTTPException(422, f'{field.capitalize()} is not supported by the active model.')
    warnings = ['Educational estimate only. Not a property valuation.']
    if meta.data_source == 'synthetic':
        warnings.append('Model trained on generated examples, not real market listings.')
    if payload.location not in model.known_locations or payload.location == 'other':
        if 'other' not in model.known_locations:
            raise HTTPException(422, 'Location is not supported by the active model.')
        warnings.append('Location mapped to the model’s broad other-location category.')
    try:
        value = model.predict(request_to_dataframe(payload, model.known_locations))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return PredictionResponse(
        predicted_price=value, model_name=meta.model_name, data_source=meta.data_source,
        area_range_sqft=[lower, upper], warnings=warnings,
        test_mae_inr=meta.test_metrics.mae_inr, test_rows=meta.test_rows,
        model_sha256=meta.model_sha256,
    )
