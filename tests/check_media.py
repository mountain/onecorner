"""Check published media after running zola build (Python 3.11+)."""

import sys
import tomllib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class MediaLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "img" and "src" in attrs:
            self.urls.append(attrs["src"])
        if tag in {"img", "source"} and "srcset" in attrs:
            self.urls.extend(
                candidate.split()[0]
                for candidate in attrs["srcset"].split(",") if candidate.strip()
            )
        if tag == "a" and urlsplit(attrs.get("href", "")).path.lower().endswith(".pdf"):
            self.urls.append(attrs["href"])


def main():
    root = Path(__file__).resolve().parents[1]
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "public"
    if not (output / "index.html").is_file():
        sys.exit(f"Build the site first. Missing {output / 'index.html'}")

    base = tomllib.loads((root / "config.toml").read_text())["base_url"].rstrip("/") + "/"
    site = urlsplit(base)
    media = {}
    for page in output.rglob("*.html"):
        page_url = urljoin(base, page.relative_to(output).as_posix())
        parser = MediaLinks()
        parser.feed(page.read_text(encoding="utf-8"))
        for url in parser.urls:
            target = urlsplit(urljoin(page_url, url))
            if target.netloc == site.netloc:
                path = unquote(target.path.removeprefix(site.path)).lstrip("/")
                media.setdefault(path, page.relative_to(output))

    missing = []
    for path, page in sorted(media.items()):
        asset = output / path
        if not asset.is_file() or asset.stat().st_size == 0:
            missing.append(f"{path} (linked from {page})")
    if missing:
        sys.exit("Missing or empty media files:\n" + "\n".join(missing))
    print(f"Verified {len(media)} published media files.")


if __name__ == "__main__":
    main()
