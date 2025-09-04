from pydantic import BaseModel, HttpUrl, field_validator
from typing import Optional, List
from datetime import datetime, timedelta, timezone

class CreateShortURLRequest(BaseModel):
    url: HttpUrl
    validity: Optional[int] = 30  # in minutes
    shortcode: Optional[str] = None

    @field_validator('validity')
    @classmethod
    def check_validity(cls, v):
        if v is not None and (v <= 0 or v > 60*24*30):
            raise ValueError("validity must be between 1 minute and 30 days")
        return v

    @field_validator('shortcode')
    @classmethod
    def check_shortcode(cls, v):
        if v is None:
            return v
        if not v.isalnum():
            raise ValueError("shortcode must be alphanumeric")
        if len(v) < 4 or len(v) > 32:
            raise ValueError("shortcode length must be between 4 and 32")
        return v

class CreateShortURLResponse(BaseModel):
    shortLink: str
    expiry: datetime

class ClickDetail(BaseModel):
    timestamp: datetime
    referrer: Optional[str] = None
    geo: Optional[str] = None

class StatsResponse(BaseModel):
    totalClicks: int
    originalUrl: str
    createdAt: datetime
    expiry: datetime
    clickDetails: List[ClickDetail]
