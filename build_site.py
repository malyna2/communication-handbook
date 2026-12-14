#!/usr/bin/env python3
"""Build the handbook outputs from the Markdown sources.

Generates:
  * site/content.js — window.BOOK, the reader website's content bundle
  * main.md         — the whole book in one file (reads well on GitHub)

The architecture is the one of github.com/malyna2/dotnet-handbook: numbered Markdown files,
this script, and a dependency-free reader in site/. The sources are:

  pages/00-*.md     the home page (route through the course)
  modules/NN-*.md   one file per module, "# Модуль N: …", ordered by numeric prefix
  practice/NN-*.md  the practice kit of Module 9 (plan, tracker, weekly review), "# Практика: …"
  pages/99-*.md     What's New

Files starting with "_" and files without a numeric prefix are ignored. The estimated read-time
line under each page heading is (re)generated on every build from the page's own word count;
any hand-written read-time line is replaced. Old page slugs resolve through pages/_aliases.json,
which is written into content.js as window.ALIASES.

Slugs and heading ids are Latin transliterations of the Ukrainian titles (see TRANSLIT), so
addresses look like #/modul-0-fundament. site/app.js and verify/booklib.py use the same table.
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_JS = os.path.join(ROOT, "site", "content.js")
OUT_MD = os.path.join(ROOT, "main.md")
ALIASES_FILE = os.path.join(ROOT, "pages", "_aliases.json")
HOME_TITLE = "Хендбук спілкування"

# Sidebar sections, by module number. Practice pages join Module 9; What's New is last.
PARTS = [
    (0, 2, "Основа: з нуля до першої розмови"),
    (3, 5, "Розмова, яка тримається"),
    (6, 8, "Вплив, сцена, робота"),
    (9, 9, "Системна практика"),
]
PRACTICE_PART = "Системна практика"
WHATS_NEW_PART = "Що нового"

TRANSLIT = {"а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "є": "ie",
            "ж": "zh", "з": "z", "и": "y", "і": "i", "ї": "i", "й": "i", "к": "k", "л": "l",
            "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
            "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch", "ь": "",
            "ю": "iu", "я": "ia", "'": "", "’": "", "ʼ": ""}


def translit(text):
    return "".join(TRANSLIT.get(ch, ch) for ch in text.lower())


def slugify(text):
    """The same rule as headingSlug() in site/app.js (JavaScript's \\w is ASCII-only)."""
    s = re.sub(r"[^A-Za-z0-9_\s-]", "", translit(text.strip()))
    return re.sub(r"[\s_]+", "-", s).strip("-") or "section"


def word_stats(md):
    """Total words and words-inside-code-fences (code reads slower)."""
    in_code = total = code = 0
    for ln in md.split("\n"):
        if ln.startswith("```"):
            in_code = not in_code
            continue
        w = len(ln.split())
        total += w
        if in_code:
            code += w
    return total, total - code, code


def with_readtime(md, skip):
    """Strip any existing read-time line and inject a freshly computed one after the first H1."""
    lines = [ln for ln in md.split("\n") if not ln.startswith("_⏱")]
    if skip:
        return "\n".join(lines)
    total, prose, code = word_stats("\n".join(lines))
    mins = (prose * 10 // 200 + code * 10 // 60 + 5) // 10   # ~200 wpm prose, ~60 wpm code
    mins = max(5, int(round(mins / 5.0)) * 5)                 # nearest 5 minutes
    if mins >= 60:
        h, m = divmod(mins, 60)
        label = ("%d год" % h) + (" %d хв" % m if m else "")
    else:
        label = "%d хв" % mins
    rt = "_⏱️ Орієнтовний час читання: ~%s · %d слів (без урахування вправ)_" % (label, total)
    out = []
    for ln in lines:
        out.append(ln)
        if re.match(r"^#\s+", ln):
            rest = lines[len(out):]
            while rest and rest[0].strip() == "":
                rest.pop(0)
            return "\n".join(out + ["", rt, ""] + rest)
    return "\n".join([rt, ""] + lines)


def sources():
    """(order key, kind, stem, path) for every page of the book, in reading order."""
    found = []
    for kind in ("pages", "modules", "practice"):
        for path in glob.glob(os.path.join(ROOT, kind, "*.md")):
            stem = os.path.basename(path)[:-3]
            m = re.match(r"^(\d+)", stem)
            if stem.startswith("_") or not m:
                continue
            num = int(m.group(1))
            if kind == "pages":
                rank = 0 if num < 50 else 3
            else:
                rank = 1 if kind == "modules" else 2
            found.append(((rank, num, stem), kind, stem, path))
    found.sort()
    return found


def part_for(kind, num):
    if kind == "practice":
        return PRACTICE_PART
    for lo, hi, label in PARTS:
        if lo <= num <= hi:
            return label
    return "Інше"


def build():
    book, md_parts = [], []
    for (rank, num, _), kind, stem, path in sources():
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        is_home = kind == "pages" and rank == 0
        is_news = kind == "pages" and rank == 3
        md = with_readtime(raw, is_home or is_news)
        m = re.search(r"^#\s+(.+)$", md, re.MULTILINE)
        title = m.group(1).strip() if m else stem
        nav, num_label, group = title, "", "book"
        if kind == "modules":
            mm = re.match(r"^Модуль\s+(\d+):\s*(.*)$", title)
            if not mm:
                raise SystemExit("%s: the title must be '# Модуль N: …'" % stem)
            num_label, nav = mm.group(1), mm.group(2)
            part = part_for(kind, int(mm.group(1)))
        elif kind == "practice":
            nav = re.sub(r"^Практика:\s*", "", title)
            num_label, part = "П", PRACTICE_PART
        elif is_home:
            nav, title, part, group = "Маршрут курсу", HOME_TITLE, "__home__", "home"
        else:
            part = WHATS_NEW_PART
        book.append({"id": "%s/%s" % (kind, stem), "slug": slugify(title), "title": title,
                     "nav": nav, "part": part, "group": group, "num": num_label, "md": md})
        md_parts.append(md)

    slugs = [c["slug"] for c in book]
    dupes = sorted({s for s in slugs if slugs.count(s) > 1})
    if dupes:
        raise SystemExit("Two pages share a slug: " + ", ".join(dupes))

    aliases = {}
    if os.path.exists(ALIASES_FILE):
        with open(ALIASES_FILE, encoding="utf-8") as f:
            aliases = json.load(f)
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("window.BOOK = ")
        json.dump(book, f, ensure_ascii=False)
        f.write(";\nwindow.ALIASES = ")
        json.dump(aliases, f, ensure_ascii=False)
        f.write(";\n")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n\n---\n\n".join(md_parts) + "\n\n---\n\n")
    print("Wrote %s — %d pages, %d KB" % (OUT_JS, len(book), os.path.getsize(OUT_JS) / 1024))
    print("Wrote %s — %d words" % (OUT_MD, sum(len(p.split()) for p in md_parts)))


if __name__ == "__main__":
    build()
