#!/usr/bin/env python3
"""Self-check for the static portfolio. Python 3 standard library only.

Run from anywhere:  python3 tools/check.py
Prints PASS/FAIL (and INFO) lines; exits with status 1 if anything fails.
"""

import html
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = ["index", "kbtu", "subjects", "hobbies", "projects", "plans", "contact"]
NAV_HREFS = [p + ".html" for p in PAGES]
LANGS = ["kk", "ru", "en"]
REQUIRED = (
    [p + ".html" for p in PAGES]
    + ["css/style.css", "js/i18n.js", "js/nav.js", "js/contact.js"]
    + ["lang/%s.json" % c for c in LANGS]
    + ["icons/github.svg", "icons/mail.svg", "icons/menu.svg", "icons/external-link.svg"]
    + ["README.md", "AGENTS.md", "LICENSES.md", ".gitignore", "tools/check.py"]
)
OWNER_ADDS = ["img/portrait.webp"]
FORBIDDEN = [
    "package.json", "package-lock.json", "bun.lock", "bun.lockb", "bunfig.toml", "yarn.lock",
    "pnpm-lock.yaml", "node_modules", "src", "dist", "vite.config.ts", "vitest.config.ts",
    "tsconfig.json", "components.json", "eslint.config.js", ".prettierrc", ".prettierignore",
]
IGNORED_NAMES = {".git", ".DS_Store", "Thumbs.db", "__pycache__"}
CSP = "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'"
KK_LETTERS = "әғқңөұүһі"
MAX_PAGE_BYTES = 150 * 1024
ALLOWED_I18N_ATTRS = {"alt", "aria-label", "title", "placeholder"}
EXTERNAL_RE = re.compile(r"https?://", re.I)
GITHUB_RE = re.compile(r"^https://github\.com/[\w.\-/]*$")

results = []


def report(ok, name, detail=""):
    results.append(ok)
    line = "%s  %s" % ("PASS" if ok else "FAIL", name)
    if detail and not ok:
        line += "\n        -> " + detail
    print(line)


def info(name, detail):
    print("INFO  %s: %s" % (name, detail))


def path(rel):
    return os.path.join(ROOT, rel)


def read(rel):
    with open(path(rel), encoding="utf-8") as f:
        return f.read()


class Page(HTMLParser):
    """Collects what the checks need from one HTML file."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []          # (tag, attrs dict) in document order
        self.body_children = []     # first-level elements inside <body>
        self.depth_in_body = None
        self.stack = []
        self.script_text = []       # text inside <script>
        self.in_script = False
        self.header_depth = None
        self.header_links = []      # (href, attrs) of nav links inside <header>
        self.lang_buttons = []
        self.comments = []

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
            "source", "track", "wbr"}

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        self.elements.append((tag, a))
        if tag == "body":
            self.depth_in_body = len(self.stack) + 1
        elif self.depth_in_body is not None and len(self.stack) == self.depth_in_body:
            self.body_children.append((tag, a))
        if tag == "header" and self.header_depth is None:
            self.header_depth = len(self.stack)
        if self.header_depth is not None:
            if tag == "a" and "site-nav__link" in a.get("class", ""):
                self.header_links.append((a.get("href", ""), a))
            if tag == "button" and "data-lang" in a:
                self.lang_buttons.append((a.get("data-lang"), a.get("aria-pressed")))
        if tag == "script":
            self.in_script = True
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        if tag in self.VOID:
            return
        while self.stack:
            top = self.stack.pop()
            if top == tag:
                break
        if tag == "header" and self.header_depth is not None and len(self.stack) == self.header_depth:
            self.header_depth = -1  # header closed; ignore later headers

    def handle_data(self, data):
        if self.in_script and data.strip():
            self.script_text.append(data.strip())

    def handle_comment(self, data):
        self.comments.append(data)


def parse_attr_spec(spec):
    pairs = []
    for part in spec.split(";"):
        if ":" not in part:
            continue
        attr, key = part.split(":", 1)
        pairs.append((attr.strip(), key.strip()))
    return pairs


def main():
    print("Checking", ROOT)
    print()

    # ---------- Files ----------
    missing = [r for r in REQUIRED if not os.path.isfile(path(r))]
    report(not missing, "required files exist", ", ".join(missing))
    for r in OWNER_ADDS:
        if os.path.isfile(path(r)):
            size = os.path.getsize(path(r))
            report(size <= 200 * 1024, "%s is at most 200 KB" % r, "%d bytes" % size)
        else:
            info(r, "missing - the owner adds this file (not a failure)")
    present = [f for f in FORBIDDEN if os.path.exists(path(f))]
    report(not present, "forbidden files absent", ", ".join(present))

    allowed = set(REQUIRED) | set(OWNER_ADDS)
    extra = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_NAMES]
        for fn in filenames:
            if fn in IGNORED_NAMES:
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            if rel not in allowed:
                extra.append(rel)
    report(not extra, "no files outside the required tree", ", ".join(sorted(extra)))

    # ---------- JSON ----------
    dicts = {}
    for code in LANGS:
        try:
            raw = open(path("lang/%s.json" % code), "rb").read()
            dicts[code] = json.loads(raw.decode("utf-8"))
            ok = isinstance(dicts[code], dict) and all(
                isinstance(v, str) for v in dicts[code].values())
            report(ok, "lang/%s.json parses as flat UTF-8 string map" % code)
        except Exception as exc:  # noqa: BLE001 - report any parse problem
            report(False, "lang/%s.json parses" % code, str(exc))
            dicts[code] = {}

    base = set(dicts["kk"])
    diffs = []
    for code in ("ru", "en"):
        k = set(dicts[code])
        if k != base:
            diffs.append("%s: missing %s, extra %s" % (
                code, sorted(base - k)[:5], sorted(k - base)[:5]))
    report(not diffs, "kk/ru/en have identical key sets (%d keys)" % len(base), "; ".join(diffs))

    lt = ["%s:%s" % (c, k) for c in LANGS for k, v in dicts[c].items() if "<" in v]
    report(not lt, 'no "<" in any JSON value', ", ".join(lt[:10]))

    empty = ["%s:%s" % (c, k) for c in LANGS for k, v in dicts[c].items() if not v.strip()]
    report(not empty, "no empty JSON values", ", ".join(empty[:10]))

    kk_text = "".join(dicts["kk"].values())
    absent = [ch for ch in KK_LETTERS if ch not in kk_text]
    report(not absent, "Kazakh letters %s appear in kk.json" % " ".join(KK_LETTERS),
           "missing: " + " ".join(absent))

    # ---------- HTML ----------
    all_keys = set.intersection(*(set(d) for d in dicts.values())) if dicts else set()
    reference_header = None
    css_size = os.path.getsize(path("css/style.css")) if os.path.isfile(path("css/style.css")) else 0
    json_size = sum(os.path.getsize(path("lang/%s.json" % c)) for c in LANGS
                    if os.path.isfile(path("lang/%s.json" % c)))

    for page in PAGES:
        rel = page + ".html"
        if not os.path.isfile(path(rel)):
            continue
        src = read(rel)
        p = Page()
        p.feed(src)
        tags = p.elements
        problems = []

        # Document basics
        html_tag = next((a for t, a in tags if t == "html"), {})
        if html_tag.get("lang") != "kk":
            problems.append('<html lang="kk"> missing')
        if not any(t == "meta" and a.get("charset", "").upper() == "UTF-8" for t, a in tags):
            problems.append("meta charset UTF-8 missing")
        if not any(t == "meta" and a.get("http-equiv", "").lower() == "content-security-policy"
                   and a.get("content") == CSP for t, a in tags):
            problems.append("CSP meta missing or different")
        if not any(t == "meta" and a.get("name") == "description" for t, a in tags):
            problems.append("meta description missing")
        h1 = sum(1 for t, _ in tags if t == "h1")
        if h1 != 1:
            problems.append("%d <h1> elements" % h1)
        first = p.body_children[0] if p.body_children else (None, {})
        if not (first[0] == "a" and first[1].get("href") == "#main"
                and "skip-link" in first[1].get("class", "")):
            problems.append("skip-link to #main is not the first element in <body>")
        if not any(t == "main" and a.get("id") == "main" for t, a in tags):
            problems.append("<main id=\"main\"> missing")
        body = next((a for t, a in tags if t == "body"), {})
        if body.get("data-page") != page:
            problems.append('body data-page should be "%s"' % page)
        report(not problems, "%s: lang, charset, CSP, one h1, skip-link, main#main" % rel,
               "; ".join(problems))

        # Header
        problems = []
        hrefs = [h for h, _ in p.header_links]
        if hrefs != NAV_HREFS:
            problems.append("nav links %s" % hrefs)
        current = [h for h, a in p.header_links if a.get("aria-current") == "page"]
        if current != [rel]:
            problems.append("aria-current on %s (expected only %s)" % (current, rel))
        langs = [code for code, _ in p.lang_buttons]
        if langs != LANGS or any(pressed not in ("true", "false") for _, pressed in p.lang_buttons):
            problems.append("language buttons %s" % p.lang_buttons)
        toggle = [a for t, a in tags if t == "button" and "nav-toggle" in a.get("class", "")]
        if not toggle or "aria-expanded" not in toggle[0] or toggle[0].get("aria-controls") != "site-nav":
            problems.append("hamburger button needs aria-expanded and aria-controls=site-nav")
        start = src.find("<header")
        end = src.find("</header>")
        header_html = src[start:end].replace(' aria-current="page"', "")
        if reference_header is None:
            reference_header = header_html
        elif header_html != reference_header:
            problems.append("header differs from index.html (apart from aria-current)")
        report(not problems, "%s: identical header, 7 nav links, KK|RU|EN, aria-current" % rel,
               "; ".join(problems))

        # i18n keys
        missing_keys = []
        bad_attrs = []
        for t, a in tags:
            if "data-i18n" in a and a["data-i18n"] not in all_keys:
                missing_keys.append(a["data-i18n"])
            if "data-i18n-attr" in a:
                for attr, key in parse_attr_spec(a["data-i18n-attr"]):
                    if key not in all_keys:
                        missing_keys.append(key)
                    if attr not in ALLOWED_I18N_ATTRS:
                        bad_attrs.append(attr)
        for suffix in ("title", "description"):
            if "meta.%s.%s" % (page, suffix) not in all_keys:
                missing_keys.append("meta.%s.%s" % (page, suffix))
        report(not missing_keys and not bad_attrs,
               "%s: every data-i18n / data-i18n-attr key exists in kk, ru, en" % rel,
               "missing: %s; bad attrs: %s" % (sorted(set(missing_keys)), sorted(set(bad_attrs))))

        # Kazakh fallback text in the HTML matches kk.json
        unsynced = []
        for m in re.finditer(r'data-i18n="([^"]+)"[^>]*>([^<]*)</', src):
            key, shown = m.group(1), html.unescape(m.group(2)).strip()
            if key in dicts["kk"] and shown != dicts["kk"][key]:
                unsynced.append(key)
        title = re.search(r"<title>([^<]*)</title>", src)
        if not title or html.unescape(title.group(1)) != dicts["kk"].get("meta.%s.title" % page):
            unsynced.append("<title>")
        report(not unsynced, "%s: Kazakh fallback text matches kk.json" % rel,
               ", ".join(sorted(set(unsynced))))

        # Security
        problems = []
        if p.script_text:
            problems.append("inline <script> content")
        if any(t == "style" for t, _ in tags):
            problems.append("<style> element")
        for t, a in tags:
            if "style" in a:
                problems.append("style= on <%s>" % t)
            for name in a:
                if name.lower().startswith("on"):
                    problems.append("%s= on <%s>" % (name, t))
            if t == "script":
                if a.get("type") == "module":
                    problems.append('script type="module"')
                if "defer" not in a:
                    problems.append("script without defer: %s" % a.get("src"))
            for attr in ("src", "href", "srcset", "action", "poster", "data"):
                val = a.get(attr, "")
                if not EXTERNAL_RE.search(val):
                    continue
                if t == "a" and attr == "href" and GITHUB_RE.match(val):
                    rel_attr = set(a.get("rel", "").split())
                    if not {"noopener", "noreferrer"} <= rel_attr or a.get("target") != "_blank":
                        problems.append("github link without target=_blank rel=noopener noreferrer")
                else:
                    problems.append("external %s on <%s>: %s" % (attr, t, val))
        report(not problems, "%s: no inline script/style/on*, no external loads" % rel,
               "; ".join(sorted(set(problems))))

        # Images
        bad_imgs = [a.get("src") for t, a in tags if t == "img" and "alt" not in a
                    and "alt:" not in a.get("data-i18n-attr", "")]
        report(not bad_imgs, "%s: every <img> has alt" % rel, ", ".join(map(str, bad_imgs)))

        # Size
        scripts = [a.get("src") for t, a in tags if t == "script" and a.get("src")]
        js_size = sum(os.path.getsize(path(s)) for s in scripts if os.path.isfile(path(s)))
        total = os.path.getsize(path(rel)) + css_size + js_size + json_size
        report(total <= MAX_PAGE_BYTES,
               "%s: HTML+CSS+JS+JSON = %.1f KB (limit 150 KB)" % (rel, total / 1024.0))

    # ---------- CSS / JS ----------
    css = read("css/style.css")
    problems = []
    if EXTERNAL_RE.search(css):
        problems.append("http(s):// in CSS")
    if "@import" in css or "@font-face" in css:
        problems.append("@import or @font-face in CSS")
    report(not problems, "css/style.css: no external loads or web fonts", "; ".join(problems))

    for js in ("js/i18n.js", "js/nav.js", "js/contact.js"):
        code = read(js)
        problems = []
        for pattern, label in ((r"\.innerHTML\b", "innerHTML"), (r"\.outerHTML\b", "outerHTML"),
                               (r"\beval\s*\(", "eval"), (r"document\.write", "document.write"),
                               (r"new\s+Function\s*\(", "new Function"), (r"^\s*import\s", "import"),
                               (r"^\s*export\s", "export"), (r"https?://", "http(s):// URL"),
                               (r"insertAdjacentHTML", "insertAdjacentHTML")):
            if re.search(pattern, code, re.M):
                problems.append(label)
        report(not problems, "%s: no innerHTML/eval/document.write/imports/URLs" % js,
               ", ".join(problems))

    # ---------- TODO-CONTENT markers (content must be complete) ----------
    todo = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_NAMES and d != "tools"]
        for fn in sorted(filenames):
            if not fn.endswith((".html", ".json")):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            n = read(rel).count("TODO-CONTENT")
            if n:
                todo.append("%s: %d" % (rel, n))
    report(not todo, "no TODO-CONTENT markers in HTML or JSON", ", ".join(todo))

    print()
    failed = results.count(False)
    print("RESULT: %d PASS, %d FAIL" % (results.count(True), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
