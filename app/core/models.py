from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class Policy(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    content: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)

class Gap(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    risk: str
    reason: str
    suggested_policy_title: str
    suggested_controls: str  # JSON list as string
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Quiz(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    gaps_ref: str   # JSON
    items_json: str # JSON

class QuizResult(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    quiz_id: int
    username: str
    score: int
    detail_json: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
