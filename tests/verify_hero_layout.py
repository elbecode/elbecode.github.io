#!/usr/bin/env python3
"""Check decorative hero layout in headless Chrome without browser dependencies."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
from threading import Thread
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = """
<script>
window.addEventListener('load', () => {
  const checks = [];
  const check = (condition, message) => checks.push({ passed: condition, message });
  const art = document.querySelector('.hero-art');
  const hero = document.querySelector('.hero--art');
  const headline = document.querySelector('h1');
  const style = getComputedStyle(art);
  check(style.position === 'absolute', 'Artwork stays out of document flow');
  check(Math.abs(Number(style.opacity) - .15) < .001, 'Artwork opacity is fifteen percent');
  check(getComputedStyle(hero).minHeight === '0px', 'No artwork-specific minimum height');
  check(headline.getBoundingClientRect().top < 400, 'Headline appears without scrolling');
  check(document.documentElement.scrollWidth <= innerWidth, 'No horizontal overflow');
  const before = [hero.offsetHeight, headline.getBoundingClientRect().top];
  art.remove();
  const after = [hero.offsetHeight, headline.getBoundingClientRect().top];
  check(JSON.stringify(before) === JSON.stringify(after), 'Artwork adds no layout space');
  const result = document.createElement('pre');
  result.textContent = (checks.every(item => item.passed) ? 'LAYOUT PASS ' : 'LAYOUT FAIL ')
    + JSON.stringify(checks);
  document.body.replaceChildren(result);
});
</script>
"""


class LayoutHandler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/homelab/", "/requirements-engineering/", "/library-development/", "/open-source/"):
            source = ROOT / "_site" / path.lstrip("/") / "index.html"
            html = source.read_text(encoding="utf-8").replace("</body>", CHECK_SCRIPT + "</body>")
            data = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            super().do_GET()

    def log_message(self, format: str, *args: object) -> None:
        pass


def main() -> None:
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Chrome or Chromium is required for the layout check")
    handler = partial(LayoutHandler, directory=str(ROOT / "_site"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for width in (1440, 600):
                for path in ("/", "/requirements-engineering/", "/library-development/", "/open-source/", "/homelab/"):
                    with tempfile.TemporaryDirectory(prefix=".browser-check-", dir=ROOT) as profile:
                        result = subprocess.run(
                            [chrome, "--headless", "--no-sandbox", "--disable-gpu",
                             f"--user-data-dir={profile}", f"--window-size={width},900",
                             "--dump-dom", "--virtual-time-budget=3000",
                             f"http://127.0.0.1:{server.server_port}{path}"],
                            capture_output=True, text=True, timeout=30, check=True,
                        )
                        if "<pre>LAYOUT PASS " not in result.stdout:
                            raise AssertionError(f"Layout check failed for {path} at {width}px:\n{result.stdout}")
                        print(f"Validated hero layout: {path} at {width}px")
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()