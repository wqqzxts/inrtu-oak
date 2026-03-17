from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str

class AnalysisInput(BaseModel):
    wbc: Optional[float] = None
    rbc: Optional[float] = None
    hgb: Optional[float] = None
    hct: Optional[float] = None
    mcv: Optional[float] = None
    mch: Optional[float] = None
    mchc: Optional[float] = None
    rdw_cv: Optional[float] = None
    rdw_sd: Optional[float] = None
    plt: Optional[float] = None
    mpv: Optional[float] = None
    pdw: Optional[float] = None
    pct: Optional[float] = None
    neu: Optional[float] = None
    leu: Optional[float] = None
    mon: Optional[float] = None
    eos: Optional[float] = None
    bas: Optional[float] = None

class AnalysisResponse(BaseModel):
    id: int
    created_at: datetime
    conclusion: str
    wbc: Optional[float] = None
    rbc: Optional[float] = None
    hgb: Optional[float] = None
    hct: Optional[float] = None
    mcv: Optional[float] = None
    mch: Optional[float] = None
    mchc: Optional[float] = None
    rdw_cv: Optional[float] = None
    rdw_sd: Optional[float] = None
    plt: Optional[float] = None
    mpv: Optional[float] = None
    pdw: Optional[float] = None
    pct: Optional[float] = None
    neu: Optional[float] = None
    leu: Optional[float] = None
    mon: Optional[float] = None
    eos: Optional[float] = None
    bas: Optional[float] = None

class ReferenceNorm(BaseModel):
    code: str
    name: str
    unit: str
    min_value: float
    max_value: float
