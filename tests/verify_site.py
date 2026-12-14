#!/usr/bin/env python3
"""Validate built HTML metadata and social assets in a Jekyll _site directory."""

from __future__ import annotations

from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import sys
from urllib.parse import urlparse

import yaml


ROOT = Path(__file__).resolve().parents[1]
SITE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "_site"
BASE_URL = "https://www.elbe-co.de"
PAGES = {
    "index": ("index.html", "/"),
    "requirements": ("requirements-engineering/index.html", "/requirements-engineering/"),
    "library": ("library-development/index.html", "/library-development/"),
    "opensource": ("open-source/index.html", "/open-source/"),
    "homelab": ("homelab/index.html", "/homelab/"),
}


class MetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.links: list[dict[str, str]] = []
        self.elements: list[dict[str, str]] = []
        self.nav_links: list[dict[str, str]] = []
        self.json_ld: list[str] = []
        self._in_json_ld = False
        self._in_nav = False
        self._script_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        self.elements.append({"tag": tag, **values})
        if tag == "nav":
            self._in_nav = True
        elif tag == "a" and self._in_nav:
            self.nav_links.append(values)
        if tag == "meta":
            key = values.get("property") or values.get("name")
            if key:
                self.meta[key] = values.get("content", "")
        elif tag == "link":
            self.links.append(values)
        elif tag == "script" and values.get("type") == "application/ld+json":
            self._in_json_ld = True
            self._script_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_json_ld:
            self._script_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "nav":
            self._in_nav = False
        if tag == "script" and self._in_json_ld:
            self.json_ld.append("".join(self._script_parts))
            self._in_json_ld = False


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    with (ROOT / "_data" / "social.yml").open(encoding="utf-8") as source:
        social = yaml.safe_load(source)
    with (ROOT / "_data" / "nav.yml").open(encoding="utf-8") as source:
        navigation = yaml.safe_load(source)
    expected_nav = [item["url"] for item in navigation]
    redirects = {
        "requirements-engineering.html": "/requirements-engineering/",
        "library-development.html": "/library-development/",
        "open-source.html": "/open-source/",
        "homelab.html": "/homelab/",
    }

    for key, (relative_path, expected_path) in PAGES.items():
        html_path = SITE / relative_path
        check(html_path.is_file(), f"Missing built page: {html_path}")
        html = html_path.read_text(encoding="utf-8")
        check("{{" not in html and "{%" not in html, f"Unrendered Liquid syntax in {relative_path}")
        parser = MetadataParser()
        parser.feed(html)

        nav_urls = [link.get("href", "") for link in parser.nav_links]
        check(nav_urls == expected_nav, f"Incorrect or missing rendered navigation for {key}")
        current_links = [link for link in parser.nav_links if link.get("aria-current") == "page"]
        expected_current = [item["url"] for item in navigation if item["key"] == key]
        check([link.get("href", "") for link in current_links] == expected_current,
              f"Incorrect active navigation item for {key}")

        canonical = f"{BASE_URL}{expected_path}"
        art_elements = [element for element in parser.elements if "hero-art" in element.get("class", "").split()]
        motion_scripts = [element for element in parser.elements if element.get("src") == "/assets/hero-motion.js"]
        if key in ("index", "homelab"):
            check(len(art_elements) == 1, f"Expected one hero illustration on {key}")
            check(art_elements[0].get("tag") == "svg", f"Expected inline SVG on {key}")
            check(art_elements[0].get("aria-hidden") == "true", "Hero illustration should be hidden from assistive technology")
            check(art_elements[0].get("focusable") == "false", "Hero illustration should not receive focus")
            check(len(motion_scripts) == 1 and "defer" in motion_scripts[0], f"Expected deferred motion script on {key}")
            check(("hero-art--harbor" in art_elements[0].get("class", "").split()) == (key == "index"),
                  f"Incorrect hero illustration for {key}")
            check((SITE / "assets/hero-motion.js").is_file(), "Missing built motion script")
        else:
            check(not art_elements, f"Unexpected hero illustration on {key}")
            check(not motion_scripts, f"Unexpected hero motion script on {key}")

        check(any(link.get("rel") == "canonical" and link.get("href") == canonical for link in parser.links),
              f"Incorrect or missing canonical URL for {key}")
        for name in ("description", "author", "og:title", "og:description", "og:url", "og:image", "og:image:alt",
                     "og:image:width", "og:image:height", "twitter:card", "twitter:image", "twitter:image:alt"):
            check(parser.meta.get(name), f"Missing {name} metadata for {key}")
        check(parser.meta["og:url"] == canonical, f"Incorrect og:url for {key}")
        check(parser.meta["twitter:card"] == "summary_large_image", f"Incorrect Twitter card for {key}")
        check(parser.meta["og:image"] == parser.meta["twitter:image"], f"Social image mismatch for {key}")
        check(parser.meta["og:image:width"] == str(social["image_width"]), f"Incorrect image width metadata for {key}")
        check(parser.meta["og:image:height"] == str(social["image_height"]), f"Incorrect image height metadata for {key}")

        image_path = SITE / urlparse(parser.meta["og:image"]).path.lstrip("/")
        check(image_path.is_file(), f"Missing social image: {image_path}")
        image_data = image_path.read_bytes()
        check(image_data[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {image_path}")
        width, height = struct.unpack(">II", image_data[16:24])
        check((width, height) == (1200, 630), f"Incorrect PNG dimensions for {key}: {width}x{height}")

        check(len(parser.json_ld) == 1, f"Expected one JSON-LD block for {key}")
        graph = json.loads(parser.json_ld[0])["@graph"]
        person = next((item for item in graph if item.get("@type") == "Person"), None)
        webpage = next((item for item in graph if item.get("@type") == "WebPage"), None)
        check(person is not None and person["name"] == "Elbe Code", f"Person data missing for {key}")
        check(person["jobTitle"] == "Staff Engineer", f"Person role missing for {key}")
        check(len(person["sameAs"]) == 3, f"Expected three public profile links for {key}")
        check(webpage is not None and webpage["url"] == canonical, f"WebPage data missing or incorrect for {key}")
        check(webpage["author"]["@id"] == person["@id"], f"Person reference mismatch for {key}")

    for filename, destination in redirects.items():
        redirect_path = SITE / filename
        check(redirect_path.is_file(), f"Missing legacy URL redirect: {redirect_path}")
        html = redirect_path.read_text(encoding="utf-8")
        parser = MetadataParser()
        parser.feed(html)
        check(parser.meta.get("robots") == "noindex", f"Legacy redirect should be noindex: {filename}")
        check(any(link.get("rel") == "canonical" and link.get("href") == f"{BASE_URL}{destination}"
                  for link in parser.links), f"Incorrect canonical URL in {filename}")
        check(any(element.get("http-equiv", "").lower() == "refresh"
                  and element.get("content") == f"0; url={destination}" for element in parser.elements),
              f"Missing meta refresh in {filename}")
        check(any(element.get("tag") == "a" and element.get("href") == destination
                  for element in parser.elements), f"Missing fallback link in {filename}")

    llms = (SITE / "llms.txt").read_text(encoding="utf-8")
    check("# Elbe Code" in llms, "llms.txt is missing its title")
    for _, expected_path in PAGES.values():
        check(f"{BASE_URL}{expected_path}" in llms, f"llms.txt is missing {expected_path}")
    for profile in ("dwarfex", "somecoding", "elbecode"):
        check(f"https://github.com/{profile}" in llms, f"llms.txt is missing GitHub profile {profile}")

    print(f"Validated {len(PAGES)} built pages, JSON-LD graphs, five PNG images and llms.txt in {SITE}")


if __name__ == "__main__":
    main()