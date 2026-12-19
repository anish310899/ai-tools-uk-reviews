# AI Tools UK

Free static review site for the affiliate plan. Plain HTML, no build step, hosted on GitHub Pages.

- `index.html` home page, `reviews/` reviews, `disclosure.html` affiliate disclosure.
- `go/<tool>/` short links. Paste your affiliate URL into each one (two places in the file); every button updates.
- `.github/workflows/link-check.yml` checks all links every Monday and fails if one breaks.

To go live: Settings > Pages > Deploy from branch `main`, folder `/`. Free Pages hosting needs a public repo.
