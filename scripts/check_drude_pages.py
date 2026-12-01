"""Check the built or served SIF3008 homepage, legacy notes and Drude lesson."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LESSON = "docs/electronic-structure/drude-interactive/"
VIDEO_ID = "tJbWcrcRUUA"
EXACT_ASSETS = (
    "index.html",
    LESSON + "index.html",
    LESSON + "assets/lecture.json",
    LESSON + "assets/drude-captions.vtt",
    LESSON + "h5p/player-runtime.js",
    LESSON + "h5p/drude-interactive-video.h5p",
    LESSON + "lab/drude-lab.ipynb",
)


def fetch(base_url, path):
    request = Request(
        urljoin(base_url, path), headers={"User-Agent": "SIF3008-Pages-verification"}
    )
    with urlopen(request, timeout=15) as response:
        return response.read()


def check(read):
    for path in EXACT_ASSETS:
        expected = sha256((ROOT / path).read_bytes()).digest()
        if sha256(read(path)).digest() != expected:
            raise ValueError(f"Content differs from source: {path}")

    legacy = read("DrudeElectronModel.html").decode()
    if "Historical Backdrop" not in legacy:
        raise ValueError("The legacy Drude notes are missing")

    config = json.loads(read(LESSON + "assets/lecture.json"))
    if config["video"]["id"] != VIDEO_ID or len(config["chapters"]) != 9:
        raise ValueError("The lesson does not use the verified video and chapter data")

    lab = LESSON + "python/"
    if b"jupyter" not in read(lab + "lab/index.html").lower():
        raise ValueError("The browser lab entry page is missing")
    contents = json.loads(read(lab + "api/contents/all.json"))
    if not any(item["path"] == "drude-lab.ipynb" for item in contents["content"]):
        raise ValueError("The notebook is missing from the browser lab list")
    if read(lab + "files/drude-lab.ipynb") != (ROOT / LESSON / "lab/drude-lab.ipynb").read_bytes():
        raise ValueError("The browser lab does not contain the current notebook")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--build", type=Path)
    target.add_argument("--site-url")
    args = parser.parse_args()
    if args.build:
        check(lambda path: (args.build / path).read_bytes())
        print(f"Verified the course build at {args.build}")
        return

    site_url = args.site_url.rstrip("/") + "/"
    for attempt in range(5):
        try:
            check(lambda path: fetch(site_url, path))
            if fetch(site_url, "") != (ROOT / "index.html").read_bytes():
                raise ValueError("The course URL does not open the new homepage")
            print(f"Verified the deployed course at {site_url}")
            return
        except (URLError, ValueError) as error:
            if attempt == 4:
                raise
            print(f"Waiting for published files: {error}", flush=True)
            sleep(10)


if __name__ == "__main__":
    main()
