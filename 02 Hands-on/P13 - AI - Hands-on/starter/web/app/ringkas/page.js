"use client";

import { useRef, useState } from "react";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [galat, setGalat] = useState(null);
  const [hasil, setHasil] = useState(null);
  const abortRef = useRef(null);

  async function handleRingkas(e) {
    e.preventDefault();
    setGalat(null);
    setMemuat(true);
    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const res = await fetch("http://127.0.0.1:8000/ringkas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: controller.signal,
      });
      if (res.status === 502) {
        throw new Error("Layanan AI sedang bermasalah (502). Silakan coba lagi.");
      }
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Gagal meringkas (status ${res.status})`);
      }
      const data = await res.json();
      setHasil({ kategori: data.kategori, poinText: data.poin.join("\n") });
    } catch (err) {
      if (err.name === "AbortError") {
        setGalat("Permintaan dibatalkan oleh pengguna.");
      } else {
        setGalat(err.message);
      }
    } finally {
      setMemuat(false);
      abortRef.current = null;
    }
  }

  function handleBatal() {
    abortRef.current?.abort();
  }

  return (
    <main>
      <h1>Ringkas pengumuman</h1>
      <form onSubmit={handleRingkas}>
        <textarea
          rows={6}
          cols={60}
          placeholder="Tempel teks pengumuman (minimal 50 karakter)..."
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          disabled={memuat}
        />
        <div>
          <button type="submit" disabled={memuat}>
            {memuat ? "Meringkas..." : "Ringkas"}
          </button>
          {memuat && (
            <button type="button" onClick={handleBatal}>
              Batalkan
            </button>
          )}
        </div>
      </form>

      {memuat && <p>Sedang memproses ringkasan... (perkiraan waktu: 3–5 detik)</p>}
      {galat && <p role="alert">{galat}</p>}

      {hasil && (
        <section>
          <h2>Hasil Ringkasan (Dibuat AI)</h2>
          <label>
            Kategori:
            <input
              type="text"
              value={hasil.kategori}
              onChange={(e) => setHasil({ ...hasil, kategori: e.target.value })}
            />
          </label>
          <br />
          <label>
            Poin-poin (bisa diedit):
            <br />
            <textarea
              rows={4}
              cols={60}
              value={hasil.poinText}
              onChange={(e) => setHasil({ ...hasil, poinText: e.target.value })}
            />
          </label>
        </section>
      )}
    </main>
  );
}
