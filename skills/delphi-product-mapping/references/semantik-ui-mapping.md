# Semantic UI Mapping Reference

How to write `semantik-ui-mapping.md`: record, per screen, the **semantics** of the Delphi UI — what each element is, what the user can do with it, its state rules, interactions, messages, relations, and logical grouping/order. This document makes **no visual layout decisions**: no routes, no modal/drawer/page/tab/panel choices, no component names from any web design system, no positions, sizes, or columns. How a screen is rendered later is the job of the design-system/canvas step that consumes this file; that step must preserve every semantic rule recorded here and must not invent behavior.

Every row must trace back to something recorded in `navigation.md`, `app-flow.md`, `access-matrix.md`, or a feature doc (`forms/*.md`, `reports/*.md`).

Definisi relasi buka: `MODAL` = halaman asal terkunci sampai selesai/dibatalkan; `NON-MODAL` = halaman asal tetap bisa dipakai, kedua konteks bisa bergantian.

## Kapan dibuat

Phase 6: langkah paling akhir, setelah seluruh batch fitur selesai, dan hanya kalau pengguna meminta. Fase ini **opsional, tapi wajib tercatat**: sebelum membuatnya, tawarkan sekali ke pengguna dan tunggu jawabannya; sampaikan feedback statusnya (dibuat / ditunda / ditolak pengguna) di laporan akhir batch terakhir dan di baris `Phase 6` tabel status batch `progress.md`. Selama belum diputuskan, baris itu mencatat Catatan `opsional, belum dibuat` dengan Status `TODO`; kalau pengguna menolak, catat `ditolak pengguna (<tanggal>)` dan Status `DONE`. Dokumen ini tidak pernah masuk ke dalam batch.

## Output format

Write `semantik-ui-mapping.md` next to the other global docs (same folder as `navigation.md`). Structure:

```markdown
# Semantik UI Mapping

Pemetaan semantik per halaman: elemen, aturan state, interaksi, pesan, dan relasi.
Sumber: navigation.md, app-flow.md, access-matrix.md, dan dokumen forms/.
Dokumen ini TIDAK memutuskan tampilan web (rute, modal, drawer, komponen, layout);
ia hanya mencatat makna yang wajib dipertahankan oleh langkah desain web berikutnya.

## Pola Semantik Umum (applied app-wide)
| Pola di aplikasi lama | Makna semantik yang wajib dipertahankan |
|---|---|
| Jendela `modal` (halaman asal tidak bisa dipakai) | `MODAL`: halaman asal terkunci, tidak bisa dipakai sampai aksi selesai atau dibatalkan |
| Jendela `non-modal` | `NON-MODAL`: halaman asal tetap bisa dipakai, kedua konteks bisa bergantian |
| `pindah halaman` (login → main) | Perpindahan konteks penuh: konteks lama tidak tampil bersamaan setelah pindah |
| Tidak ada menu utama | Tidak ada titik masuk global; setiap halaman hanya tercapai dari konteks halaman lain yang membukanya |
| Pilihan cabang di login | Konteks sesi global: cabang aktif dari login berlaku ke semua halaman, kecuali yang tercatat memilih cabang sendiri |
| Pemilih (klik ganda memilih lalu kembali) | Semantik pilih-dan-kembali: memilih satu item mengembalikan nilai ke pemanggil dan menutup konteks pilih; isian pemanggil dipertahankan |
| Tombol `'+'` di samping field membuka master | Buat-baru dari dalam field: master baru dibuat tanpa kehilangan isian yang sedang diisi; setelah simpan, pilihan di field asal dimuat ulang |
| Panel bertumpuk di halaman yang sama | Satu konteks tugas yang sama berisi beberapa kelompok semantik; bukan halaman terpisah |
| Konfirmasi Ya/Tidak, pesan berhasil/gagal | Aksi destruktif/komitmen wajib dua langkah (konfirmasi dulu); hasil aksi disampaikan sekali sebagai informasi |
| Export/import berkas | Hasil/tujuan akhir berupa berkas; tidak bergantung pada aplikasi lokal pengguna |
| Tautan dokumentasi UI (`'KN UI …'`) | Tautan keluar dari aplikasi |
| Penyimpanan menyebar ke semua cabang | Satu aksi pengguna berdampak ke semua cabang; pengguna tidak diminta konfirmasi per cabang |
| Peran khusus (`'SUPERVISOR'`, `'PURCHASING'`) | Hak lihat/ubah per elemen dibatasi per peran sesuai access-matrix.md |

## Per Halaman

### <Nama Halaman>
- Sumber: `forms/<NAMA_FITUR>.md`; Dibuka dari: <halaman pemanggil + cara membuka>; Relasi: <`MODAL` / `NON-MODAL` / perpindahan konteks penuh / konteks pilih>
- Tujuan pengguna: <satu kalimat>
- Konteks yang dibawa: <data terpilih dari pemanggil, cabang sesi/lokal, mode tambah/edit/lihat/pilih — bila ada>

| ID | Elemen (label verbatim) | Tipe semantik | Asal nilai / pilihan | Wajib & validasi | Catatan state |
|---|---|---|---|---|---|
| nama-kain | `Nama Kain` | input teks | diketik pengguna | wajib; ... | nonaktif bila ... |

- Kelompok semantik & urutan logis: <kelompok 1 (isi) → kelompok 2 (isi) → ...; urutan tugas/baca, bukan posisi visual>
- Aturan state: <terlihat/tidak, aktif/nonaktif/readonly per kondisi: peran, mode, status data>
- Interaksi & alur: <aksi → langkah sistem → pesan verbatim / nilai yang kembali ke pemanggil / perubahan tampilan>
- Relasi: <master-detail, field bergantung, lookup, muat-ulang pilihan setelah buat-baru>
- Temuan: <perilaku lama yang aneh, teks bermasalah verbatim, tombol mati — bila ada; tautkan Qx di open-questions.md>
```

For a screen whose pages/panels are only distinguished by mode (tambah/edit/lihat) in the same context, use one `###` section and record the mode differences under Aturan state / Interaksi — do not invent separate screens.

## Semantic rules

- **Relasi buka** (from `navigation.md` kolom Mode): window mode is recorded on the **opener side** (how the caller opens the form), not inside the target form. The same form may be opened differently from different callers — record the relation per opener. Record the *relation* (`MODAL` / `NON-MODAL` / `perpindahan konteks penuh` / `pilih-dan-kembali`), never its web rendering.
- **Elemen**: one row per user-visible element (field, table/list, action, link, note). `ID` is a stable slug from the label, unique within the screen, so the design step can reference elements without ambiguity. `Tipe semantik` uses product vocabulary: input teks, input angka, tanggal, pilihan tunggal, pilihan ganda, tabel/daftar, aksi, tautan, keterangan. A grid column without `Caption` displays its raw field name verbatim — record that and flag it as a finding; never invent a friendly label here.
- **State rules** are first-class: visibility, enabled/disabled, readonly per role, mode (tambah/edit/lihat/pilih), and data status. Record the exact condition from the feature doc. A pure layout effect (spacer panel, clipped control at a window size) is never a per-role state rule; however, a role check that hides buttons/menus by covering them with an opaque overlay panel IS a per-role visibility rule — record the hidden controls, not the panel.
- **Interactions**: action → system steps → verbatim message (dynamic messages as templates with placeholders, never guessed runtime values) → what changes, what is returned to the caller, or what context is preserved/lost.
- **Logical grouping and order** matter semantically (task/reading order, groups of related fields); visual position, columns, and layout never belong here.
- **Shared patterns** → one Pola Semantik Umum row each: confirm/information messages, tables with inline edit, `+` add-new-master next to a field, external links, multi-branch effects.
- Backend/data details appear only when they change what the UI shows or the user can do (filter options, status text, refresh behavior).

## Rules

1. Every row/section cites the recorded source; if a page's detail is not documented yet, write `menyusul (form doc belum ada)` instead of guessing.
2. Keep product language: no Delphi component/handler names, no web component names, no route paths, no layout vocabulary as a decision (`modal`, `drawer`, `tab`, `sidebar` as web choices are forbidden; source facts like "panel bertumpuk di aplikasi lama" are fine when phrased as the old app's context).
3. Do not solve open questions here; link them (e.g. `lihat Q8 di open-questions.md`) when a section depends on one.
4. No behavior invention: this file only restates semantics already recorded. If a semantic decision is missing, it becomes a line in `open-questions.md`, not an assumption.
5. Precedence for the consuming design step (state this in the output header): semantics recorded here win over design-system habits; the design step wins only on rendering (layout, component choice, spacing). Conflicts it cannot resolve are marked `NEEDS DECISION` there, never resolved by changing a rule here.
