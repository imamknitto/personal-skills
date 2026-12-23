# Output Format (UI map & flow per feature — for Frontend)

Prinsip: output utama adalah **pemetaan UI dan alur per fitur** agar logika UI di web sesuai aplikasi lama. Fokus pada apa yang dilihat pengguna: kontrol, kondisi tampil/aktif, alur langkah, validasi + pesan, navigasi. Tidak ada Lampiran A, tidak ada cakupan sinyal, tidak ada daftar komponen, SQL, nama handler, atau bukti `path:line` di dokumen.

Konvensi:
- Bahasa Indonesia; caption/label tombol, pesan pengguna, dan teks layar ditulis verbatim dalam backtick.
- Jangan menulis nama komponen (`cbkategori`, `Panel7`), nama event/handler (`Button1Click`), sintaks Pascal, nama tabel, atau tipe Delphi di dokumen. Pakai bahasa pengguna ("tombol `'Insert'`", "field Nama Kain", "daftar harga").
- Jangan menulis kode React. Jangan memperbaiki perilaku; catat keanehan sebagai Temuan.
- Tidak wajib memakai ID. Bila perlu merujuk, cukup pakai judul alur/section.
- Tidak menyalin kredensial; tulis `[REDACTED]`.
- Ringkas: satu fakta satu baris/bullet; tidak perlu kolom Status/Bukti.
- Nama file dokumen = nama objek di `.dfm` (`object fmaster_satuan_history:`), bukan nama unit — nama unit dan objek sering berbeda (`ufmaster_satuan_jual_history.dfm` berisi `fmaster_satuan_history`). `formmap.py status` wajib menunjukkan semua form berdokumen sebelum batch ditutup.
- Catat dua judul bila berbeda: `Caption` form dan judul panel/header di dalam halaman (judul panel biasanya judul halaman asli yang dilihat pengguna).
- Mode jendela dicatat di sisi pembuka (cara pemanggil membuka form), bukan dari dalam target — form yang sama bisa dibuka modal dari satu tempat dan non-modal dari tempat lain; catat per pembuka di `navigation.md`.
- Pesan dinamis hasil konkatenasi ditulis sebagai template dengan placeholder (mis. `'Yakin restore kain <nama kain> ?'`), tidak menebak nilai runtime.
- Kolom grid/tabel tanpa `Caption` menampilkan nama field mentah apa adanya (mis. `nama_kain`, `kategori`) — tulis verbatim sebagai temuan, jangan mengarang label ramah.
- Export Excel: verifikasi pemetaan judul->kolom termasuk offset loop (loop yang menulis nomor urut ke kolom 1 sebelum field pertama menggeser semua nilai satu kolom dari judulnya — catat sebagai temuan).

## forms/<FormName>.md

```markdown
---
fitur: <Nama Fitur>
status: DRAFT | DONE
---

# <Nama Fitur>

## Ringkasan
- Fungsi halaman (2-4 bullet).
- Dibuka dari mana, keluar ke mana.
- Catatan besar yang memengaruhi UI (mis. data per cabang, role khusus).

## Akses Pengguna
| Peran | Yang Terlihat / Bisa Dipakai | Catatan |
|---|---|---|
| Semua peran | ... | ... |
| `'SUPERVISOR'` | ... | ... |

Bila tidak ada aturan role: tulis satu baris "Tidak ada pembatasan peran."

## Alur Pengguna
### <Judul alur, mis. "Menambah kain baru">
- Pemicu: klik tombol `'Insert'` / Enter di field ... / halaman dibuka.
- Prasyarat: (bila ada)
- Langkah:
  1. ...
  2. ...
- Pesan (verbatim): `'...'`; `'...'`
- Hasil: apa yang berubah di layar / halaman mana yang terbuka.

(ulangi untuk setiap aksi/alur yang bisa dilakukan pengguna di halaman ini)

## Tampilan & Kontrol
| Area / Kontrol | Label (verbatim) | Kondisi | Perilaku |
|---|---|---|---|
| Tombol | `'Insert'` | Mode Tambah | Tampil; menyimpan kain baru (lihat alur) |
| Field | `Nama Kain` | Mode Tambah/Edit | Aktif; wajib diisi |
| Dropdown | `Group Kain` | Peran SUPERVISOR | Nonaktif |

Cantumkan semua tombol, field, dropdown, panel, tab, dan daftar/tabel yang dilihat pengguna (termasuk yang tersembunyi default dan kapan muncul).

## Data yang Ditampilkan
| Bagian layar | Isi / kolom | Urutan / filter yang terlihat |
|---|---|---|
| Daftar kain | Nama kain, kategori, ukuran, status stok | ... |

Hanya info yang memengaruhi tampilan (kolom, urutan, filter, label status). Tanpa query/SQL/nama tabel.

## Validasi & Pesan
| Field / Aksi | Aturan | Kapan | Pesan (verbatim) |
|---|---|---|---|
| Nama Kain, Ukuran Kain | Wajib diisi | Klik `'Insert'` | `'Data Harus lengkap'` |

Semua validasi yang dilihat pengguna, termasuk konfirmasi Ya/Tidak.

## Navigasi
| Tombol / Label | Aksi | Tujuan | Mode | Catatan |
|---|---|---|---|---|
| `'Tambah Harga'` | Membuka halaman input harga | Halaman Tambah Harga | non-modal | ... |

## Temuan & Pertanyaan
- Keanehan/bug perilaku UI yang perlu diputuskan frontend (mis. tombol mati, filter dummy, pesan salah).
- Pertanyaan yang belum bisa dijawab dari source (rujuk `open-questions.md`).
```

Panduan singkat:
- Alur yang hanya teknis tanpa nilai pengguna (timer mati, tombol debug tersembunyi) tidak dibuat alur; cukup satu baris di Temuan.
- Untuk halaman non-visual/modul data: cukup Ringkasan + apa yang disediakan untuk halaman lain (tanpa detail koneksi/SQL).
- Fokus pertanyaan saat menulis: "Kalau frontend bikin halaman ini dari nol, apa yang harus mereka tahu supaya tampilan dan perilakunya sama?"

## Dokumen global (ringan)

### app-flow.md
Ringkasan alur besar: startup → login → halaman utama → halaman lain. Sebut fitur dan halaman, bukan nama handler.

### access-matrix.md
```markdown
# Access Matrix

| Peran | Fitur / Halaman | Yang Terlihat / Bisa Dipakai | Catatan |
|---|---|---|---|
```
Sumber peran: dari data pengguna saat login (sebut nilai literal peran yang ada di kode). Daftar peran valid yang bergantung DB dicatat di `open-questions.md`.

### navigation.md
```markdown
# Navigasi

| Dari halaman | Kontrol (label) | Aksi | Tujuan | Mode | Catatan |
|---|---|---|---|---|---|
```
`Mode`: `modal` / `non-modal` / `pindah halaman`. Boleh dikelompokkan per halaman asal.

### open-questions.md
```markdown
| No | Pertanyaan | Terkait fitur | Catatan |
|---|---|---|---|
```

### feature-map.md
Work queue per form: `ID | Fitur/Area | Form/Report | File | Batch | Priority | Status | Notes` (skeleton dari `formmap.py plan`). Semua form/report dari proyek Delphi tetap masuk; Status `TIDAK AKTIF` + catatan untuk fitur yang tidak ada di Dokumentasi UI (`raw/ui-doc.md`) — fitur itu tidak dibuatkan dokumen.

### progress.md
Status per batch/fitur + catatan singkat untuk melanjutkan. Sertakan register coverage rendah yang sudah diketahui alasannya (mis. pesan dinamis, label nama field mentah) agar agent berikutnya tidak mengarang teks demi menaikkan angka — `status` adalah petunjuk, bukan gate.

### raw/
`formmap.json` dan `signals.json` (artefak mesin) tinggal di `raw/`, bukan di folder dokumen. Jangan pernah mencampurnya dengan `app-flow.md`, `navigation.md`, atau dokumen fitur.
