Personal site, built by GitHub Pages (Jekyll).

## Structure

- `_layouts/default.html` — page shell: metadata, header, footer
- `_includes/seo.html` — canonical, social metadata and structured data
- `_includes/nav.html` — the navigation markup
- `_data/nav.yml` — the single source of truth for navigation entries
- `_data/social.yml` — social image copy, logo and theme colours for each page
- `styles.css` — shared styles, one `.theme-*` block per accent colour
- `<slug>/index.html` — one directory per page, served as `/<slug>/`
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
docker run --rm -v "$PWD:/srv/jekyll" -w /srv/jekyll jekyll/jekyll:latest jekyll build
python3 tests/verify_site.py
node --test tests/hero_motion.test.cjs
```
