"""Check the built or served SIF3008 exchange-interaction lesson and browser lab."""

import argparse
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile

from build_exchange_interaction_lab import KERNEL, NOTEBOOK
from check_drude_pages import fetch


ROOT = Path(__file__).resolve().parents[1]
LESSON = "docs/magnetism/exchange-interaction-interactive/"
PAGES_PREFIX = "/SIF3008/"
PUBLIC_COURSE = "https://ph7klw76.github.io" + PAGES_PREFIX
BROWSER_LAB = LESSON + "python/"
WATCH = LESSON + "watch/"
MEDIA = LESSON + "media/exchange-interaction.mp4"
EXACT_ASSETS = (
    "index.html",
    LESSON + "index.html",
    LESSON + "notes.html",
    LESSON + "assets/lesson.css",
    LESSON + "assets/lesson.js",
    LESSON + "assets/exchange-model.js",
    LESSON + "assets/watch.js",
    LESSON + f"lab/{NOTEBOOK}",
    LESSON + "lab/exchange_model.py",
)
WATCH_ASSETS = (
    "player.html", "player-bridge.js", "player-runtime.js", "player-runtime.css",
    "timeline-derived.json", "captions.vtt", "content.json", "exchange-interaction-video.h5p",
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.hrefs.append(href)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_link(read, page, target):
    links = Links()
    links.feed(read(page).decode("utf-8"))
    resolved = {urljoin(PUBLIC_COURSE + page, href) for href in links.hrefs}
    require(PUBLIC_COURSE + target in resolved, f"{page} does not link to {target}.")


def check(read):
    for path in EXACT_ASSETS:
        require(read(path) == (ROOT / path).read_bytes(), f"Built content differs from source: {path}.")

    check_link(read, "index.html", LESSON)
    check_link(read, "docs/index.html", LESSON)
    check_link(read, "exchange_interaction.html", LESSON)
    check_link(read, LESSON + "index.html", BROWSER_LAB + f"lab/index.html?path={NOTEBOOK}")
    check_link(read, LESSON + "index.html", LESSON + f"lab/{NOTEBOOK}")
    check_link(read, LESSON + "index.html", WATCH + "captions.vtt")

    launch = read(BROWSER_LAB + "lab/index.html")
    require(b"jupyter" in launch.lower(), "The browser lab launch page is missing.")
    contents = json.loads(read(BROWSER_LAB + "api/contents/all.json"))["content"]
    require(any(item["path"] == NOTEBOOK for item in contents), "The browser notebook is missing from the contents index.")
    require(read(BROWSER_LAB + f"files/{NOTEBOOK}") == (ROOT / LESSON / "lab" / NOTEBOOK).read_bytes(),
            "The browser notebook differs from its source.")
    config = json.loads(read(BROWSER_LAB + "jupyter-lite.json"))["jupyter-config-data"]
    kernel = next((extension for extension in config["federated_extensions"] if extension["name"] == KERNEL), None)
    require(kernel and len(read(BROWSER_LAB + f"extensions/{KERNEL}/{kernel['load']}")) > 100,
            "The compiled Pyodide kernel extension is missing.")

    for path in WATCH_ASSETS:
        require(read(WATCH + path) == (ROOT / WATCH / path).read_bytes(), f"Player asset differs from source: {path}.")
    watch = json.loads(read(WATCH + "timeline-derived.json"))
    require(len(watch["chapters"]) == 7 and len(watch["questions"]) == 3, "Missing video chapters or questions.")
    hosted_here = watch["video"]["path"].endswith(PAGES_PREFIX + MEDIA)
    with ZipFile(BytesIO(read(WATCH + "exchange-interaction-video.h5p"))) as package:
        require(package.testzip() is None, "The native H5P package failed its CRC check.")
        metadata = json.loads(package.read("h5p.json"))
        require(metadata["mainLibrary"] == "H5P.InteractiveVideo", "The H5P main library differs.")
        parameters = json.loads(package.read("content/content.json"))
        if hosted_here:
            require(package.read("content/files/exchange-interaction-captions.vtt") == read(WATCH + "captions.vtt"),
                    "The H5P caption track differs from the course download.")
    require(parameters == json.loads(read(WATCH + "content.json")), "The native package and browser activity differ.")
    require(parameters["interactiveVideo"]["video"]["files"][0]["path"] == watch["video"]["path"],
            "The configured video differs from the native H5P video.")
    if hosted_here:
        expected_hash = watch["video"]["sha256"]
        require(sha256((ROOT / MEDIA).read_bytes()).hexdigest() == expected_hash, "The configured MP4 hash differs from source.")
        require(sha256(read(MEDIA)).hexdigest() == expected_hash, "The hosted MP4 differs from source.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--build", type=Path)
    target.add_argument("--site-url")
    args = parser.parse_args()
    if args.build:
        check(lambda path: (args.build / path).read_bytes())
        print(f"Verified the exchange-interaction build at {args.build}")
        return

    site_url = args.site_url.rstrip("/") + "/"
    check(lambda path: fetch(site_url, path))
    require(fetch(site_url, "") == (ROOT / "index.html").read_bytes(), "The course root serves a stale homepage.")
    print(f"Verified the deployed exchange-interaction lesson at {site_url}")


if __name__ == "__main__":
    main()
