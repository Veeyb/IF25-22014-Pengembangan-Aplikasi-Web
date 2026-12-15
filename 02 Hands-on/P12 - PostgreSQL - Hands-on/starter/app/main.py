from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=1)
    nama: str = Field(..., min_length=1)
    sks: int = Field(..., ge=1, le=6)


@app.get("/matkul")
def daftar_matkul(
    sks: int | None = None,
    batas: int = 13,  # 5 + A (A = 8)
    db: Session = Depends(get_db),
):
    stmt = select(Matkul)
    if sks is not None:
        stmt = stmt.where(Matkul.sks == sks)
    stmt = stmt.limit(batas)
    return db.scalars(stmt).all()


@app.post("/matkul", status_code=201)
def tambah_matkul(payload: MatkulIn, db: Session = Depends(get_db)):
    sudah_ada = db.scalar(select(Matkul).where(Matkul.kode == payload.kode))
    if sudah_ada is not None:
        raise HTTPException(status_code=409, detail=f"Kode {payload.kode} sudah ada")
    item = Matkul(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
