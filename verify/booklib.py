"""The handbook as the reader app sees it, for the checks in verify/.

Mirrors build_site.py (page discovery, slugs) and site/app.js (heading ids, headingOwner, link
resolution) closely enough to answer whether a link resolves without a browser.
"""
import os, re, sys

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, REPO)
import build_site  # noqa: E402

js_slug = build_site.slugify     # app.js headingSlug and build_site.slugify share one rule


class Chapter:
    def __init__(self, rank, stem, path):
        self.rank, self.stem, self.path = rank, stem, path
        self.md = open(path, encoding="utf-8").read()
        t = re.search(r"^#\s+(.+)$", self.md, re.M)
        title = t.group(1).strip() if t else stem
        self.title = build_site.HOME_TITLE if rank == 0 else title
        self.slug = js_slug(self.title)
        self.lines = [l for l in self.md.split("\n") if not l.startswith("_⏱")]
        self.headings = []                      # (line index, level, id), as render() assigns ids
        used, fenced = {}, False
        for i, line in enumerate(self.lines):
            if line.startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            inner = re.sub(r"^(>\s?)+", "", line)
            h = re.match(r"^(#{1,6})\s+(.*)$", inner)
            if h:
                base = js_slug(h.group(2).strip())
                used[base] = used.get(base, 0) + 1
                self.headings.append((i, len(h.group(1)), base if used[base] == 1 else "%s-%d" % (base, used[base])))
        self.ids = {h[2] for h in self.headings}

    def section(self, hid):
        """The lines of the section whose heading has id `hid`, subsections included."""
        for n, (i, lvl, x) in enumerate(self.headings):
            if x == hid:
                end = next((j for j, l2, _ in self.headings[n + 1:] if l2 <= lvl), len(self.lines))
                return self.lines[i:end]
        return None


def load_book():
    return [Chapter(key[0], stem, path) for key, _kind, stem, path in build_site.sources()]


def heading_owner(book):
    """app.js headingOwner: id -> the one chapter slug that has it. Raw lines, fences included;
    ids found in more than one chapter are dropped (returned separately)."""
    owner, dupe = {}, set()
    for c in book:
        used = {}
        for line in c.md.split("\n"):
            if re.match(r"^#{1,6}[ \t]+.*$", line):
                base = js_slug(re.sub(r"^#{1,6}[ \t]+", "", line).strip())
                used[base] = used.get(base, 0) + 1
                i = base if used[base] == 1 else "%s-%d" % (base, used[base])
                if i in owner and owner[i] != c.slug:
                    dupe.add(i)
                owner.setdefault(i, c.slug)
    for d in dupe:
        owner.pop(d, None)
    return owner, dupe


def links_outside_code(lines):
    """(line index, target) for every Markdown link outside fences and inline code."""
    out, fenced = [], False
    for n, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        text = re.sub(r"`[^`]+`", "", line)
        for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
            out.append((n, target))
    return out


def aliases():
    """pages/_aliases.json: an old page address -> the page that holds it now."""
    import json
    p = build_site.ALIASES_FILE
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


_ALIASES = None


def resolve(book, chapter, target, owner, from_whats_new=False):
    """Where app.js sends a click on `#target` from `chapter`: (chapter, heading id or None), or
    None if the click goes nowhere. An old chapter address resolves through its alias."""
    global _ALIASES
    if _ALIASES is None:
        _ALIASES = aliases()
    by_slug = {c.slug: c for c in book}
    t = target[1:] if target.startswith("#") else target
    if t in by_slug:
        return by_slug[t], None
    if t in _ALIASES and _ALIASES[t] in by_slug:
        return by_slug[_ALIASES[t]], None
    if not from_whats_new and t in chapter.ids:
        return chapter, t
    o = owner.get(t)
    if o is not None and t in by_slug[o].ids:
        return by_slug[o], t
    return None
