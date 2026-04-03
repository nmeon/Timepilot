from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SessionCreate(BaseModel):
    project_id: int
    description: str | None = None


class SessionStop(BaseModel):
    ended_at: datetime | None = None


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    description: str | None
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None
