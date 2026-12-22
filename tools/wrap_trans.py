"""Wrap every visible English text run in a template with {% trans %}.

Run once from the project root:  python3 tools/wrap_trans.py
It is idempotent: text that is already inside a trans/blocktrans tag is left alone.
"""
import pathlib
import re

SKIP_FILES = {"base.html", "form.html"}
TAG_RE = re.compile(r"(\{%[^%]*%\}|\{\{[^}]*\}\})")
TEXT_RE = re.compile(r">([^<>]+)<")


def has_letters(text):
    return bool(re.search(r"[A-Za-z]", text))


def wrap_text_node(match):
    inner = match.group(1)
    stripped = inner.strip()
    if not stripped or not has_letters(stripped):
        return match.group(0)
    if stripped.startswith("{%") or "{%" in stripped:
        return match.group(0)
    quote = stripped.replace('"', "&quot;")
    return ">{% trans \"" + quote + "\" %}<"


def process(path):
    source = path.read_text(encoding="utf-8")
    parts = TAG_RE.split(source)
    out = []
    in_blocktrans = False
    changed = 0
    for part in parts:
        if part.startswith("{%"):
            tag = part[2:-2].strip()
            if tag.startswith("blocktrans"):
                in_blocktrans = True
            elif tag.startswith("endblocktrans"):
                in_blocktrans = False
            out.append(part)
            continue
        if part.startswith("{{") or in_blocktrans:
            out.append(part)
            continue
        new_part, n = TEXT_RE.subn(wrap_text_node, part)
        changed += n
        out.append(new_part)
    if changed:
        path.write_text("".join(out), encoding="utf-8")
    return changed


total = 0
for path in sorted(pathlib.Path("templates").rglob("*.html")):
    if path.name in SKIP_FILES:
        continue
    n = process(path)
    if n:
        print(f"{path}: {n} text runs wrapped")
        total += n
print("total:", total)
