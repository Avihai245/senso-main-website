# Senso main website

Static marketing site for https://sensoai.io (English + es / fr / de / he / ar), exported from Claude Design.

- `index.html` – English (default), `<lang>/index.html` – translated pages
- `i18n.js` – translation dictionary, `assets/` – images
- `robots.txt`, `sitemap.xml`, `llms.txt` – SEO / AI crawlers

## Deployment (AWS Amplify)
No build step. `amplify.yml` publishes the repository root as-is; `customHttp.yml` sets caching and security headers.
Pushing to `main` triggers an Amplify deploy.

## Local preview
```bash
python3 -m http.server 8000
```

## Homepage v2 (new page order, private-chat messaging, hard FAQ)
The restructured homepage is generated, not hand-edited:

- `_src/home-base/<lang>.html` – the homepages as they were before the change (the source)
- `_src/home_v2.py` – the order of the sections, the added texts per language, and every structural change
- `_src/home-v2/v2.css`, `_src/home-v2/v2.js` – the added styles and script

```bash
python3 _src/home_v2.py preview      # writes /preview/ and /preview/<lang>/ for all six languages (noindex), for review
python3 _src/home_v2.py live         # writes /index.html and /<lang>/index.html
python3 _src/home_v2.py preview fr   # one language only
```

A campaign link can open the page on the promise of its ad: `?topic=bullying`
(also `exclusion`, `strangers`, `harassment`, `distress`) puts that word first in the headline.

## Page speed (PageSpeed / Core Web Vitals)
`_src/perf.py` runs at the end of every homepage build and changes only how the page is delivered:

- fonts come from `/assets/v1/fonts/` (same families and weights as before, no Google Fonts request)
- the headline's letters travel with the page (`_src/h1-fonts/`), so the first screen never jumps; when a headline
  gets a new character the build needs `pip install fonttools brotli` once to rebuild that file
- Google Analytics keeps the settings of `/analytics.js`, inlined; the gtag library loads after the page
- the logo is a small WebP
- `consent.js` (all pages): Google Tag Manager with the Meta Pixel, and Microsoft Clarity (project `z5jj04w420`, shared with the app), load for every visitor, with their first action on
  the page or 3 seconds after it has loaded; the cookie banner is a notice with one close button, not a choice

`/assets/v1/` is cached for a year (`customHttp.yml`): a changed file there needs a new name or a new folder (`v2`).
