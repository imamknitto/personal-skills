# personal-skills

Kumpulan agent skills pribadi. Tiap skill adalah folder mandiri berisi `SKILL.md` (instruksi + trigger) serta `references/` dan `scripts/` pendukung.

## Daftar Skill

| Skill | Fungsi |
|---|---|
| [`delphi-product-mapping`](skills/delphi-product-mapping/SKILL.md) | Memetakan aplikasi Delphi (VCL/FMX) per fitur untuk rebuild frontend web: kontrol, kondisi tampil/aktif, validasi, pesan, navigasi, dan alur pengguna. Output berupa dokumen produk di `product-mapping/output/` sebagai source of truth untuk fase porting. |
| [`product-mapping-to-knitto-fe`](skills/product-mapping-to-knitto-fe/SKILL.md) | Fase implementasi: mengimplementasikan product mapping (output `delphi-product-mapping`, PRD/BRD, US/PB, spec) ke **boilerplate frontend Knitto** (`@knittotextile/react-ui`, routing `/` + `/admin/*`), satu fitur per waktu. Hanya untuk boilerplate Knitto — tidak untuk project React/frontend umum. Inventory elemen dari requirement, sedangkan navigasi/layout/perilaku/komponen mengikuti boilerplate. |

## Cara Install

### Lewat prompt ke agent

Minta agent kamu (Claude Code, OpenCode, Codex, Cursor, dll.):

> Install skill dari https://github.com/imamknitto/personal-skills

atau langsung sebut skill-nya:

> Pakai skill `delphi-product-mapping` dari `imamknitto/personal-skills`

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
npx skills add imamknitto/personal-skills -s delphi-product-mapping
npx skills add imamknitto/personal-skills -s product-mapping-to-knitto-fe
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
npx skills remove delphi-product-mapping
```

### Manual

```bash
git clone https://github.com/imamknitto/personal-skills.git
cp -r personal-skills/skills/delphi-product-mapping ~/.agents/skills/
```

Atau unduh ZIP dari GitHub lalu ekstrak foldernya ke `~/.agents/skills/`.

### Tanpa install (sekali pakai)

```bash
npx skills use imamknitto/personal-skills@delphi-product-mapping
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
