from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

class MediaBase(BaseModel):
    filename: str
    media_type: str

class MediaCreate(MediaBase):
    pass

class Media(MediaBase):
    id: int
    file_path: str
    uploaded_at: datetime
    authenticity_score: int
    case_id: int

    class Config:
        from_attributes = True

class CaseBase(BaseModel):
    title: str
    description: Optional[str] = None

class CaseCreate(CaseBase):
    pass

class Case(CaseBase):
    id: int
    status: str
    created_at: datetime
    owner_id: int
    media_items: List[Media] = []

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    email: str
    full_name: Optional[str] = None
    role: str = "investigator"

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    cases: List[Case] = []

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
