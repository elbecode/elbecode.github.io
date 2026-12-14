Personal site, built by GitHub Pages (Jekyll).

## Structure

- `_layouts/default.html` — page shell: metadata, header, footer
- `_includes/seo.html` — canonical, social metadata and structured data
- `_includes/nav.html` — the navigation markup
- `_data/nav.yml` — the single source of truth for navigation entries
- `_data/social.yml` — social image copy, logo and theme colours for each page
- `styles.css` — shared styles, one `.theme-*` block per accent colour
- `<slug>/index.html` — one directory per page, served as `/<slug>/`
- `<slug>.html` — compatibility redirects for the former page URLs; keep these
  while old links may still be in use
- `assets/social/` — generated 1200×630 PNG previews used by Open Graph
- `_includes/hero-art.html` — decorative harbor and Homelab rack illustrations; their optional
  scroll effect is isolated in `assets/hero-motion.js`

## Adding a page

1. Create `<slug>/index.html` with front matter:

   ```yaml
   ---
   layout: default
   title: "Page Title | Elbe Code"
   description: "One sentence for search results."
   page_key: <slug>
   theme: theme-magenta
   logo: /elbe-code-logo-magenta.svg
   ---
   ```

2. Add the page to `_data/nav.yml` (`key` must match `page_key`) and to `sitemap.xml`.
3. Pick a free accent colour. Taken: blue (home), purple, green, orange, red.
   Prepared and unused: magenta, mint, yellow, indigo — each with a matching
   `elbe-code-logo-<colour>.svg`.
4. Add the page's social image details under `pages` in `_data/social.yml` and run
   `python3 scripts/generate_social_images.py` to create its PNG. The generator needs
   Pillow, PyYAML and `rsvg-convert`; generated PNGs are committed so the Pages build
   does not need those tools.

## Decorative hero artwork

The home page uses `hero_art: harbor` and the `hero--harbor` modifier for an original
inline SVG of container cranes, a ship and water. Homelab uses `hero_art: true` for
the rack prototype. Both include `hero-art.html` inside a `hero hero--art` section.
No reference photograph is shipped or embedded. Colours inherit the page theme.

The artwork remains visible without JavaScript and is hidden from screen readers.
It is absolutely positioned, adds no height to the hero and uses only 4–6% opacity.
Status lights pulse slowly; optional scroll movement is capped at 32 pixels and
disabled at widths up to 800px. `prefers-reduced-motion` disables both effects.
Other pages remain unchanged until their own motifs have been designed.

## Search and sharing metadata

`_includes/seo.html` renders canonical URLs, Open Graph and Twitter preview tags, and
JSON-LD for the site, page and public `Elbe Code` profile. `llms.txt` is a concise
machine-readable overview of the public pages and GitHub profiles; it is descriptive,
not an access-control or content-use policy.

After changing page copy or social image settings, regenerate the assets and validate
the Jekyll output with:

```sh
python3 scripts/generate_social_images.py
make check
```

Docker, GNU Make, Python 3 with PyYAML and Node.js are needed for `make check`.
The Makefile uses `jekyll/jekyll:latest` by default; override it with
`JEKYLL_IMAGE=...` when needed. Use `make build` for only the site build or
`make serve` to preview it at <http://localhost:4000>.
With Chrome or Chromium installed, run `python3 tests/verify_hero_layout.py` after
building to check the background artwork's opacity and layout on wide and compact screens.

GitHub Pages is configured to build the `main` branch from the repository root.
Its built-in Jekyll pipeline builds and publishes each push automatically; this
repository does not need a separate Actions workflow. `_site/` is generated output
and is ignored locally, not committed.
