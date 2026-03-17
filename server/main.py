from fastapi import FastAPI, Depends, HTTPException, Response, Cookie
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import io
import asyncpg

from database import get_db
from auth import (
    create_access_token, create_refresh_token,
    get_current_user_id, get_user_id_from_refresh
)
from schemas import (
    UserRegister, UserLogin, TokenResponse,
    AnalysisInput, AnalysisResponse, ReferenceNorm
)
from expert import interpret
from config import settings
from excel import build_excel

app = FastAPI(title="OAK Interpreter API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mapping field name -> indicator code for DB columns
INDICATORS = [
    "wbc","rbc","hgb","hct","mcv","mch","mchc",
    "rdw_cv","rdw_sd","plt","mpv","pdw","pct",
    "neu","leu","mon","eos","bas"
]

CODE_MAP = {k: k.upper().replace("_", "_") for k in INDICATORS}
# rdw_cv -> RDW_CV, rdw_sd -> RDW_SD already correct via upper()


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.post("/auth/register", response_model=TokenResponse)
async def register(body: UserRegister, response: Response, db=Depends(get_db)):
    existing = await db.fetchrow("SELECT id FROM users WHERE email=$1", body.email)
    if existing:
        raise HTTPException(400, "Email already registered")
    row = await db.fetchrow(
        "INSERT INTO users(email, password) VALUES($1,$2) RETURNING id",
        body.email, body.password
    )
    user_id = row["id"]
    access = create_access_token(user_id)
    refresh = create_refresh_token(user_id)
    response.set_cookie(
        "refresh_token", refresh,
        httponly=True, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        samesite="lax"
    )
    return {"access_token": access}


@app.post("/auth/login", response_model=TokenResponse)
async def login(body: UserLogin, response: Response, db=Depends(get_db)):
    row = await db.fetchrow(
        "SELECT id, password FROM users WHERE email=$1", body.email
    )
    if not row or row["password"] != body.password:
        raise HTTPException(401, "Invalid credentials")
    user_id = row["id"]
    access = create_access_token(user_id)
    refresh = create_refresh_token(user_id)
    response.set_cookie(
        "refresh_token", refresh,
        httponly=True, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        samesite="lax"
    )
    return {"access_token": access}


@app.post("/auth/refresh", response_model=TokenResponse)
async def refresh_token(user_id: int = Depends(get_user_id_from_refresh)):
    access = create_access_token(user_id)
    return {"access_token": access}


@app.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"ok": True}


# ---------------------------------------------------------------------------
# Reference norms
# ---------------------------------------------------------------------------

@app.get("/norms", response_model=list[ReferenceNorm])
async def get_norms(db=Depends(get_db)):
    rows = await db.fetch("SELECT code, name, unit, min_value, max_value FROM reference_norms ORDER BY id")
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

@app.post("/analyses", response_model=AnalysisResponse)
async def create_analysis(
    body: AnalysisInput,
    user_id: int = Depends(get_current_user_id),
    db=Depends(get_db)
):
    # Load norms
    norms_rows = await db.fetch("SELECT code, min_value, max_value FROM reference_norms")
    norms = {r["code"]: r for r in norms_rows}

    # Evaluate each indicator
    values = body.model_dump()
    statuses = {}
    for field, val in values.items():
        if val is None:
            continue
        code = field.upper()
        norm = norms.get(code)
        if norm:
            if val < float(norm["min_value"]):
                statuses[code] = "below"
            elif val > float(norm["max_value"]):
                statuses[code] = "above"
            else:
                statuses[code] = "norm"

    conclusion = interpret(statuses)

    # Build INSERT
    cols = ["user_id", "conclusion"] + [f for f in INDICATORS if values.get(f) is not None]
    vals = [user_id, conclusion] + [values[f] for f in INDICATORS if values.get(f) is not None]
    placeholders = ", ".join(f"${i+1}" for i in range(len(vals)))
    col_names = ", ".join(cols)

    row = await db.fetchrow(
        f"INSERT INTO analyses({col_names}) VALUES({placeholders}) RETURNING *",
        *vals
    )
    return dict(row)


@app.get("/analyses", response_model=list[AnalysisResponse])
async def get_analyses(
    user_id: int = Depends(get_current_user_id),
    db=Depends(get_db)
):
    rows = await db.fetch(
        "SELECT * FROM analyses WHERE user_id=$1 ORDER BY created_at DESC",
        user_id
    )
    return [dict(r) for r in rows]


@app.delete("/analyses/{analysis_id}")
async def delete_analysis(
    analysis_id: int,
    user_id: int = Depends(get_current_user_id),
    db=Depends(get_db)
):
    await db.execute(
        "DELETE FROM analyses WHERE id=$1 AND user_id=$2",
        analysis_id, user_id
    )
    return {"ok": True}


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

@app.get("/analyses/export")
async def export_analyses(
    user_id: int = Depends(get_current_user_id),
    db=Depends(get_db)
):
    analyses_rows = await db.fetch(
        "SELECT * FROM analyses WHERE user_id=$1 ORDER BY created_at DESC",
        user_id
    )
    norms_rows = await db.fetch("SELECT * FROM reference_norms ORDER BY id")
    norms = {r["code"]: dict(r) for r in norms_rows}

    excel_bytes = build_excel([dict(r) for r in analyses_rows], norms)
    return StreamingResponse(
        io.BytesIO(excel_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=analyses.xlsx"}
    )
