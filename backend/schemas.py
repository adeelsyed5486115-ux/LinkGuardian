
from pydantic import BaseModel, HttpUrl, Field


class URLRequest(BaseModel):
    url: HttpUrl


class PredictionResponse(BaseModel):
    url: str
    prediction: str
    confidence: float = Field(ge=0, le=1)
    risk_level: str
