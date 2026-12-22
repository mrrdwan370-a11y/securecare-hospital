"""Build the Arabic translation files from tools/translations_ar.py.

    python3 tools/build_locale.py

Writes locale/ar/LC_MESSAGES/django.po and django.mo, then reports any message
used in the templates that still has no Arabic translation.

Plural entries: a message written with {% blocktrans count ... %} ... {% plural %}
... {% endblocktrans %} needs six Arabic forms, because Arabic has six plural
categories (zero, one, two, few, many, other). Put them in translations_ar.py as
a tuple of six strings; a plain string is used for single-form messages.
"""
import pathlib
import re
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from translations_ar import TRANSLATIONS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PO = ROOT / "locale" / "ar" / "LC_MESSAGES" / "django.po"
MO = ROOT / "locale" / "ar" / "LC_MESSAGES" / "django.mo"

TRANS_RE = re.compile(r'''\{%\s*trans\s+(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')\s*%\}''')
BLOCK_RE = re.compile(r"\{% blocktrans([^%]*)%\}(.*?)\{% endblocktrans %\}", re.S)
PLURAL_RE = re.compile(r"\{%\s*plural\s*%\}")
PY_RE = re.compile(r'_\(\s*"((?:[^"\\]|\\.)*)"\s*\)')

VAR_RE = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def normalize(text):
    """blocktrans turns {{ name }} into %(name)s before looking it up, so the
    message id in the catalogue has to use the same placeholder form."""
    return VAR_RE.sub(lambda m: "%(" + m.group(1) + ")s", text)

NPLURALS = 6
HEADER = (
    "Content-Type: text/plain; charset=UTF-8\n"
    "Language: ar\n"
    "MIME-Version: 1.0\n"
    "Plural-Forms: nplurals=%d; plural=(n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : "
    "n%%100>=3 && n%%100<=10 ? 3 : n%%100>=11 ? 4 : 5);\n" % NPLURALS
)


def used_messages():
    """msgid -> plural msgid (or None) for everything the code asks to translate."""
    ids = {}
    for path in list((ROOT / "templates").rglob("*.html")) + list(ROOT.rglob("*.py")):
        if "migrations" in path.parts or ".venv" in path.parts:
            continue
        if path.resolve() == pathlib.Path(__file__).resolve():
            continue  # the example in this file's docstring is not a UI string
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for match in TRANS_RE.finditer(text):
            value = match.group(1) if match.group(1) is not None else match.group(2)
            ids[value.replace('\\"', '"')] = None
        for match in BLOCK_RE.finditer(text):
            body = match.group(2)
            if PLURAL_RE.search(body):
                single, plural = PLURAL_RE.split(body, maxsplit=1)
                ids[normalize(single.strip())] = normalize(plural.strip())
            else:
                ids[normalize(body.strip())] = None
        for match in PY_RE.finditer(text):
            ids[match.group(1).replace('\\"', '"')] = None
    return ids


def escape(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def write_po(entries, plurals):
    lines = ['msgid ""', 'msgstr ""']
    for line in HEADER.strip().split("\n"):
        lines.append(f'"{line}\\n"')
    lines.append("")
    for msgid in sorted(entries):
        lines.append(f'msgid "{escape(msgid)}"')
        if plurals.get(msgid):
            lines.append(f'msgid_plural "{escape(plurals[msgid])}"')
            for i, form in enumerate(entries[msgid]):
                lines.append(f'msgstr[{i}] "{escape(form)}"')
        else:
            lines.append(f'msgstr "{escape(entries[msgid])}"')
        lines.append("")
    PO.parent.mkdir(parents=True, exist_ok=True)
    PO.write_text("\n".join(lines), encoding="utf-8")


def write_mo(entries, plurals):
    table = {"": HEADER}
    for msgid, value in entries.items():
        if plurals.get(msgid):
            table[msgid + "\x00" + plurals[msgid]] = "\x00".join(value)
        else:
            table[msgid] = value
    keys = sorted(table)
    keystart = 7 * 4 + 16 * len(keys)
    ids, strs = b"", b""
    id_offsets, str_offsets = [], []
    for key in keys:
        kb = key.encode("utf-8")
        vb = table[key].encode("utf-8")
        ids += kb + b"\x00"
        strs += vb + b"\x00"
    id_pos = keystart
    str_pos = keystart + len(ids)
    for key in keys:
        kb = key.encode("utf-8")
        vb = table[key].encode("utf-8")
        id_offsets.append((id_pos, len(kb)))
        str_offsets.append((str_pos, len(vb)))
        id_pos += len(kb) + 1
        str_pos += len(vb) + 1
    koffsets = b"".join(struct.pack("ii", length, offset) for offset, length in id_offsets)
    voffsets = b"".join(struct.pack("ii", length, offset) for offset, length in str_offsets)
    output = struct.pack("Iiiiiii", 0x950412DE, 0, len(keys), 7 * 4, 7 * 4 + len(keys) * 8, 0, 0)
    output += koffsets + voffsets + ids + strs
    MO.write_bytes(output)


def main():
    used = used_messages()
    # Labels and help texts that Django generates from a field name (for
    # example "Start time") are never literals in the source, so they are not
    # found by the scan. Every entry in the dictionary still belongs in the
    # catalogue, otherwise those labels stay English at runtime.
    for key in TRANSLATIONS:
        used.setdefault(key, None)
    plurals = {k: v for k, v in used.items() if v}
    entries, missing, bad_shape = {}, [], []
    for msgid, plural in used.items():
        value = TRANSLATIONS.get(msgid)
        if value is None:
            missing.append(msgid)
            continue
        if plural:
            if not isinstance(value, (tuple, list)) or len(value) != NPLURALS:
                bad_shape.append(msgid)
                continue
            entries[msgid] = tuple(value)
        else:
            entries[msgid] = value
    extra = [k for k in TRANSLATIONS if k not in used]

    write_po(entries, plurals)
    write_mo(entries, plurals)
    print(f"messages used: {len(used)} | translated: {len(entries)} | missing: {len(missing)}")
    if missing:
        print("\nMISSING (add them to tools/translations_ar.py):")
        for msgid in missing:
            print("  -", msgid.replace("\n", " "))
    if bad_shape:
        print("\nPLURAL ENTRIES THAT NEED SIX ARABIC FORMS:")
        for msgid in bad_shape:
            print("  -", msgid.replace("\n", " "))
    if extra:
        print(f"\nunused entries: {len(extra)}")
    print(f"\nwrote {PO.relative_to(ROOT)} and {MO.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
