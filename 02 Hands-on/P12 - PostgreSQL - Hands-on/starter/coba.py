import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / "app"))

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Matkul

with Session(engine) as db:
    stmt = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    for m in db.scalars(stmt):
        print(f"{m.kode} - {m.nama} ({m.sks} SKS)")
