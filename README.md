# sercangezer.com.tr

Personal portfolio of **Sercan Gezer** — Lead On-Premise Kubernetes & Platform Engineer, CNCF Kubestronaut.

- Türkçe: <https://sercangezer.com.tr/>
- English: <https://sercangezer.com.tr/en/>
- LinkedIn: <https://www.linkedin.com/in/sercangezer/>

A single static, terminal-styled page: no framework, no external requests. Hosted on GitHub Pages from the `main` branch.

## Editing

All content lives in one file, `src/page.html`, which holds both languages: elements with class `tr` are Turkish, elements with class `en` are English.

After changing it, regenerate the two published pages and commit them together with the source:

```sh
python3 scripts/build.py
```

This writes `index.html` (Turkish, served at `/`) and `en/index.html` (English, served at `/en/`). Do not edit those two files by hand; they are overwritten on every build.

To preview locally:

```sh
python3 -m http.server 8765
# http://localhost:8765/  and  http://localhost:8765/en/
```

## Files

| Path | Purpose |
|---|---|
| `src/page.html` | Source page with both languages |
| `scripts/build.py` | Generates `index.html` and `en/index.html` (Python 3, no dependencies) |
| `404.html` | Redirects unknown addresses to the home page |
| `SercanGEZER_Lead_Kubernetes_Platform_Engineer.pdf` | Résumé offered by the download button |
| `assets/og-image.png` | Preview image shown when the link is shared |
| `sitemap.xml`, `robots.txt` | Search engine settings |
| `google*.html`, `yandex_*.html` | Search console ownership verification |
| `CNAME` | Custom domain for GitHub Pages |
