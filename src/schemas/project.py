from pydantic import BaseModel
from typing import Optional
import datetime


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

    model_config = {"str_strip_whitespace": True}


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

    model_config = {"str_strip_whitespace": True}


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    model_config = {"from_attributes": True}


class PaginatedProjectsResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[ProjectResponse]
