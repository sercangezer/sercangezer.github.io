#!/usr/bin/env python3
"""Build the two published pages from src/page.html.

src/page.html holds both languages: elements with class "tr" or "en".
This writes  index.html     (Turkish, served at /)
and          en/index.html  (English, served at /en/)
keeping only one language in each file.   Usage: python3 scripts/build.py
"""
import json, pathlib, re
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sercangezer.com.tr/"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

# Head and chrome differences of the English page: (Turkish text in src, English replacement).
EN = [
    ('<html lang="tr" data-lang="tr"', '<html lang="en" data-lang="en"'),
    ('<meta name="description" content="Sercan Gezer — Lead On-Premise Kubernetes &amp; Platform Engineer ve CNCF Kubestronaut (CKA, CKAD, CKS, KCNA, KCSA). Air-gapped on-premise Kubernetes, Linux, DevOps, IaC, GitOps ve gözlemlenebilirlik. Ankara.">',
     '<meta name="description" content="Sercan Gezer — Lead On-Premise Kubernetes &amp; Platform Engineer and CNCF Kubestronaut (CKA, CKAD, CKS, KCNA, KCSA). Air-gapped on-premise Kubernetes, Linux, DevOps, IaC, GitOps and observability. Ankara, Türkiye.">'),
    ('<link rel="canonical" href="%s">' % SITE, '<link rel="canonical" href="%sen/">' % SITE),
    ('<meta property="og:description" content="CNCF Kubestronaut. Air-gapped, on-premise Kubernetes platformları: Linux, IaC, GitOps, gözlemlenebilirlik ve Day-2 operasyonları.">',
     '<meta property="og:description" content="CNCF Kubestronaut. Air-gapped, on-premise Kubernetes platforms: Linux, IaC, GitOps, observability and Day-2 operations.">'),
    ('<meta property="og:url" content="%s">' % SITE, '<meta property="og:url" content="%sen/">' % SITE),
    ('<meta property="og:locale" content="tr_TR">', '<meta property="og:locale" content="en_US">'),
    ('<meta property="og:locale:alternate" content="en_US">', '<meta property="og:locale:alternate" content="tr_TR">'),
    ('"@type":"ProfilePage","url":"%s"' % SITE, '"@type":"ProfilePage","url":"%sen/"' % SITE),
    ('<nav aria-label="Bölümler">', '<nav aria-label="Sections">'),
    ('<a class="tg" id="langBtn" href="/en/" hreflang="en" lang="en" aria-label="English">EN</a>',
     '<a class="tg" id="langBtn" href="/" hreflang="tr" lang="tr" aria-label="Türkçe">TR</a>'),
]


class OneLanguage(HTMLParser):
    """Re-emit the document, dropping elements of the other language and
    unwrapping <span class="tr|en"> wrappers of the kept one."""

    def __init__(self, keep):
        super().__init__(convert_charrefs=False)
        self.keep, self.drop = keep, ("en" if keep == "tr" else "tr")
        self.out, self.skip, self.stack = [], 0, []

    def emit(self, text):
        if not self.skip:
            self.out.append(text)

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        if tag in VOID:
            return self.emit(raw)
        classes = (dict(attrs).get("class") or "").split()
        if self.skip:
            self.skip += 1
            return self.stack.append("skip")
        if self.drop in classes:
            self.skip = 1
            return self.stack.append("skip")
        if tag == "span" and classes == [self.keep]:
            return self.stack.append("unwrap")
        if self.keep in classes:
            rest = " ".join(c for c in classes if c != self.keep)
            raw = re.sub(r'class="[^"]*"', 'class="%s"' % rest, raw, count=1)
        self.stack.append("keep")
        self.out.append(raw)

    def handle_startendtag(self, tag, attrs):
        self.emit(self.get_starttag_text())

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        kind = self.stack.pop()
        if kind == "skip":
            self.skip -= 1
        elif kind == "keep":
            self.out.append("</%s>" % tag)

    def handle_data(self, data): self.emit(data)
    def handle_entityref(self, name): self.emit("&%s;" % name)
    def handle_charref(self, name): self.emit("&#%s;" % name)
    def handle_comment(self, data): self.emit("<!--%s-->" % data)
    def handle_decl(self, decl): self.emit("<!%s>" % decl)


def build(lang):
    src = (ROOT / "src" / "page.html").read_text(encoding="utf-8")
    if lang == "en":
        for old, new in EN:
            if src.count(old) != 1:
                raise SystemExit("build.py: expected exactly one match in src/page.html for:\n  " + old)
            src = src.replace(old, new)
    parser = OneLanguage(lang)
    parser.feed(src)
    parser.close()
    html = "".join(parser.out)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        json.loads(m.group(1))  # fail loudly on broken structured data
    out = ROOT / ("index.html" if lang == "tr" else "en/index.html")
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("wrote", out.relative_to(ROOT), len(html), "bytes")


if __name__ == "__main__":
    build("tr")
    build("en")
