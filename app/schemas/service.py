from datetime import datetime

from pydantic import (
    BaseModel, ConfigDict, Field, HttpUrl,
)


class ServiceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    url: HttpUrl


class ServiceResponse(BaseModel):
    id: int
    name: str
    url: str
    status: str
    consecutive_failures: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
