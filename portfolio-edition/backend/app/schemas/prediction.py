from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

Furnishing=Literal['Furnished','Semi-Furnished','Unfurnished']
Transaction=Literal['New Property','Resale']
Ownership=Literal['Freehold','Leasehold','Co-operative Society']
Status=Literal['Ready to Move','Under Construction']
Facing=Literal['East','West','North','South','North-East','North-West','South-East','South-West']
Overlooking=Literal['Garden/Park','Main Road','Pool','Not Available']

class PredictionRequest(BaseModel):
    model_config=ConfigDict(extra='forbid', str_strip_whitespace=True, allow_inf_nan=False)
    location: str=Field(min_length=1,max_length=120)
    carpet_area_sqft: float=Field(gt=0,le=100000,strict=True)
    floor_num: int=Field(ge=-1,le=200,strict=True)
    bathroom: int=Field(ge=0,le=30,strict=True)
    balcony: int=Field(default=0,ge=0,le=30,strict=True)
    car_parking: int=Field(default=0,ge=0,le=30,strict=True)
    furnishing: Furnishing
    transaction: Transaction
    ownership: Ownership
    facing: Facing | None=None
    overlooking: Overlooking | None=None
    status: Status='Ready to Move'

class PredictionResponse(BaseModel):
    predicted_price: float
    currency: Literal['INR']='INR'
    model_name: str
    data_source: str
    area_range_sqft: list[float]
    warnings: list[str]
    test_mae_inr: float
    test_rows: int
    model_sha256: str

class HealthResponse(BaseModel):
    status: str
