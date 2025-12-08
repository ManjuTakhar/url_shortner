from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime


class URLShortenRequest(BaseModel):
    url: HttpUrl


class URLShortenResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class URLInfoResponse(BaseModel):
    short_code: str
    original_url: str
    clicks: int
    created_at: datetime

    class Config:
        from_attributes = True

