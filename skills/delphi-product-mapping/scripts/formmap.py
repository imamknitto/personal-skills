#!/usr/bin/env python3
"""scan: raw/formmap.json + raw/signals.json. plan: feature-map.md. sortmap: physical order
of feature-map.md by Batch then Priority. queries/ui-doc-check: match features to Knitto
Atlas Dokumentasi UI by KN UI number, title, opener button; list screens without a form. outline: routine line ranges
so large units are read in slices. status: light coverage numbers (a hint, not a gate).
append/snapshot/verify: guard global docs against overwrite. controls/strings/sql/dupes/refs/
xtouch/overlays: token-saving source extractors. Credentials and server
addresses are redacted everywhere; sql/strings mark routines no active code reaches."""
import argparse, bisect, functools, json, re, sys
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
        text = ""
        for x in filter(None, out):  # baris berakhiran + = satu string panjang yang dipotong Delphi
            text += literal(x[:-1].rstrip()) if x.endswith("' +") else literal(x) + "\n"
        return text.rstrip("\n")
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
            value = value_of(val, lines)
            if value and SECRET_KEY.search(key.split(".")[-1]):
                value = "[REDACTED]"
            elif isinstance(value, str):
                value = redact(value)
            stack[-1][target][key] = value
    return comps

SECRET_KEY = re.compile(r"(password|passwd|pwd|connectstring|connectionstring|username|user_name|apikey|secretkey|(?:^|\.)(?:server|servername|host|hostname))$", re.I)
SECRET_ASSIGN = re.compile(r"(\w*(?:password|passwd|pwd|secret|token|api_?key)\w*\s*:?=\s*)'(?:[^']|'')+'", re.I)
SECRET_CONN = re.compile(r"\b(password|pwd)=[^;'\s<(]+(?=[;'])", re.I)
SECRET_PART = re.compile(r"(^|[;'\n])(\s*(?:password|pwd|user[ _]?(?:id|name)|uid|server|host(?:name)?|data\s+source|address)\s*=)[^;'\n<]+(?=[;'\n]|$)", re.I)
SERVER_ASSIGN = re.compile(r"(\b(?:\w*(?:server|host)\w*|(?:\w+_)?ip)\s*:=\s*)'(?!127\.0\.0\.1')(?=[^']*\.)[^'\s]+'", re.I)
IPV4 = re.compile(r"(?<![\w.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?!\.?\d)")
VERSION_BEFORE = re.compile(r"(?:\bv|ver\w*)[\s.:=<>'\"(]*$", re.I)

def _hide_ip(m):
    """Alamat IP disamarkan; nomor versi (1.50.0.0, 'Versi 10.2.1.0') dan 127.0.0.1 tetap terbaca."""
    octets = [int(x) for x in m.groups()]
    if max(octets) > 255 or octets[0] < 10 or octets[0] == 127 or VERSION_BEFORE.search(m.string[max(0, m.start() - 20):m.start()]):
        return m[0]
    return "[REDACTED]"

def redact(text):
    """Buang nilai kredensial dan alamat server dari potongan kode sebelum ditulis/dicetak."""
    text = SECRET_CONN.sub(r"\1=[REDACTED]", SECRET_ASSIGN.sub(r"\1'[REDACTED]'", text))
    text = SERVER_ASSIGN.sub(r"\1'[REDACTED]'", SECRET_PART.sub(r"\1\2[REDACTED]", text))
    return IPV4.sub(_hide_ip, text)

@functools.lru_cache(maxsize=256)
def live(text):
    """Kosongkan komentar Pascal (//, { }, (* *)) tanpa menggeser baris/kolom; string dan {$...} utuh."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text[i] == "'":
            j = i + 1
            while j < n and text[j] not in "'\n":
                j += 1
            out.append(text[i:j + 1])
            i = j + 1
            continue
        if text.startswith("//", i):
            j = text.find("\n", i)
        elif text[i] == "{" and text[i + 1:i + 2] != "$":
            j = text.find("}", i) + 1
        elif text.startswith("(*", i):
            j = text.find("*)", i) + 2
            j = 0 if j == 1 else j
        else:
            out.append(text[i])
            i += 1
            continue
        j = j if j > 0 else n
        out.append(re.sub(r"[^\r\n]", " ", text[i:j]))
        i = j
    return "".join(out)

def split_top(expr, sep):
    """Pecah ekspresi pada pemisah di luar string dan kurung."""
    parts, depth, quoted, cur = [], 0, False, ""
    for ch in expr:
        if ch == "'":
            quoted = not quoted
        elif not quoted and ch in "([":
            depth += 1
        elif not quoted and ch in ")]":
            depth -= 1
        if ch == sep and not quoted and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return [p.strip() for p in parts + [cur]]

def until(text, start, stop):
    """Teks dari start sampai ')' pasangannya (stop=')') atau ';' akhir pernyataan (stop=';')."""
    depth, quoted = 0, False
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "'":
            quoted = not quoted
        elif quoted:
            continue
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            if depth == 0:
                return text[start:i]
            depth -= 1
        elif ch == ";" and depth <= 0:
            return text[start:i]
    return text[start:]

LIT = re.compile(r"(?:'(?:[^']|'')*'|#\d+|\s)+")
CAST = re.compile(r"(?:PChar|PWideChar|WideString|AnsiString|String|QuotedStr)\s*\((.*)\)", re.I | re.S)

def parts_of(expr):
    """[(True, teks literal) | (False, ekspresi)] dari ekspresi string Pascal."""
    out = []
    for p in split_top(expr, "+"):
        if not p:
            continue
        cast = CAST.fullmatch(p)
        if LIT.fullmatch(p):
            out.append((True, literal(p)))
        elif re.fullmatch(r"sLineBreak", p, re.I):
            out.append((True, "\n"))
        elif cast and not p.lower().startswith("quotedstr"):
            out.extend(parts_of(cast[1]))
        else:
            out.append((False, re.sub(r"\s+", " ", p)))
    return out

def template(parts):
    text = "".join(v if lit else f"<{v}>" for lit, v in parts)
    return re.sub(r"[\r\n]+", r"\\n", text)

def has_text(parts):
    return any(lit and v.strip() for lit, v in parts)

ROUTINE = re.compile(r"^[ \t]*(?:class[ \t]+)?(?:procedure|function|constructor|destructor)[ \t]+([\w.]+)", re.I | re.M)

def routines(code):
    """[(nama, awal, akhir)] posisi karakter tiap rutin di bagian implementation."""
    m = re.search(r"^\s*implementation\b", code, re.I | re.M)
    heads = [(h[1], h.start()) for h in ROUTINE.finditer(code, m.end() if m else 0)]
    return [(name, start, heads[i + 1][1] if i + 1 < len(heads) else len(code))
            for i, (name, start) in enumerate(heads)]

BLOCK = re.compile(r"'[^'\n]*'|\b(begin|case|try|asm|record|end|forward|external)\b", re.I)
KEEP = re.compile(r"\b(override|virtual|dynamic|message|export|stdcall|cdecl|safecall)\b", re.I)

def exits_first(body):
    """True bila seluruh isi rutin mati karena Exit di baris pertama."""
    stop = re.search(r"\bbegin\s+exit\s*;", body, re.I)
    return bool(stop) and re.search(r"\bbegin\b", body, re.I).start() == stop.start()

def routine_groups(code):
    """[[awal, akhir, nama...]] rutin terluar beserta rutin bersarang di dalamnya."""
    out, pending = [], 0
    for name, start, end in routines(code):
        if pending:
            out[-1][1] = end
            out[-1].append(name)
        else:
            out.append([start, end, name])
        pending, depth, body = pending + 1, 0, False
        for m in BLOCK.finditer(code, start, end):
            word = (m[1] or "").lower()
            if word in ("forward", "external"):
                pending -= depth == 0 and pending > 0
            elif word == "end" and depth:
                depth -= 1
                pending -= depth == 0 and body and pending > 0
            elif word and word != "end":
                body = word in ("begin", "asm") if depth == 0 else body
                depth += 1
            if word and not pending:  # sisanya (initialization, end.) bukan isi rutin ini
                out[-1][1] = m.end()
                break
    return out

@functools.lru_cache(maxsize=None)
def bare_code(path):
    """(kode aktif tanpa komentar/judul rutin/isi string, nama rutin yang dideklarasikan)."""
    code = live(read(path))
    names = {m[1].split(".")[-1].lower() for m in ROUTINE.finditer(code)}
    if not re.search(r"\bMethod(ByName|Address)\b", code, re.I):
        code = re.sub(r"'[^'\n]*'", lambda m: " " * len(m[0]), code)
    return ROUTINE.sub(lambda m: " " * len(m[0]), code), names

@functools.lru_cache(maxsize=None)
def mentions(path):
    """(nama yang disebut file ini, bagian yang memakai titik/inherited, rutin yang dideklarasikan unitnya)."""
    form = path.suffix.lower() in (".dfm", ".fmx")
    unit = path.with_suffix(".pas") if form else path
    body, declared = bare_code(unit) if unit.is_file() else ("", set())
    if form:
        return {n.lower() for n in re.findall(r"=\s*(\w+)\s*$", read(path), re.M)}, set(), declared
    dotted = {n.lower() for n in re.findall(r"(?:\.|\binherited)\s*([A-Za-z_]\w*)", body, re.I)}
    return {n.lower() for n in re.findall(r"[A-Za-z_]\w*", body)}, dotted, declared

@functools.lru_cache(maxsize=None)
def project_files(folder):
    """File Delphi di project yang memuat folder ini (dicari dari .dpr/.dpk terdekat ke atas)."""
    root = next((d for d in [folder, *folder.parents][:4] if any(d.glob("*.dpr")) or any(d.glob("*.dpk"))), folder)
    return list(files(root, ".pas", ".dpr", ".dpk", ".inc", ".dfm", ".fmx"))

def unused_routines(path):
    """{nama rutin: alasan} rutin yang tidak dicapai kode aktif, event form, atau unit lain. Ragu = dianggap dipakai."""
    path = Path(path).resolve()
    code, groups = live(read(path)), []
    own = [path.with_suffix(x) for x in (".dfm", ".fmx") if path.with_suffix(x).is_file()]
    if any(p.read_bytes()[:4].startswith((b"\xff\x0a\x00", b"TPF0")) for p in own):
        return {}
    text, _ = bare_code(path)
    groups = routine_groups(code)
    by_name = {}
    for i, g in enumerate(groups):
        by_name.setdefault(g[2].split(".")[-1].lower(), []).append(i)
    calls, used = {i: set() for i in range(len(groups))}, set()
    starts = [g[0] for g in groups]
    for m in re.finditer(r"[A-Za-z_]\w*", text):
        targets = by_name.get(m[0].lower())
        if targets:
            at = bisect.bisect_right(starts, m.start()) - 1
            if at >= 0 and m.start() < groups[at][1]:
                calls[at].update(targets)
            else:
                used.update(targets)
    for m in ROUTINE.finditer(code):
        name = m[1].split(".")[-1].lower()
        after = ROUTINE.search(code, m.end())
        sign = code[m.end():min(after.start() if after else len(code), m.end() + 400)]
        head = sign.split("begin")[0] if "." in m[1] else sign
        if name in by_name and (re.search(r"\b(con|de)structor\b", m[0], re.I) or KEEP.search(head)):
            used.update(by_name[name])
    for p in project_files(path.parent):
        if p != path:
            words, dotted, declared = mentions(p)
            for n in by_name.keys() & (words if p in own else (words - declared) | dotted):
                used.update(by_name[n])
    stopped = {i for i, g in enumerate(groups) if len(g) == 3 and exits_first(code[g[0]:g[1]])}
    queue = [i for i in used if i not in stopped]
    while queue:
        for j in calls[queue.pop()] - used:
            used.add(j)
            if j not in stopped:
                queue.append(j)
    alive = {n.lower() for i, g in enumerate(groups) if i in used and i not in stopped for n in g[2:]}
    return {n.lower(): "langsung Exit" if i in stopped else "tidak ada kode aktif yang memanggilnya"
            for i, g in enumerate(groups) if i not in used or i in stopped for n in g[2:] if n.lower() not in alive}

def assigned(body, name):
    """Isi yang pernah diberikan ke variabel di dalam rutin yang sama."""
    out = []
    for m in re.finditer(r"(?<![\w.])" + re.escape(name) + r"\s*:=", body, re.I):
        parts = parts_of(until(body, m.end(), ";"))
        if has_text(parts) and template(parts) not in out:
            out.append(template(parts))
    return out

MSG_CALL = r"ShowMessage\w*|ShowMsg|CustomMessage|MessageDlg\w*|TaskMessageDlg\w*|MessageBox\w*|CreateMessageDialog|InputBox|InputQuery|Exception\s*\.\s*Create\w*"

def messages(code):
    """[(posisi, template, bagian literal, isi variabel)] pesan yang dilihat pengguna; kode mati dilewati."""
    spans, wrappers = routines(code), {}
    for name, start, end in spans:
        head = re.match(r"\s*\(", code[code.find(name, start) + len(name):end])
        if not head:
            continue
        sig = until(code, code.find("(", start) + 1, ")")
        params = [p.strip().split()[-1].lower() for g in sig.split(";") for p in g.split(":")[0].split(",") if p.strip()]
        for m in re.finditer(r"\b(?:" + MSG_CALL + r")\s*\(", code[start:end], re.I):
            args = [CAST.sub(r"\1", a).strip().lower() for a in split_top(until(code, start + m.end(), ")"), ",")]
            for i, p in enumerate(params):
                if p in args:
                    wrappers[name.split(".")[-1].lower()] = i
    names = MSG_CALL + "".join("|" + re.escape(w) for w in wrappers)
    out = []
    for m in re.finditer(r"\b(" + names + r")\s*\(", code, re.I):
        fn = re.sub(r"\s", "", m[1]).lower()
        if re.search(r"\b(?:procedure|function)\s+[\w.]*$", code[max(0, m.start() - 80):m.start()], re.I):
            continue
        args = split_top(until(code, m.end(), ")"), ",")
        if fn in wrappers:
            args = args[wrappers[fn]:wrappers[fn] + 1]
        elif not fn.startswith(("messagebox", "input", "taskmessagedlg")):
            args = args[:1]
        body = next((code[s:e] for _, s, e in spans if s <= m.start() < e), "")
        for arg in args:
            parts = parts_of(arg)
            name = CAST.sub(r"\1", arg).strip()
            if has_text(parts):
                out.append((m.start(), template(parts), [v for lit, v in parts if lit], []))
                continue
            inside = next((n.split(".")[-1].lower() for n, s, e in spans if s <= m.start() < e), "")
            filled = assigned(body, name) if re.fullmatch(r"\w+", name) else []
            if filled or fn.startswith("showmessage") and inside not in wrappers:
                out.append((m.start(), f"<{name}>", [], filled))
    return out

def line_of(code, pos):
    return code.count("\n", 0, pos) + 1

def script_signals(ref, script):
    for no, line in enumerate(script.splitlines(), 1):
        code = line.strip()
        kinds = [k for k, rx in SIGNALS.items() if re.search(rx, code, re.I)]
        if code and not code.startswith("//") and kinds:
            yield {"ref": f"{ref}:script:{no}", "kinds": kinds, "method": "FastReport script", "code": redact(code)}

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

UI_NO = re.compile(r"\b([A-Z]{2})\s*UI\s*(\d[\d.]*)", re.I)

def form_titles(comps):
    """Judul yang dilihat pengguna: Caption form (bila bukan nama objek) + panel judul alTop paling luar."""
    top, depth, best = comps[0], {}, []
    for c in comps:
        depth[c["name"]] = depth.get(c["parent"], -1) + 1
    titles = [top["props"].get("Caption") or ""]
    for c in comps[1:]:
        cap = c["props"].get("Caption")
        if (isinstance(cap, str) and "panel" in c["class"].lower() and cap.strip() and cap != c["name"]
                and c["props"].get("Align") == "alTop" and not UI_NO.search(cap)):
            best.append((depth[c["name"]], cap))
    level = min((d for d, _ in best), default=0)
    titles += [cap for d, cap in best if d == level]
    tabs = [c["props"].get("Caption") or "" for c in comps if "tabsheet" in c["class"].lower()]
    def clean(items):
        out = []
        for t in items:
            t = re.sub(r"\s+", " ", t.replace("&", "")).strip()
            if len(t) >= 3 and t.lower() != top["name"].lower() and t.lower() not in {x.lower() for x in out}:
                out.append(t)
        return out
    return clean(titles), clean(tabs)

def link_forms(root, forms):
    """Isi titles/ui_numbers/opened_by/reachable: dipakai mencocokkan fitur dan navigasi."""
    by_name = {f["form"].lower(): f for f in forms}
    by_class = {f["class"].lower(): f for f in forms}
    by_unit = {Path(f["file"]).stem.lower(): f for f in forms}
    start = []
    for f in forms:
        f["titles"], f["tabs"] = form_titles(f["components"])
        caps = [str(c["props"].get(k) or "") for c in f["components"] for k in ("Caption", "Text")]
        f["ui_numbers"] = sorted({f"{m[1].upper()} UI {m[2].rstrip('.')}" for t in caps for m in UI_NO.finditer(t)})
        f["opened_by"], f["reachable"] = [], None
    for p in files(root, ".dpr"):
        for cls in re.findall(r"\.\s*CreateForm\s*\(\s*(\w+)", live(read(p)), re.I):
            f = by_class.get(cls.lower())
            if f and (f["base_class"] or "").lower() != "tdatamodule":
                start.append(f)
                break
    use = re.compile(r"(?<![\w.])(?:(\w+)\s*\.\s*(Show(?:Modal)?)\b|(\w+)\s*\.\s*Create\s*\(|CreateForm\s*\(\s*(\w+))", re.I)
    for p in files(root, ".pas"):
        code, own = live(read(p)), by_unit.get(p.stem.lower())
        for name, a, b in routines(code):
            method, body = name.split(".")[-1], code[a:b]
            if exits_first(body):
                continue
            via = [str(c["props"].get("Caption") or c["props"].get("Text") or "").replace("&", "").strip()
                   for c in (own["components"] if own else [])
                   if method.lower() in (str(v).lower() for v in c["events"].values())]
            for m in use.finditer(body):
                target = by_name.get((m[1] or "").lower()) or by_class.get((m[3] or m[4] or "").lower())
                if not target or target is own:
                    continue
                link = {"from": own["form"] if own else None, "ref": f"{p.relative_to(root).as_posix()}:{line_of(code, a + m.start())}",
                        "via": [v for v in via if v], "mode": "modal" if (m[2] or "").lower() == "showmodal" else "non-modal" if m[2] else "?"}
                if link not in target["opened_by"]:
                    target["opened_by"].append(link)
    if start:
        seen, queue = set(), [f["form"] for f in start]
        queue += [f["form"] for f in forms if any(o["from"] is None for o in f["opened_by"])]
        while queue:
            cur = queue.pop()
            if cur not in seen:
                seen.add(cur)
                queue += [f["form"] for f in forms if any(o["from"] == cur for o in f["opened_by"])]
        for f in forms:
            f["reachable"] = f["form"] in seen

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
        for no, (line, active) in enumerate(zip(text.splitlines(), live(text).splitlines()), 1):
            code = line.strip()
            m = re.match(r"(?:class\s+)?(?:procedure|function|constructor|destructor)\s+(\w+\.[\w.]+)", code, re.I)
            if m:
                method = m[1]
            if not active.strip():
                continue
            kinds = [k for k, rx in SIGNALS.items() if re.search(rx, active, re.I)]
            if kinds:
                signals.append({"ref": f"{rel}:{no}", "kinds": kinds, "method": method, "code": redact(code)})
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
    link_forms(root, forms)
    texts = {}
    for p in files(root, ".pas"):
        code, dead = live(read(p)), unused_routines(p)
        off = [(s, e) for n, s, e in routines(code) if n.lower() in dead]
        texts[p.stem.lower()] = [{"text": redact(m[1]), "parts": m[2]} for m in messages(code)
                                 if m[2] and not any(s <= m[0] < e for s, e in off)]
    for r in reports:
        signals.extend(script_signals(f"{r['source']}:{r['id']}" if r["kind"] == "embedded" else r["source"], r["script"]))
    out = Path(out)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for name, data in (("formmap.json", {"forms": forms, "reports": reports, "messages": texts, "problems": problems}), ("signals.json", signals)):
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

def unit_messages(inv):
    """Pesan per unit sebagai potongan literal; pesan dinamis dihitung ada bila semua potongannya ada."""
    out = {}
    for stem, items in inv.get("messages", {}).items():
        for m in items:
            parts = tuple(x.strip() for p in m["parts"] for x in p.splitlines() if len(x.strip()) >= 3)
            if parts:
                out.setdefault(stem, set()).add(parts)
    return out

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

FILLER = {"kn", "ui", "form", "halaman", "data", "master", "dan", "atau", "di", "ke", "dari", "untuk", "yang", "pada"}
ACTIONS = {"tambah": "input", "edit": "input", "ubah": "input", "update": "input", "input": "input",
           "history": "histori", "histori": "histori", "riwayat": "histori", "excel": "excel"}

def _clean_caption(v):
    v = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", str(v or "").replace("&", ""))
    return re.sub(r"\s+", " ", v).strip(" -_.,:/")

def _norm(v):
    return " ".join(re.findall(r"[a-z0-9]+", _clean_caption(v).lower()))

def _human_name(name):
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(name))
    return _clean_caption(re.sub(r"^(uf|fm|frm|f|dp|dm)\s+", "", re.sub(r"[_\-.]+", " ", s).lower()))

def _kinds(v):
    return {ACTIONS[w] for w in _norm(v).split() if w in ACTIONS}

def _score(title, kinds, screen):
    """1.0 = judul persis; di bawahnya = kemiripan kata, dipotong bila jenis layar (input/histori/excel) beda."""
    a, b = _norm(title), _norm(screen)
    if not a or not b:
        return 0.0
    same_kind = (_kinds(title) | kinds) == _kinds(screen)
    if a == b:
        return 1.0 if same_kind or _kinds(title) == _kinds(screen) and _kinds(title) else 0.7
    ta = {w for w in a.split() if w not in FILLER and w not in ACTIONS}
    tb = {w for w in b.split() if w not in FILLER and w not in ACTIONS}
    if not ta or not tb:
        return 0.0
    return 0.95 * len(ta & tb) / len(ta | tb) * (1 if same_kind else 0.6)

def _features(out):
    inv = json.loads(raw_file(out, "formmap.json").read_text(encoding="utf-8"))
    if any("titles" not in f for f in inv["forms"]):
        sys.exit("formmap.json dari versi lama - jalankan scan ulang dulu")
    feats = []
    for f in inv["forms"]:
        via = []
        for o in f["opened_by"]:
            via += [v for v in o["via"] if len(_norm(v)) >= 3 and v not in via]
        feats.append({"folder": "forms", "name": f["form"], "titles": f["titles"], "tabs": f["tabs"], "via": via,
                      "ui_numbers": f["ui_numbers"], "reachable": f["reachable"], "opened_by": f["opened_by"],
                      "module": (f["base_class"] or "").lower() == "tdatamodule"})
    for r in inv["reports"]:
        feats.append({"folder": "reports", "name": r["id"], "titles": [_human_name(r["id"])], "tabs": [], "via": [],
                      "ui_numbers": [], "reachable": None, "opened_by": [], "module": False})
    for i, x in enumerate(feats, 1):
        x["id"] = f"F{i:02d}"
        x["title"] = x["titles"][0] if x["titles"] else _human_name(x["name"])
        qs = []
        buttons = [v for v in x["via"] if len(_norm(v).split()) >= 2]
        for q in x["titles"] + buttons[:3] + x["tabs"][:3] or [_human_name(x["name"])]:
            q = _clean_caption(q)
            if q and q.lower() not in {y.lower() for y in qs}:
                qs.append(q)
        x["queries"] = [] if x["module"] else qs[:4]
    return feats

def queries(out):
    """Judul yang perlu dicari di Dokumentasi UI per form/report -> raw/ui-queries.json."""
    out, feats = Path(out), _features(out)
    dest = out / "raw" / "ui-queries.json"
    keep = ("id", "folder", "name", "title", "queries", "ui_numbers")
    dest.write_text(json.dumps({"features": [{k: x[k] for k in keep} for x in feats]}, indent=1, ensure_ascii=False), encoding="utf-8")
    for x in feats:
        print(f"{x['id']} {x['folder']}/{x['name']} | " + " ; ".join(x["queries"] + x["ui_numbers"]))
    print(f"wrote {dest} features={len(feats)}")
    return 0

def _atlas_items(path):
    """Hasil atlas_search (JSON), atau daftar ringkas `nomor|nama layar|lokasi|catatan` per baris."""
    text = Path(path).read_text(encoding="utf-8-sig")
    if not text.lstrip().startswith(("{", "[")):
        rows = [[c.strip() for c in l.split("|")] + ["", "", ""] for l in text.splitlines() if "|" in l and not l.startswith("#")]
        return [{"type": "ui", "refId": r[0], "title": r[1], "snippet": r[3],
                 "meta": {"screenshot_number": r[0], "ui_name": r[1], "location": r[2], "program_name": None}} for r in rows]
    stack, items = [json.loads(text)], []
    while stack:
        cur = stack.pop(0)
        if isinstance(cur, list):
            stack.extend(cur)
        elif isinstance(cur, dict):
            if "meta" in cur or "type" in cur:
                items.append(cur)
            else:
                stack.extend(v for v in cur.values() if isinstance(v, (list, dict)))
    return items

def _program(v):
    """'12A. Nama Program' dan 'Nama Program' dianggap program yang sama."""
    return _norm(re.sub(r"^\s*\d+\w*\s*\.\s*", "", str(v or "")))

def _number(v):
    m = re.search(r"(?:([A-Z]{2})\s*UI\s*)?(\d[\d.]*)", str(v), re.I)
    return f"{(m[1] or 'KN').upper()} UI {m[2].rstrip('.')}" if m else str(v)

def _base(number):
    """KN UI 123.2 -> KN UI 123: revisi gambar dari layar yang sama."""
    return re.sub(r"\.\d+$", "", number)

def _screens(path, program):
    found, programs = {}, set()
    for it in _atlas_items(path):
        meta = it.get("meta") or {}
        if it.get("type") != "ui":
            continue
        label = meta.get("program_name")
        if label:
            programs.add(str(label))
            if _program(label) != _program(program) or (re.match(r"\s*\d", program) and _norm(label) != _norm(program)):
                continue
        num = _number(meta.get("screenshot_number") or it.get("refId", ""))
        note = str(it.get("snippet", ""))
        found[num] = {"number": num, "ui_name": str(meta.get("ui_name") or it.get("title", "")), "snippet": note,
                      "location": str(meta.get("location") or ""), "inactive": "tidak digunakan" in note.lower(), "label": label}
    if not found:
        sys.exit(f"BERHENTI: tidak ada layar untuk program '{program}'. Tidak ada yang ditandai.\n"
                 f"Program di file Atlas: {', '.join(sorted(programs)) or '(kosong)'}")
    labels = {s["label"] for s in found.values() if s["label"]}
    if len(labels) > 1:
        sys.exit(f"BERHENTI: nama '{program}' cocok dengan beberapa program: {', '.join(sorted(labels))}. Pakai nama lengkap beserta nomornya.")
    groups = {}
    for s in sorted(found.values(), key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s["number"])]):
        g = groups.setdefault(_base(s["number"]), dict(s, base=_base(s["number"]), numbers=[], inactive=True))
        g.update(number=s["number"], ui_name=s["ui_name"], location=s["location"] or g["location"], snippet=s["snippet"] or g["snippet"])
        g["numbers"].append(s["number"])
        g["inactive"] = g["inactive"] and s["inactive"]
    return list(groups.values()), len(found)

def _match(x, screens):
    """(label, layar, alasan) untuk satu form/report."""
    if x["module"]:
        return "BUKAN LAYAR", [], "Modul data, bukan layar"
    bases = {_base(n) for n in x["ui_numbers"]}
    hits = [s for s in screens if s["base"] in bases]
    if hits:
        return ("COCOK" if any(not s["inactive"] for s in hits) else "TIDAK DIPAKAI"), hits, "nomor KN UI di form"
    words = _human_name(x["name"]).split()
    words += [re.sub(r"^(uf|frm|fm|f)", "", w) for w in words[:1]]
    kinds = {ACTIONS[w] for w in words if w in ACTIONS} | _kinds(" ".join(x["titles"][:1]))
    def rank(titles, kinds):
        scored = [(max((_score(t, kinds, s["ui_name"]) for t in titles), default=0), s) for s in screens]
        best = max((v for v, _ in scored), default=0)
        top = [s for v, s in scored if v == best and best >= 0.5]
        near = [s for s in top if any(_norm(v) and _norm(v) in _norm(s["location"]) for v in x["via"])]
        return best, (near if len(top) > 1 and near else top)
    best, top = rank(x["titles"], kinds)
    why = "judul"
    if best < 0.8:
        titles = [t for t in x["via"] + x["tabs"] if len(_norm(t).split()) >= 2]
        found = [s for s in screens if any(_norm(t) == _norm(s["ui_name"]) for t in titles)]
        if found:
            best, top, why = 1.0, found, "tombol pembuka/tab"
    if best >= 0.8:
        if all(s["inactive"] for s in top):
            return "TIDAK DIPAKAI", top, why
        if not any(s["inactive"] for s in top) or why != "judul":
            return "COCOK", [s for s in top if not s["inactive"]], why
    if top:
        return "MIRIP", top[:4], "cek manual"
    if x["reachable"] is False:
        return "TIDAK KETEMU", [], "tidak ada di Dokumentasi UI dan tidak ada kode yang membukanya"
    who = "; ".join(f"{o['from'] or '?'} ({', '.join(o['via']) or o['ref']})" for o in x["opened_by"][:2])
    return "PERLU CEK", [], "tidak ketemu di Dokumentasi UI" + (f", tetapi dibuka dari {who}" if who else "")

def ui_doc_check(out, program, atlas_path=None, apply=False, total=None):
    """Cocokkan form/report dengan layar Dokumentasi UI; hanya yang terbukti tidak dipakai jadi TIDAK AKTIF."""
    out = Path(out)
    raw = out / "raw"
    apath = Path(atlas_path) if atlas_path else next((p for p in (raw / "atlas-ui.json", raw / "atlas-ui.txt") if p.exists()), raw / "atlas-ui.json")
    if not apath.exists():
        sys.exit(f"{apath} tidak ada — simpan hasil atlas_search ke sana dulu")
    feats = _features(out)
    screens, count = _screens(apath, program)
    result, owner = {}, {}
    for x in feats:
        label, hits, why = _match(x, screens)
        if label == "COCOK":
            opener = {_norm(v) for v in x["via"] if len(_norm(v).split()) >= 2}
            hits = hits + [s for s in screens if s not in hits and not s["inactive"] and _norm(s["ui_name"]) in opener]
        names = "; ".join(f"{s['number']} {s['ui_name']}" for s in hits[:4])
        note = {"COCOK": f"UI: {names}", "MIRIP": f"Cek manual: {names}", "TIDAK DIPAKAI": f"Di Atlas ditandai tidak digunakan: {names}"}.get(label, why)
        if label == "COCOK" and x["reachable"] is False:
            note += " (tidak ada kode yang membukanya — cek)"
        result[x["name"]] = (label, note)
        for s in hits:
            owner.setdefault(s["base"], []).append(x["name"] + (" ?" if label == "MIRIP" else ""))
        print(f"{x['id']} {x['name']:<34} {label:<13} {note}")
    orphans = [s for s in screens if s["base"] not in owner and not s["inactive"]]
    lines = ["# Dokumentasi UI — " + program, "",
             f"Layar terkumpul: {count}" + (f" dari {total} di Atlas" if total else "") + ". Revisi gambar (`.1`, `.2`) digabung ke satu baris.", "",
             "| No | Screenshot | UI Name | Status | Form/report | Lokasi | Catatan |", "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(screens, 1):
        cells = [str(i), s["number"], s["ui_name"], "TIDAK DIPAKAI" if s["inactive"] else "AKTIF",
                 ", ".join(owner.get(s["base"], [])) or "tidak cocok", s["location"], s["snippet"][:160]]
        lines.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |")
    (raw / "ui-doc.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if apply:
        _apply_result(out / "feature-map.md", result)
    tally = {}
    for label, _ in result.values():
        tally[label] = tally.get(label, 0) + 1
    print("ringkasan: " + " | ".join(f"{k}={v}" for k, v in sorted(tally.items())))
    if total and count < total:
        print(f"PERINGATAN: baru {count} dari {total} layar Atlas terkumpul; cari lagi sebelum memutuskan MIRIP/PERLU CEK")
    if orphans:
        print(f"layar aktif tanpa form ({len(orphans)}) — tab/mode/hasil export form lain, atau memang belum ada di kode; putuskan satu per satu:")
        for s in orphans:
            print(f"  {s['number']} {s['ui_name']} | {s['location']}")
    return 0

def _apply_result(fpath, result):
    if not fpath.exists():
        sys.exit(f"{fpath} tidak ada — jalankan plan dulu")
    lines, changed = fpath.read_text(encoding="utf-8").splitlines(), 0
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) < 8 or cells[2] not in result:
            continue
        label, note = result[cells[2]]
        note = note.replace("|", "/")
        off, status = label in ("TIDAK KETEMU", "TIDAK DIPAKAI", "BUKAN LAYAR"), cells[6].upper()
        if off and status in ("", "TODO"):
            cells[4], cells[5], cells[6] = "-", "-", "TIDAK AKTIF"
        elif off and "TIDAK AKTIF" not in status:
            note = f"Status {cells[6]} dibiarkan, tetapi: {note}"
        elif not off and "TIDAK AKTIF" in status:
            cells[4], cells[5], cells[6] = "", "", "TODO"
        if note not in cells[7]:
            cells[7] = f"{cells[7]}; {note}" if cells[7] else note
        new = "| " + " | ".join(cells) + " |"
        if new != line:
            lines[i], changed = new, changed + 1
    fpath.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"applied to {fpath}: {changed} baris berubah")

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
    said = unit_messages(inv)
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
        msgs = said.get(Path(source).stem.lower(), set())
        lh = sum(1 for x in labels if x in text)
        mh = sum(1 for x in msgs if all(part in text for part in x))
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
    total = sum(1 for c in comps if c["props"].get("SQL.Strings"))
    if total:
        print(f"query di form ini: {total} -> formmap.py sql {p.name} --list")
    return 0

def strings_cmd(path):
    p = Path(path)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    code, hits = live(read(p)), []
    unused, spans = unused_routines(p), routines(code)
    for pos, tmpl, _, filled in messages(code):
        hits.append((pos, "pesan", tmpl))
        hits.extend((pos, "  isi", f) for f in filled)
        if tmpl.startswith("<") and not filled:
            hits.append((pos, "  isi", "(isi dari variabel/database, telusuri di source)"))
    for kind, rx in (("excel", r"\.\s*Cells(?:\s*\.\s*Item)?\s*\[[^\]]*\](?:\s*\.\s*Value)?\s*:="), ("label", r"\bCaption\s*:=")):
        for m in re.finditer(rx, code, re.I):
            parts = parts_of(until(code, m.end(), ";"))
            if has_text(parts):
                hits.append((m.start(), kind, template(parts)))
    print(f"{p.name}: teks yang dilihat pengguna (kode yang dikomentari dilewati; <...> = nilai runtime)")
    for pos, kind, tmpl in sorted(hits, key=lambda h: h[0]):
        inside = next((n for n, s, e in spans if s <= pos < e), "")
        print(f"  {line_of(code, pos):>5} {kind:<5} {redact(tmpl)}" + (f"  [TIDAK DIPAKAI: {inside}]" if inside.lower() in unused else ""))
    print(f"total: {len(hits)}")
    return 0

SQL_USE = re.compile(r"([\w.\[\]]+?)\s*\.\s*(?:SQL\s*\.\s*(Clear|Add|Append|Text)|(CommandText|ExecSQL))\b\s*(\(|:=)?", re.I)

def sql_blocks(code):
    """[(rutin, objek, baris awal, baris akhir, sql)] query yang disusun di kode."""
    out = []
    for name, start, end in routines(code):
        body, open_blocks = code[start:end], {}
        def close(obj):
            blk = open_blocks.pop(obj, None)
            if blk and blk[2]:
                out.append((name, obj, blk[0], blk[1], "\n".join(blk[2])))
        for m in SQL_USE.finditer(body):
            obj, verb, no = m[1], (m[2] or m[3]).lower(), line_of(code, start + m.start())
            if verb in ("clear", "text", "commandtext") and (verb == "clear" or m[4] == ":="):
                close(obj)
            if verb == "clear" or not m[4]:
                continue
            arg = until(body, m.end(), ")" if m[4] == "(" else ";")
            parts = parts_of(split_top(arg, ",")[0] if verb == "execsql" else arg)
            if not parts:
                continue
            text = [template(parts)]
            if re.fullmatch(r"\w+", arg.strip()):
                text += [f"-- isi <{arg.strip()}>: {x}" for x in assigned(body, arg.strip())]
            if verb == "execsql":
                out.append((name, obj, no, no, "\n".join(text)))
                continue
            blk = open_blocks.setdefault(obj, [no, no, []])
            blk[1] = line_of(code, start + m.end() + len(arg))
            blk[2].extend(text)
        for obj in list(open_blocks):
            close(obj)
    return out

def sql_cmd(path, proc=None, index=False):
    p, rows = Path(path), []
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    dfm, pas = p.with_suffix(".dfm"), p.with_suffix(".pas")
    if dfm.is_file():
        for c in parse_dfm(read(dfm)):
            for key in ("SQL.Strings", "CommandText"):
                if c["props"].get(key):
                    rows.append(("(desain)", c["name"], dfm.name, c["props"][key]))
    if pas.is_file():
        rows += [(n, o, f"{pas.name}:{a}-{b}", s) for n, o, a, b, s in sql_blocks(live(read(pas)))]
    unused = unused_routines(pas) if pas.is_file() else {}
    if proc:
        rows = [r for r in rows if proc.lower() in (r[0].lower().split(".")[-1], r[0].lower(), r[1].lower())]
    dead = sum(1 for r in rows if r[0].lower() in unused)
    print(f"{p.stem}: {len(rows)} query (<...> = nilai runtime; cek if/loop di rentang barisnya)"
          + (f"; {dead} TIDAK DIPAKAI, jangan ditulis sebagai fitur aktif" if dead else ""))
    for name, obj, where, sql in rows:
        sql = redact(sql)
        if name.lower() in unused:
            name = f"[TIDAK DIPAKAI: {unused[name.lower()]}] {name}"
        if index:
            print(f"  {where:<34} {name} | {obj} | {' '.join(sql.split())[:90]}")
        else:
            print(f"\n-- {name} | {obj} | {where}\n{sql}")
    if index:
        print("Baca satu query: formmap.py sql <file> --proc <NamaRutin atau komponen>")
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
    rx = re.compile(r"\b" + re.escape(symbol) + r"\b", re.I)
    hits = 0
    for p in files(root, ".pas", ".dpr", ".inc", ".dfm"):
        try:
            lines = read(p).splitlines()
        except Exception:
            continue
        for no, line in enumerate(lines, 1):
            if rx.search(line):
                hits += 1
                snippet = redact(line.strip())[:160]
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
                    own.append(f"{loc} [{proc}] {redact(line.strip())[:160]}")
            elif cross_rx.search(line):
                cross.append(f"{loc} {redact(line.strip())[:160]}")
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
    uc.add_argument("--atlas"); uc.add_argument("--total", type=int, help="screen_count dari atlas_list_programs"); uc.add_argument("--apply", action="store_true")
    o = sub.add_parser("outline"); o.add_argument("unit"); o.add_argument("--min", type=int, default=0)
    a1 = sub.add_parser("append"); a1.add_argument("target"); a1.add_argument("--header", required=True); a1.add_argument("--from", dest="fragment", required=True)
    sn = sub.add_parser("snapshot"); sn.add_argument("out")
    vf = sub.add_parser("verify"); vf.add_argument("out")
    ct = sub.add_parser("controls"); ct.add_argument("path")
    st = sub.add_parser("strings"); st.add_argument("path")
    sq = sub.add_parser("sql"); sq.add_argument("path"); sq.add_argument("--proc"); sq.add_argument("--list", action="store_true", dest="index")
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
        sys.exit(ui_doc_check(a.out, a.program, a.atlas, a.apply, a.total))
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
    if a.cmd == "sql":
        sys.exit(sql_cmd(a.path, a.proc, a.index))
    if a.cmd == "dupes":
        sys.exit(dupes_cmd(a.path))
    if a.cmd == "refs":
        sys.exit(refs_cmd(a.symbol, a.root))
    if a.cmd == "xtouch":
        sys.exit(xtouch_cmd(a.form, a.root))
    if a.cmd == "overlays":
        sys.exit(overlays_cmd(a.path))
    sys.exit(scan(a.root, a.out))
