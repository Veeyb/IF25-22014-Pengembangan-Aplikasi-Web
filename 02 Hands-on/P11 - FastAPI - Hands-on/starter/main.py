from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=1)
    nama: str = Field(..., min_length=1)
    sks: int = Field(..., ge=1, le=6)


def _cari_matkul(kode: str) -> tuple[int, dict]:
    """Cari indeks dan item mata kuliah berdasarkan kode, atau lempar 404."""
    for idx, item in enumerate(DATA):
        if item["kode"] == kode:
            return idx, item
    raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul")
def daftar_matkul(sks: int | None = None, batas: int = 13):  # 5 + A (A = 8)
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    _, item = _cari_matkul(kode)
    return item


@app.post("/matkul", status_code=201)
def tambah_matkul(payload: MatkulIn):
    if any(m["kode"] == payload.kode for m in DATA):
        raise HTTPException(status_code=409, detail=f"Kode {payload.kode} sudah ada")
    item = payload.model_dump()
    DATA.append(item)
    return item


@app.put("/matkul/{kode}")
def ubah_matkul(kode: str, payload: MatkulIn):
    idx, _ = _cari_matkul(kode)
    item = payload.model_dump()
    DATA[idx] = item
    return item


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    idx, _ = _cari_matkul(kode)
    DATA.pop(idx)
    return None
