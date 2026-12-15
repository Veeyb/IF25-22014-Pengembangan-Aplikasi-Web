import os
from typing import Literal
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

app = FastAPI(title="API Ringkas")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])


class TeksIn(BaseModel):
    teks: str = Field(..., min_length=50, max_length=4800)  # 4000 + 100A (A = 8)


class Ringkasan(BaseModel):
    poin: list[str] = Field(..., min_length=1, max_length=3)
    kategori: Literal["akademik", "beasiswa", "lomba", "lainnya"]


SISTEM_PROMPT = (
    "Ringkas pengumuman berikut menjadi JSON valid dengan format: "
    '{"poin": ["poin 1", "poin 2"], "kategori": "akademik|beasiswa|lomba|lainnya"}. '
    "Maksimal 3 poin singkat. Jawab hanya dengan JSON."
)


async def tanya_llm(sistem: str, isi: str) -> Ringkasan:
    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    body = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": isi},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            res = await client.post(f"{LLM_BASE_URL}/chat/completions", headers=headers, json=body)
            res.raise_for_status()
        konten = res.json()["choices"][0]["message"]["content"]
        return Ringkasan.model_validate_json(konten)
    except (httpx.HTTPError, KeyError, IndexError, ValidationError) as err:
        raise HTTPException(status_code=502, detail=f"Gagal memproses respons LLM: {err}")


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(payload: TeksIn):
    if MODE == "tiruan":
        return Ringkasan(
            poin=[
                "Pendaftaran kegiatan dibuka sesuai jadwal pada pengumuman.",
                "Mahasiswa diharapkan melengkapi berkas sebelum batas waktu.",
            ],
            kategori="akademik",
        )
    return await tanya_llm(SISTEM_PROMPT, payload.teks)
