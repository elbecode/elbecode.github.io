Personal site, built by GitHub Pages (Jekyll).

## Structure

- `_layouts/default.html` — page shell: head, header, footer
- `_includes/nav.html` — the navigation markup
- `_data/nav.yml` — the single source of truth for navigation entries
- `styles.css` — shared styles, one `.theme-*` block per accent colour
- `<slug>/index.html` — one directory per page, served as `/<slug>/`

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
