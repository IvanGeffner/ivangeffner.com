"""Generate the publication list in index.html from cv/own-bib.bib.

Usage:  python build_pubs.py

Only the Python standard library is needed. The script replaces everything between
<!-- PUBS:START --> and <!-- PUBS:END --> in index.html; the rest of the page is
edited by hand. See the header of cv/own-bib.bib for the website-only fields.
"""

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BIB = ROOT / "cv" / "own-bib.bib"
PAGE = ROOT / "index.html"
START, END = "<!-- PUBS:START -->", "<!-- PUBS:END -->"
OWN_SURNAME = "Geffner"

# Order and labels of the topic filters. Keys are the values used in `topics`.
TOPICS = {
    "mediators": "Mediators & cheap talk",
    "infodesign": "Information design",
    "welfare": "Commitments & welfare",
    "distributed": "Distributed computing",
    "combinatorics": "Combinatorics",
}

# Fields that only the website uses; they are left out of the BibTeX shown to visitors.
WEBSITE_FIELDS = {"shortvenue", "topics", "arxiv", "pdf", "weburl", "keywords", "abstract"}

warnings = []


# ---------------------------------------------------------------- BibTeX parsing

def parse_bib(text):
    """Return a list of entries: {'type', 'key', 'fields': {name: raw value}} in file order."""
    entries, i, n = [], 0, len(text)
    while True:
        at = text.find("@", i)
        if at < 0:
            return entries
        # Skip '@' inside comment lines.
        line_start = text.rfind("\n", 0, at) + 1
        if text[line_start:at].lstrip().startswith("%"):
            i = at + 1
            continue
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").match(text, at)
        if not m:
            i = at + 1
            continue
        etype, key, i = m.group(1).lower(), m.group(2), m.end()
        fields = {}
        while i < n:
            while i < n and text[i] in " \t\r\n,":
                i += 1
            if i < n and text[i] == "}":
                i += 1
                break
            fm = re.compile(r"(\w[\w-]*)\s*=\s*").match(text, i)
            if not fm:
                sys.exit(f"Cannot parse field in entry {key} near: {text[i:i + 40]!r}")
            name, i = fm.group(1).lower(), fm.end()
            if text[i] == "{":
                depth, j = 0, i
                while j < n:
                    if text[j] == "{":
                        depth += 1
                    elif text[j] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                value, i = text[i + 1:j], j + 1
            elif text[i] == '"':
                j = text.index('"', i + 1)
                value, i = text[i + 1:j], j + 1
            else:
                vm = re.compile(r"[^,}\s]+").match(text, i)
                value, i = vm.group(0), vm.end()
            fields[name] = " ".join(value.split())
        entries.append({"type": etype, "key": key, "fields": fields})


# ---------------------------------------------------------------- LaTeX to HTML

MATH_SYMBOLS = {
    r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\in": "∈", r"\notin": "∉",
    r"\log": " log ", r"\cdot": "·", r"\times": "×", r"\neq": "≠", r"\infty": "∞",
    r"\epsilon": "ε", r"\varepsilon": "ε", r"\delta": "δ", r"\sigma": "σ", r"\Gamma": "Γ",
}


def math_to_html(src):
    s = src
    # \vec{x} or \vecx  ->  x with an arrow above
    s = re.sub(r"\\vec\s*\{([^{}]*)\}", lambda m: m.group(1) + "\u20d7", s)
    s = re.sub(r"\\vec\s*(\S)", lambda m: m.group(1) + "\u20d7", s)
    for cmd, sym in sorted(MATH_SYMBOLS.items(), key=lambda kv: -len(kv[0])):
        s = re.sub(re.escape(cmd) + r"(?![A-Za-z])", sym, s)
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\^(\S)", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"_(\S)", r"<sub>\1</sub>", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s*([≤≥∈∉≠=+])\s*", r" \1 ", s).replace("&lt;", " &lt; ").replace("&gt;", " &gt; ")
    s = re.sub(r"\s+", " ", s).strip()
    return f'<span class="math">{s}</span>'


def latex_to_html(text, where):
    """Convert the small subset of LaTeX found in titles and abstracts to HTML."""
    s = html.escape(text, quote=False)
    s = re.sub(r"\$([^$]+)\$", lambda m: math_to_html(m.group(1)), s)
    s = re.sub(r"\\(?:emph|textit)\{([^{}]*)\}", r"<em>\1</em>", s)
    s = re.sub(r"\\textbf\{([^{}]*)\}", r"<strong>\1</strong>", s)
    s = s.replace("---", "—").replace("--", "–").replace("~", " ").replace(r"\&", "&amp;")
    s = re.sub(r"(?<!<)\{([^{}<>]*)\}", r"\1", s)  # protective braces like {Nash}
    leftover = re.findall(r"\\[A-Za-z]+", s)
    if leftover:
        warnings.append(f"{where}: unconverted LaTeX {sorted(set(leftover))}")
    return s


def plain(text):
    return re.sub(r"[{}]", "", text).replace("--", "–").replace("~", " ")


# ---------------------------------------------------------------- Formatting

def format_author(name):
    if "," in name:
        last, first = [p.strip() for p in name.split(",", 1)]
    else:
        parts = name.split()
        last, first = parts[-1], " ".join(parts[:-1])
    initials = " ".join(p[0] + "." for p in re.split(r"[\s.]+", first) if p)
    full = f"{initials} {last}".strip()
    if last == OWN_SURNAME:
        return f"<b>{html.escape(full)}</b>"
    return html.escape(full)


def kind_of(entry):
    f = entry["fields"]
    if entry["type"] == "phdthesis":
        return "thesis"
    if f.get("journal", "").lower().startswith("arxiv"):
        return "preprint"
    if entry["type"] == "inproceedings":
        return "conference"
    return "journal"


def bibtex_for(entry):
    f = {k: v for k, v in entry["fields"].items() if k not in WEBSITE_FIELDS}
    if "arxiv" in entry["fields"]:
        f["eprint"] = entry["fields"]["arxiv"]
        f["archiveprefix"] = "arXiv"
    width = max(len(k) for k in f)
    body = ",\n".join(f"  {k.ljust(width)} = {{{v}}}" for k, v in f.items())
    return f"@{entry['type']}{{{entry['key']},\n{body}\n}}"


def render_entry(e):
    f = e["fields"]
    where = e["key"]
    kind = kind_of(e)
    topics = [t.strip() for t in f.get("topics", "").split(",") if t.strip()]
    for t in topics:
        if t not in TOPICS:
            warnings.append(f"{where}: unknown topic '{t}' (known: {', '.join(TOPICS)})")
    if not topics:
        warnings.append(f"{where}: no topics")

    title = latex_to_html(f["title"], where)
    authors = ", ".join(format_author(a) for a in f["author"].split(" and "))
    full_venue = plain(f.get("journal") or f.get("booktitle") or f.get("school") or "")
    label = f.get("shortvenue") or ("Preprint" if kind == "preprint" else full_venue)

    main_url = None
    links = []
    if "arxiv" in f:
        url = f"https://arxiv.org/abs/{f['arxiv']}"
        main_url = url
        links.append(f'<a href="{url}">arXiv</a>')
    if "pdf" in f:
        links.append(f'<a href="{html.escape(f["pdf"])}">PDF</a>')
        main_url = main_url or f["pdf"]
    if "doi" in f:
        url = f"https://doi.org/{f['doi']}"
        links.append(f'<a href="{url}">DOI</a>')
        main_url = main_url or url
    if "weburl" in f:
        name = "Thesis" if kind == "thesis" else "Journal"
        links.append(f'<a href="{html.escape(f["weburl"])}">{name}</a>')
        main_url = main_url or f["weburl"]

    title_html = f'<a href="{html.escape(main_url)}">{title}</a>' if main_url else title

    # Abstract / BibTeX panels. Without JavaScript they are simply shown; the page script
    # hides them and reveals the toggle buttons.
    buttons, panels = [], []
    if "abstract" in f:
        pid = f"abs-{e['key']}"
        buttons.append(f'<button type="button" class="toggle" aria-expanded="false" aria-controls="{pid}" hidden>Abstract</button>')
        panels.append(f'<div class="panel abstract" id="{pid}">{latex_to_html(f["abstract"], where + " abstract")}</div>')
    pid = f"bib-{e['key']}"
    buttons.append(f'<button type="button" class="toggle" aria-expanded="false" aria-controls="{pid}" hidden>BibTeX</button>')
    panels.append(f'<div class="panel bibtex" id="{pid}"><button type="button" class="copy" hidden>Copy</button>'
                  f'<pre>{html.escape(bibtex_for(e))}</pre></div>')

    venue_title = f' title="{html.escape(full_venue)}"' if full_venue and full_venue != label else ""
    return (
        f'      <li class="pub" data-topics="{" ".join(topics)}">\n'
        f'        <p class="title">{title_html}</p>\n'
        f'        <p class="authors">{authors}</p>\n'
        f'        <div class="meta"><span class="venue venue-{kind}"{venue_title}>{html.escape(label)}</span>'
        f'{"".join(links)}{"".join(buttons)}</div>\n'
        f'        {"".join(panels)}\n'
        f'      </li>'
    )


def render(entries):
    counts = {t: sum(t in e["fields"].get("topics", "") for e in entries) for t in TOPICS}
    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">All <span>{len(entries)}</span></button>']
    chips += [f'<button type="button" class="chip" data-filter="{t}" aria-pressed="false">'
              f'{html.escape(label)} <span>{counts[t]}</span></button>'
              for t, label in TOPICS.items() if counts[t]]
    out = [START, '    <div class="filters" role="group" aria-label="Filter publications by topic">',
           "      " + "\n      ".join(chips), "    </div>"]

    years = []
    for e in entries:
        y = e["fields"]["year"]
        if y not in years:
            years.append(y)
    for y in sorted(years, reverse=True):
        out.append(f'    <div class="year-group">\n      <h3 class="year">{y}</h3>\n      <ul class="pubs">')
        out += [render_entry(e) for e in entries if e["fields"]["year"] == y]
        out.append("      </ul>\n    </div>")
    out.append("    " + END)
    return "\n".join(out)


def main():
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    for e in entries:
        missing = [k for k in ("title", "author", "year") if k not in e["fields"]]
        if missing:
            sys.exit(f"{e['key']}: missing {', '.join(missing)}")

    page = PAGE.read_text(encoding="utf-8")
    if page.count(START) != 1 or page.count(END) != 1:
        sys.exit(f"index.html must contain {START} and {END} exactly once")
    before, rest = page.split(START)
    _, after = rest.split(END)
    new_page = before + render(entries) + after
    PAGE.write_text(new_page, encoding="utf-8", newline="\n")

    print(f"Wrote {len(entries)} publications to index.html")
    for w in warnings:
        print("WARNING:", w)
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
