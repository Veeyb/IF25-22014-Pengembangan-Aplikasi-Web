"use client";

import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";

const BATAS_SKS = 29; // 20 + B (B = 9)
const BATAS_KARTU = 5; // 3 + (A mod 3) = 3 + (8 mod 3) = 5

export default function Beranda() {
  const [matkul, setMatkul] = useState([]);
  const [diambil, setDiambil] = useState([]);
  const [memuat, setMemuat] = useState(true);
  const [gagal, setGagal] = useState(null);

  useEffect(() => {
    fetch("/matkul.json")
      .then((res) => {
        if (!res.ok) throw new Error(`Gagal memuat data (${res.status})`);
        return res.json();
      })
      .then((data) => setMatkul(data))
      .catch((err) => setGagal(err.message))
      .finally(() => setMemuat(false));
  }, []);

  const totalSks = matkul
    .filter((m) => diambil.includes(m.kode))
    .reduce((acc, m) => acc + m.sks, 0);

  function handleAmbil(item) {
    if (diambil.includes(item.kode)) return;
    if (totalSks + item.sks > BATAS_SKS) return;
    setDiambil((prev) => [...prev, item.kode]);
  }

  return (
    <main>
      <h1>Mata kuliah</h1>
      <p>
        Total SKS diambil: <strong>{totalSks}</strong> / {BATAS_SKS} SKS
      </p>

      {memuat && <p>Memuat daftar mata kuliah...</p>}
      {gagal && <p role="alert">Terjadi kesalahan: {gagal}</p>}

      {!memuat &&
        !gagal &&
        matkul.slice(0, BATAS_KARTU).map((m) => (
          <KartuMatkul
            key={m.kode}
            kode={m.kode}
            nama={m.nama}
            sks={m.sks}
            diambil={diambil.includes(m.kode)}
            disabled={totalSks + m.sks > BATAS_SKS}
            onAmbil={() => handleAmbil(m)}
          />
        ))}
    </main>
  );
}
