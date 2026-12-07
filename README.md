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
