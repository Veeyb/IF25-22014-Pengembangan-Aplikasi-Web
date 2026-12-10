import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks, diambil, onAmbil, disabled }) {
  return (
    <article className={styles.kartu}>
      <h3>{nama}</h3>
      <p>
        {kode} &middot; {sks} SKS
      </p>
      {onAmbil && (
        <button type="button" onClick={onAmbil} disabled={diambil || disabled}>
          {diambil ? "Sudah Diambil" : "Ambil"}
        </button>
      )}
    </article>
  );
}
