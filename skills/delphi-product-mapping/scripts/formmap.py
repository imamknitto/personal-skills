#!/usr/bin/env python3
"""scan: raw/formmap.json + raw/signals.json. plan: feature-map.md. sortmap: physical order
of feature-map.md by Batch then Priority. queries/ui-doc-check: match features to Knitto
Atlas Dokumentasi UI (mark absent TIDAK AKTIF). outline: routine line ranges
so large units are read in slices. status: light coverage numbers (a hint, not a gate).
append/snapshot/verify: guard global docs against overwrite. controls/strings/dupes/refs/xtouch/overlays:
token-saving source extractors."""
import argparse, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

SKIP = {".git", "__history", "__recovery"}
OBJ = re.compile(r"^(object|inherited|inline)\s+(?:(\w+)\s*:\s*)?([\w.]+)(?:\s*\[\d+\])?$", re.I)
SIGNALS = {
    "visibility": r"\.(Visible|Enabled|ReadOnly|TabVisible)\s*:=",
    "validation": r"\b(ShowMessage\w*|MessageDlg|MessageBox|Abort|SetFocus)\b|\braise\b|\bCanClose\s*:=|\bKey\s*:=\s*#0",
    "role": r"\w*(role|akses|level|privilege|permission|jabatan|usergroup|otoritas)\w*",
    "sql": r"\.SQL\.|CommandText|StoredProcName|'\s*(select|insert\s+into|update|delete\s+from)\b",
    "dynamic_ui": r"\.Parent\s*:=|\bFindComponent\b|\bComponents\[",
    "navigation": r"\.Show(Modal)?\b|\bCreateForm\b",
    "conditional": r"\{\$(IFDEF|IFNDEF|IF)\b",
    "report": r"\b(ShowReport|PrepareReport|FindObject)\b|\bfrx\w*\.|\.Variables\[|\.fr3\b",
}

def read(path):
    data = path.read_bytes()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")

def literal(value):
    """Decode 'abc'#13'def' style strings; leave other values untouched."""
    if not value.startswith(("'", "#")):
        return value
    parts = re.findall(r"'((?:[^']|'')*)'|#(\d+)", value)
    return "".join(chr(int(n)) if n else s.replace("''", "'") for s, n in parts)

def block(first, lines, end):
    out = [first]
    while not out[-1].endswith(end):
        out.append(next(lines))
    return " ".join(out)

def collection(lines):
    items = []
    for line in lines:
        if line.startswith("item"):
            item = {}
            for inner in lines:
                if inner in ("end", "end>"):
                    break
                if "=" in inner:
                    key, val = (s.strip() for s in inner.split("=", 1))
                    item[key] = value_of(val, lines)
            items.append(item)
            if inner == "end>":
                break
    return items

def value_of(val, lines):
    if val == "<>":
        return []
    if val == "<":
        return collection(lines)
    if val.startswith("("):
        out = [val[1:]]
        while not out[-1].endswith(")"):
            out.append(next(lines))
        out[-1] = out[-1][:-1]
        return "\n".join(literal(x) for x in out if x)
    if val.startswith("{"):
        block(val, lines, "}")
        return "<binary>"
    if val == "" or val.endswith("+"):
        chunks = [val.rstrip("+").strip()]
        while True:
            nxt = next(lines)
            chunks.append(nxt.rstrip("+").strip())
            if not nxt.endswith("+"):
                return "".join(literal(c) for c in chunks if c)
    return literal(val)

def parse_dfm(text):
    lines = (l.strip() for l in text.splitlines())
    stack, comps = [], []
    for line in lines:
        m = OBJ.match(line)
        if m:
            comp = {"kind": m[1].lower(), "name": m[2] or "", "class": m[3],
                    "parent": stack[-1]["name"] if stack else None, "props": {}, "events": {}}
            owner = next((c["name"] for c in stack if c["class"].lower() == "tfrxreport"), None)
            if owner is not None:
                comp["report"] = owner
            comps.append(comp)
            stack.append(comp)
        elif line == "end" and stack:
            stack.pop()
        elif "=" in line and stack:
            key, val = (s.strip() for s in line.split("=", 1))
            target = "events" if re.match(r"On[A-Z]", key.split(".")[-1]) else "props"
            stack[-1][target][key] = value_of(val, lines)
    return comps

def script_signals(ref, script):
    for no, line in enumerate(script.splitlines(), 1):
        code = line.strip()
        kinds = [k for k, rx in SIGNALS.items() if re.search(rx, code, re.I)]
        if code and not code.startswith("//") and kinds:
            yield {"ref": f"{ref}:script:{no}", "kinds": kinds, "method": "FastReport script", "code": code}

def report_object(name, cls, attrs):
    text = next((attrs[k] for k in ("Text", "Memo.UTF8W", "Memo.Strings") if k in attrs), "")
    return {"name": name, "class": cls, "text": text,
            "data_field": attrs.get("DataField", ""), "visible": attrs.get("Visible", ""),
            "events": {k: v for k, v in attrs.items() if re.match(r"On[A-Z]", k) and v}}

def embedded_report(form, rel, comps, name):
    comp = next(c for c in comps if c["name"] == name and c["class"].lower() == "tfrxreport")
    props = comp["props"]
    return {"id": f"{form}_{name}", "source": rel, "kind": "embedded",
            "datasets": [d.get("DataSetName") or d.get("DataSet", "") for d in props.get("Datasets", [])],
            "script": props.get("ScriptText.Strings", ""),
            "objects": [report_object(c["name"], c["class"], {**c["props"], **c["events"]})
                        for c in comps if c.get("report") == name]}

def fr3_report(path, rel):
    top = ET.fromstring(path.read_bytes())
    return {"id": re.sub(r"[^\w]+", "_", rel[:-4]), "source": rel, "kind": "fr3",
            "datasets": [i.get("DataSetName") or i.get("DataSet", "")
                         for d in top.iter("Datasets") for i in d],
            "script": next((v for k, v in top.attrib.items() if k.startswith("ScriptText")), ""),
            "objects": [report_object(e.get("Name"), e.tag, e.attrib)
                        for e in top.iter() if e is not top and e.get("Name") and e.tag.startswith("Tfrx")]}

def files(root, *suffixes):
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in suffixes and not SKIP & {x.lower() for x in p.parts}:
            yield p

def scan(root, out):
    root = Path(root).resolve()
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    forms, problems, signals, bases = [], [], [], {}
    listed, reports = set(), []
    for p in files(root, ".dpr", ".dpk"):
        listed |= {Path(x.replace("\\", "/")).stem.lower() for x in re.findall(r"\bin\s+'([^']+)'", read(p))}
    for p in files(root, ".pas", ".dpr", ".inc"):
        rel, method = p.relative_to(root).as_posix(), ""
        text = read(p)
        bases.update(re.findall(r"\b(T\w+)\s*=\s*class\s*\(\s*([\w.]+)", text))
        for no, line in enumerate(text.splitlines(), 1):
            code = line.strip()
            m = re.match(r"(?:class\s+)?(?:procedure|function|constructor|destructor)\s+(\w+\.[\w.]+)", code, re.I)
            if m:
                method = m[1]
            if not code or code.startswith("//"):
                continue
            kinds = [k for k, rx in SIGNALS.items() if re.search(rx, code, re.I)]
            if kinds:
                signals.append({"ref": f"{rel}:{no}", "kinds": kinds, "method": method, "code": code})
    for p in files(root, ".dfm", ".fmx"):
        rel = p.relative_to(root).as_posix()
        head = p.read_bytes()[:4]
        if head.startswith((b"\xff\x0a\x00", b"TPF0")):
            problems.append({"file": rel, "error": "binary DFM, convert to text"})
            continue
        try:
            comps = parse_dfm(read(p))
            top = comps[0]
        except (StopIteration, IndexError):
            problems.append({"file": rel, "error": "parse failed, read manually"})
            continue
        for name in [c["name"] for c in comps if c["class"].lower() == "tfrxreport"]:
            reports.append(embedded_report(top["name"], rel, comps, name))
        comps = [c for c in comps if "report" not in c]
        forms.append({"file": rel, "form": top["name"], "class": top["class"],
                      "base_class": bases.get(top["class"]),
                      "in_project": p.stem.lower() in listed, "components": comps})
    for p in files(root, ".fr3"):
        rel = p.relative_to(root).as_posix()
        try:
            reports.append(fr3_report(p, rel))
        except ET.ParseError:
            problems.append({"file": rel, "error": "unreadable .fr3, inspect manually"})
    for r in reports:
        signals.extend(script_signals(f"{r['source']}:{r['id']}" if r["kind"] == "embedded" else r["source"], r["script"]))
    out = Path(out)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for name, data in (("formmap.json", {"forms": forms, "reports": reports, "problems": problems}), ("signals.json", signals)):
        (raw / name).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"forms={len(forms)} components={sum(len(f['components']) for f in forms)} "
          f"reports={len(reports)} signals={len(signals)} problems={len(problems)}")
    for x in problems:
        print(f"  PROBLEM {x['file']}: {x['error']}")

def doc_labels(components):
    """Caption/label yang dilihat pengguna pada form."""
    labels = set()
    for c in components:
        for key in ("Caption", "Text"):
            val = c["props"].get(key)
            if not isinstance(val, str):
                continue
            val = val.replace("&", "").strip()
            if len(val) >= 2 and val not in {"-", "..."}:
                labels.add(val)
    return labels

def quoted_messages(code):
    return [m.replace("''", "'").strip() for m in re.findall(r"'((?:[^']|''){3,})'", code)]

def unit_messages(signals):
    """Pesan validasi per unit, diambil dari baris sinyal validasi."""
    by_unit = {}
    for s in signals:
        if "validation" in s["kinds"]:
            stem = Path(s["ref"].split(":", 1)[0]).stem.lower()
            by_unit.setdefault(stem, set()).update(quoted_messages(s["code"]))
    return by_unit

def pct(hit, total):
    return f"{100 * hit // total}%" if total else "-"

def raw_file(out, name):
    raw = Path(out) / "raw" / name
    return raw if raw.exists() else Path(out) / name

def _batch_key(v):
    m = re.search(r"(\d+)", v)
    return int(m.group(1)) if m else 10**6

def _prio_key(v):
    m = re.search(r"(\d+)", v)
    return int(m.group(1)) if m else 10**6

def sortmap(out):
    """Urutkan baris feature-map.md secara fisik: Batch lalu Priority; TIDAK AKTIF di bawah."""
    p = Path(out) / "feature-map.md"
    if not p.exists():
        sys.exit(f"{p} tidak ada — jalankan plan dulu")
    lines = read(p).splitlines()
    first = next((i for i, l in enumerate(lines) if l.strip().startswith("|")), None)
    if first is None or first + 1 >= len(lines):
        sys.exit(f"{p}: tabel tidak ditemukan")
    end = first
    while end < len(lines) and lines[end].strip().startswith("|"):
        end += 1
    header, sep, body = lines[first], lines[first + 1], lines[first + 2:end]
    def key(line):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells += [""] * (7 - len(cells))
        inactive = "TIDAK AKTIF" in cells[6].upper()
        return (1 if inactive else 0, _batch_key(cells[4]), _prio_key(cells[5]))
    rows = sorted(body, key=key)
    new = lines[:first] + [header, sep] + rows + lines[end:]
    if new != lines:
        p.write_text("\n".join(new) + "\n", encoding="utf-8")
    print(f"sorted {p}: {len(rows)} baris (Batch lalu Priority; TIDAK AKTIF di bawah)")
    return 0

STOPWORDS = {"kn", "ui", "form", "halaman", "data", "master", "dan", "atau", "di", "ke",
             "dari", "untuk", "yang", "dengan", "pada", "dalam", "baru", "kelola",
             "pengelolaan", "tampilan", "layar", "aplikasi", "ini", "itu"}

def _clean_caption(v):
    v = re.sub(r"&", "", str(v or ""))
    v = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", v)
    v = re.sub(r"\s+", " ", v).strip(" -_.,:/")
    return v

def _tokens(v):
    return [w for w in re.findall(r"[a-z0-9]+", str(v or "").lower())
            if len(w) >= 3 and w not in STOPWORDS]

def _human_name(name):
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(name))
    s = re.sub(r"[_\-.]+", " ", s).lower()
    return _clean_caption(re.sub(r"^(uf|fm|frm|f|dp|dm)\s+", "", s).strip())

def _queries_for(title, name, extra_caps):
    out = []
    def add(q):
        q = _clean_caption(q)
        if len(q) >= 3 and q.lower() not in {x.lower() for x in out}:
            out.append(q)
    add(title)
    words = _tokens(title)
    if len(words) >= 1:
        add(" ".join(words[:3]))
    add(_human_name(name))
    for cap in extra_caps:
        add(cap)
    return out[:4]

def queries(out):
    """Hasilkan kandidat query Dokumentasi UI per form/report -> raw/ui-queries.json."""
    out = Path(out)
    inv = json.loads(raw_file(out, "formmap.json").read_text(encoding="utf-8"))
    features, idx = [], 0
    for f in inv["forms"]:
        idx += 1
        comps = f.get("components", [])
        form_props = comps[0]["props"] if comps and comps[0]["name"] == f["form"] else {}
        title = _clean_caption(form_props.get("Caption", ""))
        extra = []
        for c in comps:
            if c.get("class", "").lower() in {"tlabel", "tstatictext", "tcxlabel", "ttab"}:
                cap = _clean_caption(c.get("props", {}).get("Caption") or c.get("props", {}).get("Text", ""))
                if len(cap) >= 3 and cap not in extra:
                    extra.append(cap)
        qs = _queries_for(title, f["form"], extra)
        features.append({"id": f"F{idx:02d}", "folder": "forms", "name": f["form"],
                         "title": title or _human_name(f["form"]), "queries": qs})
    for r in inv["reports"]:
        idx += 1
        title = _human_name(str(r["id"]).split(":")[-1])
        qs = _queries_for(title, str(r["id"]), [])
        features.append({"id": f"F{idx:02d}", "folder": "reports", "name": r["id"],
                         "title": title, "queries": qs})
    dest = out / "raw" / "ui-queries.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps({"features": features}, indent=1, ensure_ascii=False), encoding="utf-8")
    for x in features:
        print(f"{x['id']} {x['folder']}/{x['name']} | " + " ; ".join(x["queries"]))
    print(f"wrote {dest} features={len(features)}")
    return 0

def _atlas_items(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    stack = [data]
    items = []
    while stack:
        cur = stack.pop(0)
        if isinstance(cur, list):
            stack.extend(cur)
        elif isinstance(cur, dict):
            if "meta" in cur or "type" in cur:
                items.append(cur)
            elif "items" in cur and isinstance(cur["items"], list):
                stack.extend(cur["items"])
    return items

def ui_doc_check(out, program, atlas_path=None, apply=False):
    """Cocokkan kandidat query ke hasil atlas_search Dokumentasi UI; tandai TIDAK AKTIF bila tak ketemu."""
    out = Path(out)
    qpath = out / "raw" / "ui-queries.json"
    if not qpath.exists():
        sys.exit(f"{qpath} tidak ada — jalankan queries dulu")
    apath = Path(atlas_path) if atlas_path else out / "raw" / "atlas-ui.json"
    if not apath.exists():
        sys.exit(f"{apath} tidak ada — simpan hasil atlas_search (JSON) ke sana dulu")
    features = json.loads(qpath.read_text(encoding="utf-8"))["features"]
    prog = program.strip().lower()
    screens, seen = [], set()
    for it in _atlas_items(apath):
        meta = it.get("meta") or {}
        if it.get("type") != "ui" or str(meta.get("program_name", "")).strip().lower() != prog:
            continue
        num = meta.get("screenshot_number") or str(it.get("refId", "")).replace("KN UI ", "")
        if not num or num in seen:
            continue
        seen.add(num)
        snippet = str(it.get("snippet", ""))
        screens.append({
            "number": num, "ui_name": str(meta.get("ui_name") or ""), "title": str(it.get("title", "")),
            "snippet": snippet, "location": meta.get("location") or "",
            "inactive": "tidak digunakan" in snippet.lower(),
        })
    screens.sort(key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s["number"])])
    lines = ["# Dokumentasi UI — " + program, "",
             "Sumber: hasil `atlas_search` (types=ui) — aktif tanpa penanda; `TIDAK DIPAKAI` = sudah ditandai tidak digunakan di Atlas.", "",
             "| No | Screenshot | UI Name | Status | Lokasi | Catatan |", "|---|---|---|---|---|---|"]
    for i, s in enumerate(screens, 1):
        note = s["title"].replace("|", "/") + " — " + s["snippet"].replace("|", "/")
        lines.append(f"| {i:<2} | {s['number']} | {s['ui_name']} | "
                     f"{'TIDAK DIPAKAI' if s['inactive'] else 'AKTIF'} | {s['location']} | {note[:220]} |")
    (out / "raw" / "ui-doc.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    result = {}  # feature name -> (label, match numbers, note)
    for f in features:
        ftoks = set(_tokens(f["title"]) + _tokens(_human_name(f["name"])))
        for q in f["queries"]:
            ftoks |= set(_tokens(q))
        exact, strong, weak = [], [], []
        for s in screens:
            if s["inactive"]:
                continue
            utoks = set(_tokens(s["ui_name"])) | set(_tokens(s["title"].replace("KN UI", "")))
            uname = _clean_caption(s["ui_name"]).lower()
            if not utoks:
                continue
            if any(_clean_caption(q).lower() == uname for q in f["queries"] if q):
                exact.append(s)
            elif utoks <= ftoks and len(utoks) >= 2:
                strong.append(s)
            elif len(utoks & ftoks) >= 2:
                strong.append(s)
            elif len(utoks & ftoks) == 1:
                weak.append(s)
        if exact or strong:
            hits = exact or strong
            result[f["name"]] = ("COCOK", [h["number"] for h in hits],
                                 "UI: " + "; ".join(f"KN UI {h['number']} {h['ui_name']}" for h in hits[:3]))
        elif weak:
            result[f["name"]] = ("MIRIP", [h["number"] for h in weak],
                                 "Cek manual: " + "; ".join(f"KN UI {h['number']} {h['ui_name']}" for h in weak[:3]))
        else:
            qs = ", ".join(f["queries"][:3])
            result[f["name"]] = ("TIDAK KETEMU", [], f"Tidak ditemukan di Dokumentasi UI ({qs})")

    counts = {"COCOK": 0, "MIRIP": 0, "TIDAK KETEMU": 0}
    for f in features:
        label, nums, note = result[f["name"]]
        counts[label] += 1
        print(f"{f['id']} {f['name']:<32} {label:<13} {note}")

    if apply:
        fpath = out / "feature-map.md"
        if not fpath.exists():
            sys.exit(f"{fpath} tidak ada — jalankan plan dulu")
        lines = fpath.read_text(encoding="utf-8").splitlines()
        changed = 0
        for i, line in enumerate(lines):
            if not line.strip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 8 or cells[2] not in result:
                continue
            label, nums, note = result[cells[2]]
            status, notes = cells[6], cells[7]
            if label == "TIDAK KETEMU":
                if "TIDAK AKTIF" not in status.upper():
                    cells[4] = cells[4] if cells[4] in ("", "-") else cells[4]
                    cells[6] = "TIDAK AKTIF"
                    cells[7] = note
                cells[4], cells[5] = "-", "-"
            elif label == "COCOK":
                if "TIDAK AKTIF" in status.upper():
                    cells[6] = "TODO"
                cells[7] = (notes + "; " + note) if notes and note not in notes else note
            elif label == "MIRIP":
                if "TIDAK AKTIF" in status.upper():
                    cells[6] = "TODO"
                if note not in notes:
                    cells[7] = (notes + "; " + note) if notes else note
            new = "| " + " | ".join(cells) + " |"
            if new != line:
                lines[i] = new
                changed += 1
        fpath.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"applied to {fpath}: {changed} baris berubah")
    print("ringkasan: " + " | ".join(f"{k}={v}" for k, v in counts.items()) +
          (" | MIRIP perlu cek manual / open-questions.md" if counts["MIRIP"] else ""))
    return 0

def inactive_features(out):
    """Form/report yang ditandai TIDAK AKTIF di feature-map.md tidak wajib punya dokumen."""
    p = Path(out) / "feature-map.md"
    if not p.exists():
        return set()
    names = set()
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 7 and cells[2] and "TIDAK AKTIF" in cells[6].upper():
            names.add(cells[2])
    return names

def status(out):
    """Metrik cakupan ringan: petunjuk mencari celah, bukan gate. Dokumen form
    dicocokkan lewat baris `**Form sumber:**` di header (fallback: nama form di teks)."""
    out = Path(out)
    inv = json.loads(raw_file(out, "formmap.json").read_text(encoding="utf-8"))
    signals = json.loads(raw_file(out, "signals.json").read_text(encoding="utf-8"))
    messages = unit_messages(signals)
    inactive = inactive_features(out)
    items = [("forms", f["form"], f["file"], f) for f in inv["forms"]]
    items += [("reports", r["id"], r["source"], r) for r in inv["reports"]]
    rows, missing = [], []
    label_hit = label_all = msg_hit = msg_all = done = 0
    skipped = [f"{folder}/{name}" for folder, name, _, _ in items if name in inactive]
    items = [it for it in items if it[1] not in inactive]
    form_docs = []
    fdir = out / "forms"
    if fdir.is_dir():
        form_docs = [(p, read(p)) for p in sorted(fdir.glob("*.md"))]

    def find_form_doc(form):
        """Cari dokumen form lewat `**Form sumber:**` di header; fallback: nama form muncul di teks."""
        explicit = re.compile(r"(?im)^\*\*form sumber:\*\*\s*`?" + re.escape(form) + r"`?\s*$")
        token = re.compile(r"(?<![\w])" + re.escape(form) + r"(?![\w])", re.I)
        for p, text in form_docs:
            if explicit.search(text):
                return p
        for p, text in form_docs:
            if token.search(text):
                return p
        return None

    for folder, name, source, item in items:
        doc = find_form_doc(name) if folder == "forms" else out / folder / f"{name}.md"
        if doc is None or not doc.exists():
            missing.append(f"forms/<NAMA_FITUR>.md ({name})" if folder == "forms" else f"reports/{name}.md")
            rows.append(f"  {folder:<8} {name:<30} belum ada dokumen")
            continue
        done += 1
        text = read(doc)
        labels = doc_labels(item["components"]) if folder == "forms" else set()
        msgs = messages.get(Path(source).stem.lower(), set())
        lh = sum(1 for x in labels if x in text)
        mh = sum(1 for x in msgs if x in text)
        label_hit, label_all = label_hit + lh, label_all + len(labels)
        msg_hit, msg_all = msg_hit + mh, msg_all + len(msgs)
        rows.append(f"  {folder:<8} {doc.stem:<30} label {pct(lh, len(labels)):<5} "
                    f"pesan {pct(mh, len(msgs)):<5} ({lh}/{len(labels)} label, {mh}/{len(msgs)} pesan)")
    print("\n".join(rows))
    print(f"dokumen {done}/{len(items)} ({pct(done, len(items))}) | "
          f"label {pct(label_hit, label_all)} ({label_hit}/{label_all}) | "
          f"pesan {pct(msg_hit, msg_all)} ({msg_hit}/{msg_all})")
    if skipped:
        print(f"TIDAK AKTIF dilewati (tidak didokumentasikan): {len(skipped)} — {', '.join(skipped)}")
    if missing:
        print("belum ada dokumen: " + ", ".join(missing[:20]) + (" ..." if len(missing) > 20 else ""))
    print("Angka ini petunjuk, bukan gate: buka ulang source untuk angka yang rendah.")
    return 0

def outline(path, minimum=0):
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    lines = read(p).splitlines()
    impl = next((i for i, l in enumerate(lines, 1) if l.strip().lower().startswith("implementation")), 0)
    rx = re.compile(r"^\s*(?:class\s+)?(?:procedure|function|constructor|destructor)\s+([\w.]+)", re.I)
    heads = [(no, m[1]) for no, line in enumerate(lines, 1) if no > impl and (m := rx.match(line))]
    print(f"{p.name}: {len(lines)} lines, {len(heads)} routines (implementation section)")
    big = 0
    for idx, (start, name) in enumerate(heads):
        end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else len(lines)
        size = end - start + 1
        if size < minimum:
            continue
        if size > 400:
            big += 1
        print(f"{start:>5}-{end:<5} {size:>5}  {name}{'  <-- read in slices' if size > 400 else ''}")
    print(f"routines over 400 lines: {big}. Read only the handlers the .dfm names; slice the huge ones.")
    return 0

def plan(out, force=False):
    out = Path(out)
    inv = json.loads(raw_file(out, "formmap.json").read_text(encoding="utf-8"))
    target = out / "feature-map.md"
    if target.exists() and not force:
        print(f"{target} already exists; use --force to regenerate")
        return 0
    rows, idx = [], 0
    for f in inv["forms"]:
        idx += 1
        rows.append(f"| F{idx:02d} |  | {f['form']} | {f['file']} |  |  | TODO |  |")
    for r in inv["reports"]:
        idx += 1
        rows.append(f"| F{idx:02d} |  | {r['id']} | {r['source']} |  |  | TODO |  |")
    text = "\n".join([
        "# Feature Map",
        "",
        "Generated by `formmap.py plan`. Fill Fitur/Area, Batch, Priority; update Status after each form doc.",
        "Map controls order only, never scope: every Delphi form/report has a row; only features active in Knitto Atlas Dokumentasi UI are documented.",
        "Mark rows absent from Dokumentasi UI as `TIDAK AKTIF` with a note (no doc); `status` skips them.",
        "",
        "| ID | Fitur/Area | Form/Report | File | Batch | Priority | Status | Notes |",
        "|----|------------|-------------|------|-------|----------|--------|-------|",
        *rows,
        "",
    ])
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target} rows={len(rows)}")
    return 0

GLOBAL_DOCS = ["app-flow.md", "access-matrix.md", "navigation.md", "open-questions.md",
               "feature-map.md", "progress.md", "semantik-ui-mapping.md"]

def _headers(text):
    return re.findall(r"(?m)^## .+$", text)

def _split_sections(text):
    parts = re.split(r"(?m)(?=^## )", text)
    return parts

def append_section(target, header, fragment_path):
    target = Path(target)
    frag = Path(fragment_path).read_text(encoding="utf-8") if fragment_path else ""
    frag = frag.strip("\n")
    if not frag.startswith("## "):
        frag = f"{header}\n\n{frag}"
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(frag + "\n", encoding="utf-8")
        print(f"created {target} with section {header}")
        return 0
    text = target.read_text(encoding="utf-8")
    before_headers = _headers(text)
    parts = _split_sections(text)
    replaced = False
    out = []
    for part in parts:
        m = re.match(r"## .+", part)
        if m and m.group(0).strip() == header.strip():
            out.append(frag + "\n")
            replaced = True
        else:
            out.append(part)
    if not replaced:
        sep = "" if text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
        out.append(f"{sep}{frag}\n")
    new_text = "".join(out)
    # Guard: every pre-existing header must survive; total lines must not shrink.
    lost = [h for h in before_headers if h not in _headers(new_text)]
    if lost:
        sys.exit(f"append aborted: section hilang: {lost}")
    if new_text.count("\n") < text.count("\n"):
        sys.exit("append aborted: hasil menyusut dari file asal")
    target.write_text(new_text, encoding="utf-8")
    print(f"{'replaced' if replaced else 'appended'} {header} in {target} ({new_text.count(chr(10))} lines)")
    return 0

def snapshot(out):
    out = Path(out)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    data = {}
    for name in GLOBAL_DOCS:
        p = out / name
        if p.exists():
            text = p.read_text(encoding="utf-8", errors="replace")
            data[name] = {"lines": text.count("\n") + (0 if text.endswith("\n") or not text else 1),
                          "bytes": len(text.encode("utf-8")), "headers": _headers(text)}
    dest = raw / "snapshot.json"
    dest.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"snapshot: {len(data)} global docs -> {dest}")
    return 0

def verify(out):
    out = Path(out)
    raw_file_path = out / "raw" / "snapshot.json"
    if not raw_file_path.exists():
        sys.exit(f"{raw_file_path} tidak ada — jalankan snapshot sebelum batch")
    snap = json.loads(raw_file_path.read_text(encoding="utf-8"))
    problems = []
    for name, info in snap.items():
        p = out / name
        if not p.exists():
            problems.append(f"{name}: hilang")
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        lines = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        if lines < info["lines"]:
            problems.append(f"{name}: menyusut {info['lines']} -> {lines} baris")
        for h in info["headers"]:
            if h not in text:
                problems.append(f"{name}: section hilang: {h}")
    if problems:
        print("VERIFY FAILED:")
        for x in problems:
            print(f"  {x}")
        return 1
    print(f"verify OK: {len(snap)} global docs intact vs snapshot")
    return 0

def controls_cmd(path):
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    comps = parse_dfm(read(p))
    skip_classes = {"tuniqquery", "tunidatasource", "tcxstylerepository", "tcxstyle", "tdatasource"}
    print(f"{p.name}: {len(comps)} components (compact: caption/visible/enabled/events/grid columns)")
    for c in comps:
        cls = c["class"]
        if cls.lower() in skip_classes:
            continue
        props = c["props"]
        bits = []
        cap = props.get("Caption") or props.get("Text")
        if cap:
            bits.append(f"caption={cap!r}")
        if props.get("Visible") in ("False", "0"):
            bits.append("Visible=False")
        if props.get("Enabled") in ("False", "0"):
            bits.append("Enabled=False")
        if "Column" in cls:
            field = props.get("DataBinding.FieldName", "")
            bits.append(f"field={field}")
            if not props.get("Caption"):
                bits.append(f"[no Caption -> tampil: {field}]")
        ev = " ".join(f"{k}={v}" for k, v in sorted(c["events"].items()) if v)
        line = f"  {c['name']:<42} {cls}"
        if bits:
            line += " | " + "; ".join(bits)
        if ev:
            line += f" | {ev}"
        print(line)
    return 0

MSG_RX = re.compile(r"(ShowMessage|MessageDlg|MessageBox|CreateMessageDialog|mymessage|CustomMessage|ShowMsg)", re.I)

def _literal_template(expr):
    segs = re.findall(r"'((?:[^']|'')*)'", expr)
    if not segs:
        return None
    joined = "' + <expr> + '".join(s.replace("''", "'") for s in segs)
    return "'" + joined + "'" if len(segs) > 1 else f"'{segs[0].replace(chr(39)*2, chr(39))}'"

def strings_cmd(path):
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    lines = read(p).splitlines()
    print(f"{p.name}: user-visible string literals (message/dialog/excel-header/caption-assign)")
    hits = 0
    for no, raw in enumerate(lines, 1):
        line = raw.strip()
        is_msg = bool(MSG_RX.search(line))
        is_excel = bool(re.search(r"\.\s*Cells\s*\[.*\]\s*:=", line, re.I)) and "'" in line
        is_caption = bool(re.search(r"\.Caption\s*:=", line)) and "'" in line
        if not (is_msg or is_excel or is_caption):
            continue
        tmpl = _literal_template(line)
        if tmpl is None:
            continue
        hits += 1
        print(f"  {no:>5} {tmpl}")
    print(f"total: {hits}")
    return 0

def _routines(lines):
    impl = next((i for i, l in enumerate(lines, 1) if l.strip().lower().startswith("implementation")), 0)
    rx = re.compile(r"^\s*(?:class\s+)?(?:procedure|function|constructor|destructor)\s+([\w.]+)", re.I)
    heads = [(no, m[1]) for no, line in enumerate(lines, 1) if no > impl and (m := rx.match(line))]
    out = []
    for idx, (start, name) in enumerate(heads):
        end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else len(lines)
        out.append((name, start, end, lines[start - 1:end]))
    return out

def _skeleton(body):
    toks = []
    for ln in body[1:]:
        ln = re.sub(r"//.*$", "", ln)
        ln = re.sub(r"'(?:[^']|'')*'", "'<s>'", ln)
        ln = re.sub(r"\b\d+(\.\d+)?\b", "<n>", ln)
        toks.extend(re.findall(r"[A-Za-z_]\w*|<s>|<n>|[^\s\w]", ln))
    return toks

def dupes_cmd(path):
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    routines = _routines(read(p).splitlines())
    skels = [(name, start, end, _skeleton(body)) for name, start, end, body in routines]
    print(f"{p.name}: {len(routines)} routines; near-duplicate groups (Jaccard >= 0.75 on skeleton tokens)")
    used = set()
    groups = 0
    for i in range(len(skels)):
        if i in used:
            continue
        group = [i]
        si = set(skels[i][3])
        if len(si) < 8:
            continue
        for j in range(i + 1, len(skels)):
            if j in used:
                continue
            sj = set(skels[j][3])
            if len(sj) < 8:
                continue
            inter = len(si & sj)
            union = len(si | sj) or 1
            if inter / union >= 0.75:
                group.append(j)
        if len(group) > 1:
            groups += 1
            for k in group:
                used.add(k)
            print(f"  group {groups}:")
            for k in sorted(group, key=lambda x: skels[x][1]):
                n, s, e, _ = skels[k]
                print(f"    {s:>5}-{e:<5} ({e-s+1:>4} lines) {n}")
    if not groups:
        print("  (no near-duplicate groups)")
    print("Read one exemplar fully; for the rest read only differing literals (see: strings).")
    return 0

def refs_cmd(symbol, root):
    root = Path(root)
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    rx = re.compile(r"\b" + re.escape(symbol) + r"\b")
    hits = 0
    for p in files(root, ".pas", ".dpr", ".inc", ".dfm"):
        try:
            lines = read(p).splitlines()
        except Exception:
            continue
        for no, line in enumerate(lines, 1):
            if rx.search(line):
                hits += 1
                snippet = line.strip()[:160]
                print(f"{p.relative_to(root).as_posix()}:{no}: {snippet}")
    print(f"refs {symbol}: {hits} hit(s) under {root}")
    return 0

def xtouch_cmd(form, root):
    """Cross-form component touches: Visible/Enabled/ReadOnly/Caption/Align/geometry
    assignments other units make to <form>.<Component>, plus this form's own-unit
    assignments. Pre-show manipulation by an opener (e.g. login setting panel
    visibility before Show) is invisible from the form's own unit alone. Layout
    props (Align/Width/Height/Top/Left/Anchors/Dock/Constraints/Client*) matter:
    role code can resize/move an opaque panel to cover controls (masking = access
    rule); pure geometry that covers no interactive control is a layout effect."""
    root = Path(root).resolve()
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    own_unit = None
    dfm_rx = re.compile(r"^object\s+" + re.escape(form) + r"\s*:", re.I | re.M)
    for p in files(root, ".dfm"):
        try:
            if dfm_rx.search(read(p)):
                cand = p.with_suffix(".pas")
                own_unit = cand if cand.is_file() else None
                break
        except Exception:
            continue
    props = (r"(Visible|Enabled|ReadOnly|Caption|Align|Width|Height|Top|Left"
             r"|Anchors|Dock|Constraints|ClientHeight|ClientWidth)")
    cross_rx = re.compile(r"\b" + re.escape(form) + r"\s*\.\s*(\w+)\s*\.\s*" + props + r"\s*:=", re.I)
    own_rx = re.compile(r"^\s*(\w+)\s*\.\s*" + props + r"\s*:=", re.I)
    proc_rx = re.compile(r"^\s*(procedure|function)\s+([\w.]+)", re.I)
    cross, own = [], []
    for p in files(root, ".pas", ".dpr", ".inc"):
        try:
            lines = read(p).splitlines()
        except Exception:
            continue
        is_own = own_unit is not None and p.resolve() == own_unit.resolve()
        proc = "?"
        for no, line in enumerate(lines, 1):
            m = proc_rx.match(line)
            if m:
                proc = m.group(2)
            loc = f"{p.relative_to(root).as_posix()}:{no}"
            if is_own:
                if own_rx.match(line):
                    own.append(f"{loc} [{proc}] {line.strip()[:160]}")
            elif cross_rx.search(line):
                cross.append(f"{loc} {line.strip()[:160]}")
    own_name = own_unit.relative_to(root).as_posix() if own_unit else "(not found)"
    print(f"xtouch {form}: form unit = {own_name}")
    print(f"-- cross-form assignments ({len(cross)}) --")
    for h in cross:
        print(h)
    if not cross:
        print("  (none)")
    print(f"-- own-unit assignments ({len(own)}) --")
    for h in own:
        print(h)
    if not own:
        print("  (none)")
    print("Read only these slices. A role claim can come from direct control property touches OR from an opaque "
          "panel/container whose Visible/Align/Width/Height/Left/Top is changed for a role to cover controls "
          "(check overlap with `formmap.py overlays <form.dfm>`; later DFM controls sit above earlier ones). "
          "Pure geometry/spacer changes that cover no interactive control are layout effects, not access rules.")
    return 0

def _int(v, default=0):
    try:
        return int(float(str(v).strip()))
    except Exception:
        return default

def overlays_cmd(path):
    """Find blank opaque panels/containers without children that overlap controls
    listed before them (candidate masks hiding buttons/fields; later DFM entries
    render in front of earlier ones). Role code that shows/resizes such a panel
    over controls implements a role access rule, not a spacer/layout effect."""
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    comps = parse_dfm(read(p))
    children = {}
    for c in comps:
        if c.get("parent"):
            children.setdefault(c["parent"], []).append(c["name"])
    mask_classes = {"tpanel", "tshape", "tbevel", "timage", "tgroupbox"}
    print(f"overlays {p.name}: {len(comps)} components (blank-panel overlap candidates)")
    found = 0
    for i, c in enumerate(comps):
        if c["class"].lower() not in mask_classes or children.get(c["name"]):
            continue
        props = c["props"]
        if not all(k in props for k in ("Left", "Top", "Width", "Height")):
            continue
        x, y = _int(props.get("Left")), _int(props.get("Top"))
        w, h = _int(props.get("Width")), _int(props.get("Height"))
        if w <= 0 or h <= 0:
            continue
        parent = c.get("parent")
        hits = []
        for s in comps[:i]:
            if s.get("parent") != parent:
                continue
            sp = s["props"]
            if not all(k in sp for k in ("Left", "Top", "Width", "Height")):
                continue
            sx, sy = _int(sp.get("Left")), _int(sp.get("Top"))
            sw, sh = _int(sp.get("Width")), _int(sp.get("Height"))
            ix = min(x + w, sx + sw) - max(x, sx)
            iy = min(y + h, sy + sh) - max(y, sy)
            if sw <= 0 or sh <= 0 or ix <= 0 or iy <= 0:
                continue
            cap = sp.get("Caption") or sp.get("Text") or ""
            label = f" '{cap}'" if cap else ""
            hid = " [design Visible=False]" if str(sp.get("Visible", "")).lower() in ("false", "0") else ""
            hits.append(f"{s['name']} ({s['class']}{label}; overlap {ix}x{iy}; listed before{hid})")
        if not hits:
            continue
        found += 1
        cap = str(props.get("Caption") or props.get("Text") or "").strip()
        blank = not cap or cap == c["name"]
        flags = []
        if blank:
            flags.append("blank/own-name caption -> mask candidate")
        else:
            flags.append(f"caption={cap!r}")
        if str(props.get("Visible", "")).lower() in ("false", "0"):
            flags.append("Visible=False design")
        print(f"  {c['name']} ({c['class']}) parent={parent} rect=({x},{y} {w}x{h}) "
              f"no-children | " + "; ".join(flags))
        for hline in hits:
            print(f"    overlaps earlier: {hline}")
    if not found:
        print("  (none)")
    print("Note: rect is design-time; apply runtime overrides from xtouch "
          "(alBottom/alTop spans parent width, alClient fills parent, alLeft/alRight spans parent height). "
          "A blank opaque panel shown/resized by a role check over controls = role access mask, not a spacer. "
          "DFM order: controls listed after a panel sit in front of it; earlier controls sit behind it.")
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("root"); s.add_argument("-o", "--out", default="product-mapping/output")
    c = sub.add_parser("status"); c.add_argument("out")
    p = sub.add_parser("plan"); p.add_argument("out"); p.add_argument("--force", action="store_true")
    sm = sub.add_parser("sortmap"); sm.add_argument("out")
    qy = sub.add_parser("queries"); qy.add_argument("out")
    uc = sub.add_parser("ui-doc-check"); uc.add_argument("out"); uc.add_argument("--program", required=True)
    uc.add_argument("--atlas"); uc.add_argument("--apply", action="store_true")
    o = sub.add_parser("outline"); o.add_argument("unit"); o.add_argument("--min", type=int, default=0)
    a1 = sub.add_parser("append"); a1.add_argument("target"); a1.add_argument("--header", required=True); a1.add_argument("--from", dest="fragment", required=True)
    sn = sub.add_parser("snapshot"); sn.add_argument("out")
    vf = sub.add_parser("verify"); vf.add_argument("out")
    ct = sub.add_parser("controls"); ct.add_argument("path")
    st = sub.add_parser("strings"); st.add_argument("path")
    du = sub.add_parser("dupes"); du.add_argument("path")
    rf = sub.add_parser("refs"); rf.add_argument("symbol"); rf.add_argument("root")
    xt = sub.add_parser("xtouch"); xt.add_argument("form"); xt.add_argument("root")
    ov = sub.add_parser("overlays"); ov.add_argument("path")
    a = ap.parse_args()
    if a.cmd == "plan":
        sys.exit(plan(a.out, a.force))
    if a.cmd == "sortmap":
        sys.exit(sortmap(a.out))
    if a.cmd == "queries":
        sys.exit(queries(a.out))
    if a.cmd == "ui-doc-check":
        sys.exit(ui_doc_check(a.out, a.program, a.atlas, a.apply))
    if a.cmd == "outline":
        sys.exit(outline(a.unit, a.min))
    if a.cmd == "status":
        sys.exit(status(a.out))
    if a.cmd == "append":
        sys.exit(append_section(a.target, a.header, a.fragment))
    if a.cmd == "snapshot":
        sys.exit(snapshot(a.out))
    if a.cmd == "verify":
        sys.exit(verify(a.out))
    if a.cmd == "controls":
        sys.exit(controls_cmd(a.path))
    if a.cmd == "strings":
        sys.exit(strings_cmd(a.path))
    if a.cmd == "dupes":
        sys.exit(dupes_cmd(a.path))
    if a.cmd == "refs":
        sys.exit(refs_cmd(a.symbol, a.root))
    if a.cmd == "xtouch":
        sys.exit(xtouch_cmd(a.form, a.root))
    if a.cmd == "overlays":
        sys.exit(overlays_cmd(a.path))
    sys.exit(scan(a.root, a.out))
