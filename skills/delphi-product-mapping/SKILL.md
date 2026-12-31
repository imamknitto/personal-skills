---
name: delphi-product-mapping
description: Map a Delphi (VCL/FMX) application for a frontend rebuild - per-feature UI mapping and user flows (controls, visibility/enabled states, validations, messages, navigation, layout modes) so the new web UI logic matches. Triggers when asked to analyze, document, map, break down or migrate a Delphi/Pascal project (.pas, .dfm, .fmx, .dpr) for frontend work.
---

# Delphi to Product Mapping

Peta siap-pakai untuk frontend: apa yang dilihat pengguna, apa yang bisa dilakukan, dan logika UI-nya. Tulis dengan bahasa produk natural (halaman, tombol, field, alur, pesan); jangan tulis kode React, jangan perbaiki perilaku (catat sebagai Temuan). Dokumen memuat query, bentuk data, dan contoh data di bagian `Query & Data`; tanpa lampiran traceability, nama komponen/handler, atau `path:line`.

## Rules
1. Baca .dfm + .pas tiap fitur; `formmap.py scan` hanya pembantu daftar form.
2. Bahasa Indonesia natural dan ringkas: kalimat pendek, aktif, satu fakta satu baris. Pakai istilah pengguna ("halaman", "tombol", "field", "daftar", "kolom", "pesan"); hindari istilah internal (komponen, handler, event, grid, render) di kalimat. Caption/label/pesan ditulis persis dalam backtick.
3. Catat yang memengaruhi UI/alur: kontrol terlihat, mode, kondisi tampil/aktif/nonaktif, langkah, validasi + pesan, navigasi, perilaku aneh. Detail backend hanya bila mengubah tampilan. **Query sumber data, bentuk data (field/kolom + tipe), dan 2–5 contoh data wajib di bagian `Query & Data`** (query dinamis jadi template; contoh boleh sintetis, data pribadi disamarkan).
4. Jangan menyalin rahasia/kredensial; tulis `[REDACTED]`. `formmap.py` sudah menyamarkan password, username, connection string, dan alamat server di `raw/` dan output-nya; `raw/` buatan versi lama (sebelum penyamaran) dihapus lalu scan ulang.
5. Source tidak cukup → tulis pertanyaan di `open-questions.md`; jangan berasumsi.
6. Tulis hasil ke disk setelah tiap fitur dan perbarui `progress.md`.
7. Source di `repo/`, dokumen di `product-mapping/output/`; jangan mencampur (pengecualian: pengguna memilih dokumen di root Delphi pada Phase 0 case 2 — catat di `progress.md`).
8. Jangan membaca unit besar utuh; pakai strategi baca di Phase 3.
9. **Akses peran bisa lewat panel penutup (overlay), bukan hanya `Visible` kontrol.** Aturan peran berlaku bila kode memeriksa peran lalu: (a) mengubah kontrol fitur (`Visible/Enabled/ReadOnly`), (b) menghentikan aksi, atau (c) menampilkan/mengubah panel opak kosong (`Visible`, `Align`, `Width/Height`, `Top/Left`, `BringToFront`) yang **menutupi tombol/field/menu di bawahnya** — pola umum Delphi untuk menyembunyikan fitur per peran. Panel kosong yang beririsan dengan kontrol interaktif dan diubah oleh pemeriksaan peran = **aturan akses (masking)**, bukan spacer; tombol yang tertutup dicatat sebagai tidak tersedia untuk peran itu di `access-matrix.md` dan Akses Pengguna. Perbedaan murni spacer/clipping/ukuran jendela tanpa kontrol interaktif tertutup dan tanpa pemeriksaan peran = temuan layout. Wajib cek geometri efektif (DFM + `Align`/resize) dan z-order (komponen yang ditulis setelah panel berada di atasnya; cek `BringToFront`/`SendToBack`) sebelum menyimpulkan. Ragu → `open-questions.md`.
10. **Raw bersih.** `raw/` hanya `formmap.json`, `signals.json`, `snapshot.json`, `ui-doc.md`, `context.md`. `ui-queries.json` dan `atlas-ui.json`/`atlas-ui.txt` dihapus setelah Phase 1; file sementara (`_*.md`, `_*.py`, fragmen append) ditulis di folder temp atau langsung dihapus. Sebelum batch ditutup, `raw/` harus bersih.
11. **Fitur aktif = Dokumentasi UI (Knitto Atlas).** Ambil via knitto MCP (`atlas_search`, `atlas_get_ui_screen`), simpan di `raw/ui-doc.md`. Semua form/report masuk `feature-map.md`; `TIDAK AKTIF` (+ alasan di Notes, tanpa dokumen, tidak masuk `navigation.md`/`access-matrix.md`/batch) hanya bila ada bukti: layarnya ditandai tidak digunakan di Atlas, atau tidak ada di Atlas **dan** tidak ada kode yang membukanya, atau modul data. Tidak ada di Atlas tetapi masih dibuka dari kode, ambigu, atau Dokumentasi UI tidak tersedia → `open-questions.md`, tetap `TODO`.
12. Dokumen global (`app-flow.md`, `access-matrix.md`, `navigation.md`, `open-questions.md`, `feature-map.md`, `progress.md`, `semantik-ui-mapping.md`) tidak ditulis ulang penuh setelah ada; update lewat `edit` ekor berjangkar atau `formmap.py append`. Jalankan `snapshot` sebelum batch dan `verify` sesudahnya (penyusutan/hilang bagian `##` = gagal). Bila harus tulis ulang penuh: backup dulu, cek ulang jumlah baris/bagian.

## Output
Semua di `product-mapping/output/`; source tetap di `repo/`. Format detail: `references/output-format.md` · pola Delphi: `references/delphi-patterns.md` · report: `references/fastreport.md` · antrean: `references/feature-map.md` · semantik: `references/semantik-ui-mapping.md`.

```
product-mapping/output/
├── app-flow.md            # alur besar: startup, login, halaman utama, cara halaman dibuka
├── access-matrix.md       # peran → yang terlihat/bisa dipakai (fitur aktif saja)
├── navigation.md          # kontrol/label → aksi → halaman tujuan → mode (fitur aktif saja)
├── feature-map.md         # antrean kerja: batch, prioritas, status per form/report
├── progress.md            # ringkas: konteks proyek + tabel status batch (TODO/DONE)
├── open-questions.md      # hal yang belum diputuskan source; jangan menebak
├── semantik-ui-mapping.md # OPSIONAL (Phase 6): semantik per layar, tanpa keputusan layout web
├── forms/<NAMA_FITUR>.md  # dokumen form aktif; nama fitur huruf besar + underscore (mis. HARGA_PABRIK.md)
├── reports/<id>.md        # dokumen report aktif (.fr3 / embedded)
└── raw/                   # artefak mesin: formmap.json, signals.json, snapshot.json, context.md, ui-doc.md
```

## Phase 0 - Setup + Preflight
- **Cek awal:** tanpa target jelas (nama repo, path lokal, atau indikasi proyek di Knitto Atlas) → tanya pengguna sekali lalu tunggu; jangan default ke Atlas, clone, atau scan buta.
- **Deteksi lokal:** `<cwd>/repo/` berisi `.dpr`/`.dproj` → `DELPHI_ROOT=repo/`, `PROJECT_DIR=cwd`. `<cwd>` sendiri berisi `.dpr`/`.dproj` → tanya sekali lokasi dokumen (dalam root Delphi — peringatkan mengotori git source; sibling di luar source disarankan; atau path custom), catat di `progress.md`. Selain itu → alur Atlas.
- **Cek branch (proyek lokal):** tampilkan branch aktif dan cocokkan dengan Atlas bila terjangkau; beda → tanya mana production. Bukan git repo → catat "branch tidak terverifikasi" di `progress.md`, jangan clone ulang.
- **Alur Atlas:** cek `knitto-atlas` (`atlas_list_sources`) untuk nama repo + branch terindeks. Ada URL git → clone ke `repo/` di `PROJECT_DIR` dan checkout branch yang cocok Atlas (lebih dari satu branch → tanya dulu); clone lokal cocok → pull. Tanpa URL git → baca via Atlas MCP dan catat keterbatasannya di `open-questions.md`.
- **Preflight:** tanya sekali untuk DFM biner (konversi ke teks dulu), unit/form yang dirujuk tapi hilang, dan `.dpr`/`.dproj` production bila ada beberapa. Opsional: tawarkan sekali `git init` di `product-mapping/output` sebagai jaring aman.

## Phase 1 - Scan + Dokumentasi UI
    python <skill_dir>/scripts/formmap.py scan <delphi_root> -o product-mapping/output
Menulis `raw/formmap.json` + `raw/signals.json` — pembantu baca, bukan checklist. Per form juga tercatat judul layar, nomor `KN UI`, siapa yang membukanya (`opened_by`: form, tombol, modal/non-modal), dan `reachable`. Windows: bila `python` ditolak di Git Bash (`Permission denied`), jalankan lewat PowerShell atau `py`.

**Baseline fitur aktif (sebelum Phase 2.5):** cari Dokumentasi UI via knitto MCP (`atlas_search` lintas UI, `atlas_get_ui_screen` untuk balloon/deskripsi), simpan di `raw/ui-doc.md` (satu baris per layar: nama/id, catatan fitur singkat, form/report yang cocok atau `tidak cocok`). Tanpa Dokumentasi UI → tulis `tidak ada Dokumentasi UI untuk proyek ini` di `raw/ui-doc.md`, tambah pertanyaan di `open-questions.md`, jangan tandai `TIDAK AKTIF`.

Langkah pencocokan:
1. `atlas_list_programs` → catat label lengkap program (mis. `12A. Nama Program`) dan `screen_count`.
2. `formmap.py queries product-mapping/output` → judul layar, tombol pembuka, dan nomor `KN UI` per form.
3. `atlas_search` (`types:["ui"]`, `limit:50`) dengan `<label program> <judul>`; satu pencarian biasanya mencakup banyak form. Ulangi dengan judul yang belum ketemu sampai jumlah layar mendekati `screen_count`. Simpan ke `raw/atlas-ui.json` (hasil mentah) atau `raw/atlas-ui.txt` (ringkas, satu layar per baris: `KN UI 123.1|Nama Layar|<lokasi>|<catatan, mis. UI sudah tidak digunakan>`).
4. `formmap.py ui-doc-check product-mapping/output --program "<label>" --total <screen_count> --apply` → menulis `raw/ui-doc.md` dan status `feature-map.md`. Bila nama program tidak ada di hasil Atlas, perintah berhenti tanpa menandai apa pun.

| Hasil | Arti | Status |
|---|---|---|
| `COCOK` | nomor `KN UI`, judul, atau tombol pembuka sama | `TODO` + ref UI |
| `MIRIP` | mirip sebagian | `TODO`; cek manual, ragu → `open-questions.md` |
| `PERLU CEK` | tidak ada di Atlas, tetapi masih dibuka dari kode | `TODO`; cari lagi dengan sinonim, lalu `open-questions.md` |
| `TIDAK DIPAKAI` | ditandai tidak digunakan di Atlas | `TIDAK AKTIF` |
| `TIDAK KETEMU` | tidak ada di Atlas dan tidak ada kode yang membukanya | `TIDAK AKTIF` |
| `BUKAN LAYAR` | modul data | `TIDAK AKTIF` |

Baca juga daftar **layar aktif tanpa form** di akhir output: tab, mode, atau hasil export → catat di dokumen form induknya; layar yang memang tidak ada di kode (mis. fitur di branch/aplikasi lain) → `open-questions.md`. Setelah `raw/ui-doc.md` final, hapus `ui-queries.json` + `atlas-ui.*`.

## Phase 2 - Global overview (kerangka tipis, ditambah per batch)
Tulis `app-flow.md`, `access-matrix.md`, `navigation.md` sebagai kerangka dari file proyek, daftar form, dan siapa membuka siapa; jangan baca isi handler. Belum diputuskan → `menyusul` atau `open-questions.md`. Klaim peran tetap `menyusul` sampai bukti Batch 0 + `xtouch`.

**Hybrid:** setelah tiap batch Phase 3, tambahkan temuan batch (navigasi, peran, pertanyaan) lewat `formmap.py append <doc> --header "## ..." --from <fragment.md>` (idempoten) atau `edit` ekor berjangkar; tutup batch dengan `formmap.py verify`.

## Phase 2.5 - Feature map
    python <skill_dir>/scripts/formmap.py plan product-mapping/output
`feature-map.md` = antrean kerja; ikuti `references/feature-map.md` (urutan: login, halaman utama, halaman bersama, per area). Semua form/report dapat baris; hanya fitur aktif di Dokumentasi UI yang didokumentasikan. Cocokkan dengan `raw/ui-doc.md` (helper Phase 1/manual) sesuai Rule 11. Isi tabel Status batch `progress.md`: satu baris per batch (nama batch, fitur yang akan di-mapping, catatan temuan list singkat, status `TODO`).

**Urutan fisik (wajib sebelum Phase 3):** isi Batch + Priority, lalu `formmap.py sortmap product-mapping/output`; ulangi tiap Batch/Priority berubah.

**Batch 0 (wajib, murah):** satu pass pada form/unit login + data module — `formmap.py refs <global> <delphi_root>` untuk global sesi/level/cabang/mode, `formmap.py xtouch <mainForm> <delphi_root>` untuk halaman utama dan form yang dibuka dari login. Catat di `raw/context.md`: global + penulis/pembaca, titik sentuh per form (`file:line` hanya di sini). Klaim peran tanpa titik sentuh/handler → `open-questions.md` atau daftar belum terverifikasi di `raw/context.md` (jumlahnya di catatan batch `progress.md`). Porting wajib membersihkan klaim belum terverifikasi.

**Sebelum Phase 3:** sampaikan jumlah aktif vs `TIDAK AKTIF` (sebut yang dilewati), tanya apakah semua dokumen aktif dibuat sekaligus atau satu per satu; tunggu jawaban kecuali sudah ditentukan.

## Phase 3 - Per fitur
Hanya Status bukan `TIDAK AKTIF`. Baca .dfm, .pas, unit/DataModule yang memengaruhi UI, cocokkan dengan Dokumentasi UI. Tulis `forms/<NAMA_FITUR>.md` (peta UI + alur + `Query & Data`), perbarui `feature-map.md` + baris batch `progress.md`. Sub-fitur tanpa Dokumentasi UI: jangan dibuat alur; catat di `Temuan & Pertanyaan` sebagai `Tidak ada di Dokumentasi UI` (+ poin singkat di catatan batch), kecuali diminta.

**Nama file form = nama fitur bahasa Indonesia natural, huruf besar, spasi/tanda baca jadi underscore** (mis. `fhargapabrik` → `HARGA_PABRIK.md`), bukan nama objek/unit. Cantumkan baris `**Form sumber:**` + nama objek form dalam backtick di header agar `formmap.py status` mencocokkan. Report → `references/fastreport.md`, `reports/<id>.md`. Ikuti mode pembuatan; berhenti dan lapor tiap batch. Jangan merangkum dari cuplikan.

Checklist per form (detail di `references/output-format.md`):
- Catat dua judul (`Caption` form + judul panel/header); kolom tanpa `Caption` = nama field mentah, catat sebagai temuan.
- Mode jendela ditentukan sisi pembuka (`navigation.md`); export Excel verifikasi judul→kolom per sel termasuk offset loop; pesan dinamis pakai placeholder.
- Tersembunyi di DFM (`Visible=False`/`Enabled=False` desain) bukan elemen terlihat kecuali ditampilkan via `xtouch`/lifecycle/handler; selain itu catat temuan (mati/export-only/pembantu). Caption panel spacer bukan judul halaman.
- Peran/level: jalankan `xtouch` + `refs` dulu; periksa perubahan kontrol fitur (`Visible/Enabled/ReadOnly`), penghentian aksi, **dan perubahan panel/geometri** (`Visible`, `Align`, `Width/Height`, `Top/Left`) yang bisa menutupi tombol. Deteksi panel penutup: panel opak tanpa kontrol anak yang beririsan dengan tombol/field di bawahnya (gunakan `formmap.py overlays <form.dfm>` lalu hitung rektangle efektif: `alBottom`/`alTop` = lebar penuh parent, `alClient` = isi parent, `alLeft`/`alRight` = tinggi penuh parent; cek juga `BringToFront`/`SendToBack`). Bila panel menutupi kontrol saat kondisi peran tertentu → itu **aturan akses/masking**; catat tombol yang tidak tampil untuk peran itu. Di Akses Pengguna dan `access-matrix.md`, pisahkan tegas dua kelompok: tombol/menu yang **tidak tampil** dan yang **tetap tampil** (label tebal/baris terpisah, mis. `<br><br>**Tetap terlihat:**`), jangan dicampur dalam satu kalimat panjang. Hanya spacer/clipping yang tidak menutupi kontrol interaktif dan bukan efek pemeriksaan peran yang dicatat sebagai temuan layout. Tanpa bukti → `open-questions.md`/`raw/context.md`.
- Hub setelah login: tangkapan layar per peran hanya pendukung; bukti kode tetap utama.
- `Query & Data`: query tiap bagian layar (ambil lewat `formmap.py sql`; blok SQL; dinamis = template placeholder), bentuk data (field/kolom + tipe), 2–5 contoh data (boleh sintetis, tanpa data pribadi/kredensial).

### Membaca unit besar (hemat token)
Mulai dari `.dfm` (kontrol + event `On*` = rencana baca); baca hanya handler event, lifecycle (`FormCreate`, `FormShow`, `OnActivate`, `FormCloseQuery`), `ActionList.OnUpdate`; ikuti satu tingkat ke unit/DataModule bila mengubah UI, jangan ke akses data. Lompat dengan `formmap.py outline <unit.pas>` (potongan 20–200 baris); rutin >400 baris dibaca per ~400–500 baris dan catat bagian non-UI yang dilewati. Jangan menempel kode Pascal; hanya SQL di `Query & Data`.

Helper (stdlib, sebelum baca isi):
- `formmap.py controls <form.dfm>` — kontrol ringkas (caption, flag hidden/disabled, event, kolom grid); noise geometri dibuang.
- `formmap.py strings <unit.pas>` — pesan, label, dan judul Excel yang dilihat pengguna + nomor baris; kode yang dikomentari dilewati, pesan multi-baris utuh, nilai runtime jadi `<...>`; `[TIDAK DIPAKAI]` = rutin yang tidak dicapai kode aktif.
- `formmap.py sql <unit.pas|form.dfm> --list` — indeks semua query form (desain + yang disusun di kode); `--proc <rutin atau komponen>` untuk isi lengkap satu query. Sumber bagian `Query & Data`; cek `if`/`loop` di rentang barisnya untuk kondisi yang mengubah query. Bertanda `[TIDAK DIPAKAI]` → rutinnya tidak dipanggil kode aktif: jangan ditulis di `Query & Data`, cukup catat fiturnya di `Temuan & Pertanyaan`. Tanda ini tidak mencakup tombol tersembunyi; tetap cek `Visible=False`.
- `formmap.py dupes <unit.pas>` — handler nyaris identik; baca satu contoh, sisanya cukup literal beda.
- `formmap.py refs <symbol> <delphi_root>` — deklarasi + pemakaian global lintas unit.
- `formmap.py xtouch <form> <delphi_root>` — assignment lintas-unit ke komponen (`Visible/Enabled/ReadOnly/Caption/Align/Width/Height/Top/Left/Anchors/Dock/Constraints/ClientHeight/ClientWidth`) + unit sendiri per prosedur. Jalankan tiap form sebelum klaim visibilitas/peran.
- `formmap.py overlays <form.dfm>` — daftar panel/container opak tanpa kontrol anak yang beririsan dengan kontrol lain di bawahnya (kandidat panel penutup/mask), plus rektangle desain dan kontrol yang tertutup. Panel seperti ini yang diubah oleh pemeriksaan peran = aturan akses, bukan spacer.

## Phase 4 - Cross-cutting (hanya bila relevan ke UI)
Dialog bersama, export/import Excel, preview cetak, path file/foto, timer/auto-refresh → catatan singkat di dokumen fitur terkait, bukan dokumen terpisah kecuali diminta.

## Phase 5 - Self-check + petunjuk cakupan
Sebelum `DONE`: cek ulang source — semua tombol/field, pesan/validasi, tujuan navigasi, aturan tampil/aktif, dan `Query & Data` tercakup; perbaiki dokumen.

    python <skill_dir>/scripts/formmap.py status product-mapping/output

Menampilkan persentase label + pesan validasi dan jumlah dokumen; membaca `feature-map.md`, melewati `TIDAK AKTIF`, mencocokkan dokumen form lewat `**Form sumber:**`. Angka rendah = baca ulang source, bukan sunting angka/padding; ini petunjuk, bukan gate. Alasan struktural cukup 1 poin di catatan batch `progress.md`. Semua form harus berdokumen sebelum batch ditutup.

Sebelum menutup batch: `formmap.py verify product-mapping/output`; pastikan `raw/` bersih dari file sementara.

## Phase 6 - Semantik UI Mapping (terakhir, opsional — tawarkan, catat, jangan asumsikan)
Setelah semua batch selesai: tanya sekali apakah ingin `semantik-ui-mapping.md`, tunggu jawaban, laporkan (dibuat/ditunda/ditolak) di laporan akhir + baris `Phase 6` tabel `progress.md`. Jangan mulai diam-diam atau menggabungkan ke batch.

Bila ya: baca `references/semantik-ui-mapping.md`, buat di samping dokumen global — semantik per layar dari dokumen fitur (elemen, state, interaksi, pesan, relasi, urutan logis), tanpa keputusan layout visual/rute/komponen web, tanpa mengarang perilaku. Hanya efek layout murni yang bukan aturan state peran; tombol yang disembunyikan lewat panel penutup berdasarkan peran tetap aturan state peran (catat tombolnya, bukan panelnya).

Sebelum diputuskan: baris `Phase 6` Catatan `opsional, belum dibuat`, Status `TODO`; setelah diputuskan `dibuat`/`ditolak pengguna (<tanggal>)`, Status `DONE`.

## Referensi
`references/output-format.md` · `references/delphi-patterns.md` · `references/feature-map.md` · `references/fastreport.md` · `references/semantik-ui-mapping.md` · `scripts/formmap.py`
