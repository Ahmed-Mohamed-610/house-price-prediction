from typing import Optional

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    location: str = Field(..., description="Location/locality name, e.g. 'Whitefield, Bangalore'")
    carpet_area_sqft: float = Field(..., gt=0, description="Carpet area in square feet")
    floor_num: int = Field(..., ge=-1, description="Floor number (0 = ground, -1 = basement)")
    bathroom: int = Field(..., ge=0, description="Number of bathrooms")
    balcony: int = Field(0, ge=0, description="Number of balconies")
    car_parking: int = Field(0, ge=0, description="Number of car parking spots")
    furnishing: str = Field(..., description="'Furnished' | 'Semi-Furnished' | 'Unfurnished'")
    transaction: str = Field(..., description="'New Property' | 'Resale'")
    ownership: str = Field(..., description="'Freehold' | 'Leasehold' | 'Co-operative Society'")
    facing: Optional[str] = Field(None, description="e.g. 'East', 'North-West'")
    overlooking: Optional[str] = Field(None, description="e.g. 'Garden/Park', 'Main Road'")
    status: str = Field("Ready to Move", description="'Ready to Move' | 'Under Construction'")

    model_config = {
        "json_schema_extra": {
            "example": {
                "location": "Whitefield, Bangalore",
                "carpet_area_sqft": 1200,
                "floor_num": 4,
                "bathroom": 2,
                "balcony": 1,
                "car_parking": 1,
                "furnishing": "Furnished",
                "transaction": "Resale",
                "ownership": "Freehold",
                "facing": "East",
                "overlooking": "Garden/Park",
                "status": "Ready to Move",
            }
        }
    }


class PredictionResponse(BaseModel):
    predicted_price: float


class HealthResponse(BaseModel):
    status: str
