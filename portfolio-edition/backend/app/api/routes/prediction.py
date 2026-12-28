from fastapi import APIRouter, Request, HTTPException
from app.schemas.prediction import HealthResponse, PredictionRequest, PredictionResponse
from app.services.preprocessing import request_to_dataframe

router=APIRouter()

@router.get('/health', response_model=HealthResponse)
def health(request:Request)->HealthResponse:
    if not getattr(request.app.state,'model_service',None): raise HTTPException(503,'Model unavailable')
    return HealthResponse(status='ok')

@router.get('/metadata')
def metadata(request:Request)->dict:
    return request.app.state.model_service.metadata

@router.post('/predict',response_model=PredictionResponse)
def predict(payload:PredictionRequest,request:Request)->PredictionResponse:
    model=request.app.state.model_service
    meta=model.metadata
    lower,upper=meta['area_range_sqft']
    if not lower<=payload.carpet_area_sqft<=upper:
        raise HTTPException(422,f'Area outside training range ({lower:.0f}–{upper:.0f} sqft).')
    warnings=['Educational estimate only. Not a property valuation.']
    if meta['data_source']=='synthetic': warnings.append('Model trained on generated examples, not real market listings.')
    if payload.location not in model.known_locations or payload.location=='other': warnings.append('Location mapped to the model’s broad other-location category.')
    try: value=model.predict(request_to_dataframe(payload,model.known_locations))
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    return PredictionResponse(predicted_price=value,model_name=meta['model_name'],data_source=meta['data_source'],area_range_sqft=[lower,upper],warnings=warnings)
