import logging

from fastapi import APIRouter, Request

from app.schemas.prediction import HealthResponse, PredictionRequest, PredictionResponse
from app.services.preprocessing import request_to_dataframe

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post("/predict", response_model=PredictionResponse)
async def predict(payload: PredictionRequest, request: Request) -> PredictionResponse:
    model_service = request.app.state.model_service
    df = request_to_dataframe(payload)
    predicted_price = model_service.predict(df)
    logger.info("Prediction: %.2f for location=%s area=%.0fsqft",
                predicted_price, payload.location, payload.carpet_area_sqft)
    return PredictionResponse(predicted_price=predicted_price)
