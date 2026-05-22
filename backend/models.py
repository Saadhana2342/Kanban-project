from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BoardCreate(BaseModel):
    name: str

class BoardResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "todo"
    board_id: int

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

class TaskMove(BaseModel):
    status: str

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    board_id: int
    created_at: datetime