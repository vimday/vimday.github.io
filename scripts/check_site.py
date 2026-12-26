"""Check the generated site offline. Run after scripts/build.py."""

from functools import cache
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOST = (ROOT / "CNAME").read_text().strip()
SITE = f"https://{HOST}/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.url = SITE + path.relative_to(ROOT).as_posix().removesuffix("index.html")
        self.ids = set()
        self.refs = []
        self.alternates = []
        self.switches = []
        self.region = self.lang = None
        self.indexed = True
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_endtag(self, tag):
        if tag == self.region:
            self.region = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if tag == "html":
            self.lang = a.get("lang")
        if tag in ("header", "footer"):
            self.region = tag
        if "id" in a:
            if a["id"] in self.ids:
                raise SystemExit(f"{self.path}:{line}: duplicate id {a['id']}")
            self.ids.add(a["id"])

        switch = "language" in a.get("class", "").split()
        if switch or (tag == "a" and "hreflang" in a):
            if not switch or tag != "a" or self.region != "footer":
                raise SystemExit(f"{self.path}:{line}: language switch must be a footer a.language")
            self.switches.append((a.get("lang"), a.get("hreflang"), urljoin(self.url, a.get("href", ""))))
        if tag == "link" and a.get("rel") == "alternate":
            self.alternates.append((a.get("hreflang"), a.get("href")))
        if tag == "meta":
            content = a.get("content", "")
            if a.get("name") == "robots" and "noindex" in content.lower():
                self.indexed = False
            if a.get("http-equiv") == "refresh":
                self.refs.append((line, content.partition("url=")[2]))
            if a.get("property") == "og:image":
                self.refs.append((line, content))
        for key in ("for", "aria-controls", "aria-labelledby", "aria-describedby"):
            for target in a.get(key, "").split():
                self.refs.append((line, f"#{target}"))
        for key in ("href", "src", "data-wide", "data-small", "poster"):
            if key in a:
                self.refs.append((line, a[key]))
        for item in a.get("srcset", "").split(","):
            if item.strip():
                self.refs.append((line, item.split()[0]))


@cache
def version(path):
    return sha256(path.read_bytes()).hexdigest()[:10]


def check_reference(page, line, ref, pages):
    where = f"{page.path}:{line}: {ref!r}"
    if not ref:
        raise SystemExit(f"{where} empty reference")
    url = urlsplit(urljoin(page.url, ref))
    if url.hostname != HOST:
        return
    path = (ROOT / unquote(url.path.lstrip("/"))).resolve()
    if not path.is_relative_to(ROOT):
        raise SystemExit(f"{where} outside site")
    if path.is_dir():
        path /= "index.html"
    if not path.is_file():
        raise SystemExit(f"{where} missing file")
    if url.fragment and path in pages and unquote(url.fragment) not in pages[path].ids:
        raise SystemExit(f"{where} missing anchor")
    versions = parse_qs(url.query, keep_blank_values=True).get("v")
    if versions is not None and versions != [version(path)]:
        raise SystemExit(f"{where} expected v={version(path)}")


def check_site():
    pages = {ROOT / "404.html": Page(ROOT / "404.html")}
    for path in sorted(ROOT.rglob("index.html")):
        if any(
            p.startswith(".") or p in ("content", "tmp", "node_modules") for p in path.relative_to(ROOT).parts
        ):
            continue
        pages[path] = Page(path)
    expected = {}
    for page in pages.values():
        for line, ref in page.refs:
            check_reference(page, line, ref, pages)

        route = page.url.removeprefix(SITE)
        lang, other = ("zh-Hans", "en") if route.startswith("zh/") else ("en", "zh-Hans")
        base = "" if route == "404.html" else route.removeprefix("zh/")
        pair = {"en": SITE + base, "zh-Hans": SITE + "zh/" + base}
        if page.lang != lang:
            raise SystemExit(f"{page.path}: expected html lang={lang}")
        if page.switches != [(other, other, pair[other])]:
            raise SystemExit(f"{page.path}: expected one footer .language link ({other}) to {pair[other]}")
        if page.indexed:
            links = {**pair, "x-default": pair["en"]}
            if len(page.alternates) != len(links) or dict(page.alternates) != links:
                raise SystemExit(f"{page.path}: expected hreflang links {links}")
            expected[page.url] = pair

    by_url = {page.url: page for page in pages.values()}
    for url, pair in expected.items():
        if not all(peer in expected for peer in pair.values()):
            raise SystemExit(f"{url}: missing indexable translation")
        if url == pair["en"]:
            mismatch = by_url[url].ids ^ by_url[pair["zh-Hans"]].ids
            if mismatch:
                raise SystemExit(f"{url}: translation anchor mismatch {sorted(mismatch)}")

    seen = set()
    for entry in ElementTree.parse(ROOT / "sitemap.xml").getroot():
        loc = entry.findtext("{*}loc")
        if loc not in expected or loc in seen:
            raise SystemExit(f"sitemap.xml: unexpected or duplicate URL {loc}")
        seen.add(loc)
        links = entry.findall("{*}link[@rel='alternate']")
        if len(links) != 2 or {a.get("hreflang"): a.get("href") for a in links} != expected[loc]:
            raise SystemExit(f"sitemap.xml: wrong alternate links for {loc}")
    if missing := expected.keys() - seen:
        raise SystemExit(f"sitemap.xml: missing {sorted(missing)}")
    print(
        f"Checked {len(pages)} pages, {sum(len(p.refs) for p in pages.values())} references and {len(seen)} sitemap entries."
    )


if __name__ == "__main__":
    check_site()
