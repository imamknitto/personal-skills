# personal-skills

Kumpulan agent skills pribadi. Tiap skill adalah folder mandiri berisi `SKILL.md` (instruksi + trigger) serta `references/` dan `scripts/` pendukung.

## Daftar Skill

| Skill | Fungsi |
|---|---|
| [`delphi-to-web-frontend-mapping`](skills/delphi-to-web-frontend-mapping/SKILL.md) | Memetakan aplikasi Delphi (VCL/FMX) per fitur untuk rebuild frontend web: kontrol, kondisi tampil/aktif, validasi, pesan, navigasi, dan alur pengguna. Output berupa dokumen produk di `product-mapping/output/` sebagai source of truth untuk fase porting. |
| [`product-mapping-to-web-frontend`](skills/product-mapping-to-web-frontend/SKILL.md) | Fase porting: mengimplementasikan hasil mapping (`product-mapping/output/`) ke boilerplate frontend web yang sudah ada, satu fitur per waktu. Inventory elemen dari mapping, perilaku/layout/komponen mengikuti boilerplate. |

## Cara Install

### Lewat prompt ke agent

Minta agent kamu (Claude Code, OpenCode, Codex, Cursor, dll.):

> Install skill dari https://github.com/imamknitto/personal-skills

atau langsung sebut skill-nya:

> Pakai skill `delphi-to-web-frontend-mapping` dari `imamknitto/personal-skills`

Agent yang mendukung [Skills CLI](https://skills.sh/) akan menjalankan perintah install di bawah.

### Lewat Skills CLI

```bash
npx skills add imamknitto/personal-skills
```

Install global ke semua project:

```bash
npx skills add imamknitto/personal-skills -g
```

Install skill tertentu saja (pilih salah satu):

```bash
npx skills add imamknitto/personal-skills -s delphi-to-web-frontend-mapping
npx skills add imamknitto/personal-skills -s product-mapping-to-web-frontend
```

Lihat daftar skill yang tersedia di repo tanpa install:

```bash
npx skills add imamknitto/personal-skills --list
```

Bisa juga beberapa skill sekaligus: `--skill skill-a skill-b`.

Cek dan pasang update:

```bash
npx skills check
npx skills update
```

Hapus:

```bash
npx skills remove delphi-to-web-frontend-mapping
```

### Manual

```bash
git clone https://github.com/imamknitto/personal-skills.git
cp -r personal-skills/skills/delphi-to-web-frontend-mapping ~/.agents/skills/
```

Atau unduh ZIP dari GitHub lalu ekstrak foldernya ke `~/.agents/skills/`.

### Tanpa install (sekali pakai)

```bash
npx skills use imamknitto/personal-skills@delphi-to-web-frontend-mapping
```

Perintah ini hanya membuat prompt yang menunjuk ke skill tersebut tanpa memasangnya.

## Struktur Repo

```
skills/
└── <nama-skill>/
    ├── SKILL.md
    ├── references/
    └── scripts/
```

## Menambah Skill Baru

Letakkan skill baru di `skills/<nama-skill>/SKILL.md`, lalu commit dan push.
