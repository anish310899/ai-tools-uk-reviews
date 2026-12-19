# AI Tools UK

Static affiliate site, hosted free on GitHub Pages at https://anish310899.github.io/ai-tools-uk-reviews/

## Editing
- Pages live in `tools/src/*.html` (a JSON meta block, then the body). Never edit the generated HTML at the repo root.
- Affiliate links live in one place: `tools/site.json` → `links`. Paste your affiliate URL into `url`, set `"affiliate": true`, rebuild, and every button on the site updates.
- Email sign-up: put your Kit or MailerLite form action URL in `email_form_action`.
- Analytics: paste a cookie-free snippet (GoatCounter or Cloudflare Web Analytics) into `analytics_snippet`.
- Rebuild: `python3 tools/build.py`, then commit.

## SEO built in
Canonical URLs, Open Graph tags, JSON-LD (Article, ItemList, FAQPage, BreadcrumbList, WebSite), `sitemap.xml`, `noindex` on `/go/` and drafts, a 404 page.
Submit `sitemap.xml` in Google Search Console once you verify the site.

## Automation
`.github/workflows/link-check.yml` checks every link each Monday and fails if one breaks.
