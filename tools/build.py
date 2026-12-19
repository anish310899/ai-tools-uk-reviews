#!/usr/bin/env python3
"""Build the static site from tools/src/*.html into the repo root.

Each source file starts with a JSON block between <!--meta and -->, then the page body.
In bodies:
  {{root}}            relative path to the site root (works under the /ai-tools-uk-reviews/ subpath)
  {{go:slug}}         a "Try X" button through /go/slug/ (rel="sponsored nofollow")
  {{golink:slug|text}} an inline link through /go/slug/
  {{email}}           the email sign-up box
  {{checked}}         the "last checked" month from site.json

Run:  python3 tools/build.py
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(HERE, "site.json"), encoding="utf-8"))
SRC = os.path.join(HERE, "src")
BASE = CFG["base_url"].rstrip("/")
NAME = CFG["site_name"]

NAV = [("", "Home"), ("best-ai-voice-generators-uk/", "Voice"), ("best-ai-video-generators-uk/", "Video"),
       ("surfer-vs-frase/", "SEO"), ("about/", "About"), ("disclosure/", "Disclosure")]


def rel_root(out_path):
    if out_path == "404.html":
        return BASE + "/"
    depth = out_path.count("/")
    return "../" * depth if depth else "./"


def go_url(root, slug):
    if slug not in CFG["links"]:
        sys.exit(f"unknown go slug: {slug}")
    return f"{root}go/{slug}/"


def email_box(root):
    action = CFG.get("email_form_action", "").strip()
    if action:
        form = (f'<form action="{html.escape(action)}" method="post">'
                '<input type="email" name="email_address" placeholder="you@example.co.uk" required aria-label="Email address">'
                '<button class="btn" type="submit">Send me the list</button></form>'
                f'<p class="small">One email a week. Unsubscribe any time. See the <a href="{root}privacy/">privacy notice</a>.</p>')
    else:
        form = '<p class="small">Sign-up opens soon.</p>'
    return ('<section class="email"><h2>Free: the 10 AI tools I actually pay for</h2>'
            '<p>Plus one short email a week with the tool I tested, what it cost in pounds, and whether it was worth it.</p>'
            f'{form}</section>')


def render_body(body, root):
    body = body.replace("{{root}}", root).replace("{{checked}}", CFG["last_checked"])
    body = body.replace("{{email}}", email_box(root))
    body = re.sub(r"\{\{go:([a-z0-9-]+)\}\}",
                  lambda m: f'<a class="btn" href="{go_url(root, m.group(1))}" rel="sponsored nofollow">Try {CFG["links"][m.group(1)]["name"]}</a>',
                  body)
    body = re.sub(r"\{\{golink:([a-z0-9-]+)\|([^}]+)\}\}",
                  lambda m: f'<a href="{go_url(root, m.group(1))}" rel="sponsored nofollow">{m.group(2)}</a>', body)
    return body


def page(meta, body, out_path):
    root = rel_root(out_path)
    url = f"{BASE}/{out_path.replace('index.html', '')}"
    title = meta["title"]
    desc = meta["description"]
    schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/"}] if out_path == "index.html" else []
    if meta.get("type") == "article":
        schema.append({"@context": "https://schema.org", "@type": "Article", "headline": meta["h1"],
                       "description": desc, "dateModified": meta.get("modified", "2026-12-19"),
                       "author": {"@type": "Person", "name": "Anish", "url": BASE + "/about/"},
                       "publisher": {"@type": "Organization", "name": NAME}, "mainEntityOfPage": url})
    if meta.get("items"):
        schema.append({"@context": "https://schema.org", "@type": "ItemList",
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n}
                                           for i, n in enumerate(meta["items"])]})
    if meta.get("faq"):
        schema.append({"@context": "https://schema.org", "@type": "FAQPage",
                       "mainEntity": [{"@type": "Question", "name": q,
                                       "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in meta["faq"]]})
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}]
    if out_path != "index.html":
        crumbs.append({"@type": "ListItem", "position": 2, "name": meta["h1"], "item": url})
        schema.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs})
    ld = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schema)
    nav = "".join(f'<a href="{root}{p}">{t}</a>' for p, t in NAV)
    faq_html = ""
    if meta.get("faq"):
        faq_html = "<h2>Questions people ask</h2>" + "".join(
            f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in meta["faq"])
    disclosure = "" if meta.get("no_disclosure") else (
        '<p class="disclosure"><strong>Affiliate disclosure:</strong> some links on this page are affiliate links. '
        'If you sign up through them I may earn a commission, at no extra cost to you. It never changes a verdict. '
        f'<a href="{root}disclosure/">How this site makes money</a></p>')
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if meta.get('type') == 'article' else 'website'}"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{NAME}">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{root}style.css">{ld}{CFG.get('analytics_snippet', '')}
</head><body><header><a class="logo" href="{root}">{NAME}</a><nav>{nav}</nav></header>
<main><h1>{meta['h1']}</h1>{('<p class="meta">Updated ' + CFG['last_checked'] + ' · by <a href="' + root + 'about/">Anish</a></p>') if meta.get('type') == 'article' else ''}
{disclosure}{render_body(body, root)}{faq_html}</main>
<footer><p>&copy; 2026 {NAME}. Independent reviews of AI tools for UK small businesses and creators.</p>
<p><a href="{root}about/">About</a> · <a href="{root}disclosure/">Affiliate disclosure</a> · <a href="{root}privacy/">Privacy</a></p></footer>
</body></html>
"""


def go_page(slug, info):
    target = html.escape(info["url"])
    return f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}">
<title>Going to {html.escape(info['name'])}…</title></head><body>
<p>Taking you to {html.escape(info['name'])}… <a href="{target}" rel="sponsored nofollow">Continue</a> if nothing happens.</p>
<script>location.replace({json.dumps(info['url'])});</script></body></html>
"""


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    urls = []
    for fn in sorted(os.listdir(SRC)):
        if not fn.endswith(".html"):
            continue
        raw = open(os.path.join(SRC, fn), encoding="utf-8").read()
        m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)", raw, re.S)
        if not m:
            sys.exit(f"{fn}: missing meta block")
        meta, body = json.loads(m.group(1)), m.group(2)
        out = meta["path"]
        write(out, page(meta, body, out))
        if not meta.get("noindex"):
            urls.append((f"{BASE}/{out.replace('index.html', '')}", meta.get("modified", "2026-12-19")))
    for slug, info in CFG["links"].items():
        write(f"go/{slug}/index.html", go_page(slug, info))
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nDisallow: /ai-tools-uk-reviews/go/\nSitemap: {BASE}/sitemap.xml\n")
    print(f"built {len(urls)} indexed pages, {len(CFG['links'])} go links")


if __name__ == "__main__":
    main()
