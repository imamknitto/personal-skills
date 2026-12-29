# Output Format (UI map & flow per feature — for Frontend)

Prinsip: output utama adalah **pemetaan UI dan alur per fitur** agar logika UI di web sesuai aplikasi lama. Fokus pada apa yang dilihat pengguna: kontrol, kondisi tampil/aktif, alur langkah, validasi + pesan, navigasi — ditambah **query sumber data, bentuk data, dan contoh data** di bagian `Query & Data`. Tidak ada Lampiran A, tidak ada cakupan sinyal, tidak ada daftar komponen, nama handler, atau bukti `path:line` di dokumen.

Konvensi:
- Bahasa Indonesia yang natural, seperti menjelaskan ke tim produk/QA: kalimat pendek dan aktif, satu fakta satu baris. Pakai kata sehari-hari ("halaman", "tombol", "field", "daftar", "kolom", "pesan"); hindari istilah internal (komponen, handler, event, grid, render) di kalimat penjelasan. Jangan memakai kata "verbatim" di dalam dokumen output.
  - Kaku: "Handler tombol Simpan memvalidasi field lalu memanggil query update."
  - Natural: "Saat tombol `Simpan` diklik, sistem memeriksa field yang wajib diisi. Jika lengkap, data disimpan. Jika tidak, muncul pesan `...`."
- Caption/label tombol, pesan pengguna, dan teks layar ditulis persis dalam backtick.
- Jangan menulis nama komponen (`cbkategori`, `Panel7`), nama event/handler (`Button1Click`), sintaks Pascal, atau tipe Delphi di dokumen. Pakai bahasa pengguna ("tombol `'Insert'`", "field Nama Kain", "daftar harga"). Nama tabel/kolom boleh muncul di blok query bagian `Query & Data`.
- Sertakan query sumber data, bentuk data (field/kolom + tipe), dan 2–5 contoh data di bagian `Query & Data` tiap dokumen fitur. Query dinamis ditulis sebagai template dengan placeholder; nilai contoh boleh sintetis, data pribadi disamarkan.
- Jangan menulis kode React. Jangan memperbaiki perilaku; catat keanehan sebagai Temuan.
- Tidak wajib memakai ID. Bila perlu merujuk, cukup pakai judul alur/section.
- Tidak menyalin kredensial; tulis `[REDACTED]`.
- Ringkas: satu fakta satu baris/bullet; tidak perlu kolom Status/Bukti.
- Nama file dokumen form = nama fitur dalam bahasa Indonesia natural, huruf besar, spasi/tanda baca diganti underscore — contoh `fhargapabrik` → `HARGA_PABRIK.md`. Jangan pakai nama objek/unit `.dfm` sebagai nama file. Cantumkan baris `**Form sumber:**` diikuti nama objek form dalam backtick di header dokumen agar `formmap.py status` bisa mencocokkannya. `status` wajib menunjukkan semua form berdokumen sebelum batch ditutup.
- Catat dua judul bila berbeda: `Caption` form dan judul panel/header di dalam halaman (judul panel biasanya judul halaman asli yang dilihat pengguna).
- Mode jendela dicatat di sisi pembuka (cara pemanggil membuka form), bukan dari dalam target — form yang sama bisa dibuka modal dari satu tempat dan non-modal dari tempat lain; catat per pembuka di `navigation.md`.
- Pesan dinamis hasil konkatenasi ditulis sebagai template dengan placeholder (mis. `'Yakin restore kain <nama kain> ?'`), tidak menebak nilai runtime.
- Kolom grid/tabel tanpa `Caption` menampilkan nama field mentah apa adanya (mis. `nama_kain`, `kategori`) — tulis persis sebagai temuan, jangan mengarang label ramah.
- Export Excel: verifikasi pemetaan judul->kolom termasuk offset loop (loop yang menulis nomor urut ke kolom 1 sebelum field pertama menggeser semua nilai satu kolom dari judulnya — catat sebagai temuan).

## forms/<NAMA_FITUR>.md

```markdown
---
fitur: <Nama Fitur>
status: DRAFT | DONE
---

# <Nama Fitur>

**Form sumber:** `<NamaObjekForm>`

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

Aturan peran berasal dari pemeriksaan peran di kode yang mengubah kontrol fitur (`Visible/Enabled/ReadOnly`), menghentikan aksi, atau menampilkan/mengubah panel penutup opak yang menutupi tombol/field/menu di bawahnya (masking). Panel kosong yang beririsan dengan kontrol interaktif dan diubah oleh pemeriksaan peran adalah **aturan akses** — sebutkan tombol/menu yang tidak tampil untuk peran itu di tabel ini dan di `Tampilan & Kontrol`. Bila ada kontrol yang tetap tampil, tulis juga secara eksplisit di kelompok terpisah dengan label tebal (mis. `**Tidak terlihat:** ...` lalu baris baru `**Tetap terlihat:** ...`), jangan dicampur dalam satu kalimat panjang. Bila perbedaan antar-peran muncul hanya karena panel spacer tanpa kontrol tertutup, posisi tetap, atau ukuran jendela memotong kontrol, itu **efek layout** — catat di `Temuan & Pertanyaan`, bukan di tabel akses.

## Alur Pengguna
### <Judul alur, mis. "Menambah kain baru">
- Pemicu: klik tombol `'Insert'` / Enter di field ... / halaman dibuka.
- Prasyarat: (bila ada)
- Langkah:
  1. ...
  2. ...
- Pesan: `'...'`; `'...'`
- Hasil: apa yang berubah di layar / halaman mana yang terbuka.

(ulangi untuk setiap aksi/alur yang bisa dilakukan pengguna di halaman ini)

## Tampilan & Kontrol
| Area / Kontrol | Label | Kondisi | Perilaku |
|---|---|---|---|
| Tombol | `'Insert'` | Mode Tambah | Tampil; menyimpan kain baru (lihat alur) |
| Field | `Nama Kain` | Mode Tambah/Edit | Aktif; wajib diisi |
| Dropdown | `Group Kain` | Peran SUPERVISOR | Nonaktif |

Cantumkan semua tombol, field, dropdown, panel, tab, dan daftar/tabel yang dilihat pengguna (termasuk yang tersembunyi default dan kapan muncul).

## Data yang Ditampilkan
| Bagian layar | Isi / kolom | Urutan / filter yang terlihat |
|---|---|---|
| Daftar kain | Nama kain, kategori, ukuran, status stok | ... |

Hanya info yang memengaruhi tampilan (kolom, urutan, filter, label status).

## Query & Data
### Query
```sql
-- Query sumber daftar kain (contoh; tulis query asli dari source)
SELECT kode_kain, nama_kain, kategori
FROM kain
WHERE status = 'AKTIF'
```
- Satu blok per bagian layar/proses; sebut kapan query dipakai.
- Query dinamis (disusun dari filter/kondisi) ditulis sebagai template dengan placeholder, mis. `WHERE kategori = '<kategori>'`; sebut kondisi yang mengubahnya.

### Bentuk Data
| Field / Kolom | Tipe | Keterangan |
|---|---|---|
| `kode_kain` | teks | Kode unik kain |
| `nama_kain` | teks | Nama kain yang ditampilkan |

### Contoh Data
| `kode_kain` | `nama_kain` |
|---|---|
| `KAIN-001` | `Katun Combed 30s` |
| `KAIN-002` | `Cotton Modal` |

2–5 baris contoh yang mewakili isi. Nilai boleh sintetis; jangan salin data pribadi atau kredensial.

## Validasi & Pesan
| Field / Aksi | Aturan | Kapan | Pesan |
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
- Untuk halaman non-visual/modul data: cukup Ringkasan + apa yang disediakan untuk halaman lain (tanpa detail koneksi), tetap sertakan query/bentuk data/contoh data di `Query & Data`.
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
Sumber peran: dari data pengguna saat login (sebut nilai literal peran yang ada di kode). Daftar peran valid yang bergantung DB dicatat di `open-questions.md`. Bila satu peran punya daftar tombol panjang, pisahkan kelompok **tidak terlihat** dan **tetap terlihat** dengan label tebal/baris baru (`<br><br>`) agar mudah dipindai.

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
Ringkas: hanya **konteks proyek** + **tabel status batch**. Jangan menulis laporan panjang, register temuan, atau detail preflight di sini — detail ada di dokumen fitur, `open-questions.md`, dan `raw/`.

```markdown
# Progress — Mapping <Nama Proyek>

## Konteks proyek

| Item | Nilai |
|---|---|
| Repo | `...` |
| Branch | `...` |
| Commit terakhir | `...` |
| Lokasi source | `repo/` |
| Lokasi dokumen | `product-mapping/output/` |
| Versi program di layar | `...` |
| Tanggal mulai | ... |

## Status batch

| Nama Batch | Fitur yang akan di mapping | Catatan | Status |
|---|---|---|---|
| B1 | Login, Halaman Utama | - Temuan singkat 1<br>- Temuan singkat 2 | DONE |
| B2 | Data Kain: Warna, Kategori | - Temuan singkat | TODO |
| Phase 6 | Semantik UI Mapping | - opsional, belum dibuat | TODO |
```

- `Catatan` berisi temuan batch dalam bentuk list; tulis tiap poin singkat dan pisahkan dengan `<br>` (atau `<ul><li>...</li></ul>`).
- `Status` hanya `TODO` / `DONE`. Perbarui baris batch saat batch dimulai dan selesai.
- Bagian `Konteks proyek` diisi saat setup/preflight dan tidak perlu diubah lagi kecuali ada perubahan penting.
- Baris `Phase 6` memakai tabel yang sama: Catatan `opsional, belum dibuat` → `dibuat` / `ditolak pengguna (<tanggal>)`.

### raw/
Hanya berisi artefak mesin: `formmap.json`, `signals.json`, `snapshot.json`, `ui-doc.md`, `context.md`. Jangan mencampurnya dengan dokumen terbaca. File sementara (`_*.md`, `_*.py`, fragmen append) ditulis di folder temp atau dihapus setelah dipakai; `ui-queries.json` dan `atlas-ui.json` dihapus setelah Phase 1. Sebelum batch ditutup, `raw/` harus bersih.
