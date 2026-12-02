"""Verify the built or published band-folding lesson at the SIF3008 prefix."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from time import sleep
from urllib.error import URLError
from zipfile import ZipFile

from check_drude_pages import fetch


ROOT = Path(__file__).resolve().parents[1]
LESSON = "docs/electronic-structure/band-folding-interactive/"
VIDEO_ID = "LQZxZXpzkoc"
NOTEBOOK = "band-folding-lab.ipynb"
ARCHIVE = "h5p/band-folding-interactive-video.h5p"
EXACT = (
    "index.html",
    *(LESSON + path for path in (
        "index.html", "verification.json", "assets/cover.webp", "assets/lecture.css", "assets/lecture.js",
        "assets/lecture.json", "assets/band-folding-captions.vtt",
        "h5p/player.html", "h5p/player-bridge.js", "h5p/player-runtime.js", "h5p/player-runtime.css", "h5p/content.json", ARCHIVE,
        "lab/band-folding-explorer.js", "lab/band-folding-explorer.css", f"lab/{NOTEBOOK}",
    )),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_activity(read, config):
    package = read(LESSON + ARCHIVE)
    static = json.loads(read(LESSON + "h5p/content.json"))
    with ZipFile(BytesIO(package)) as archive:
        require(archive.testzip() is None, "A native H5P ZIP entry failed its CRC check.")
        metadata = json.loads(archive.read("h5p.json"))
        native = json.loads(archive.read("content/content.json"))
        require(metadata["mainLibrary"] == "H5P.InteractiveVideo", "Expected native H5P Interactive Video.")
        require(native == static, "The browser and H5P bundle use different activity parameters.")
    video = native["interactiveVideo"]
    require(video["video"]["files"] == [
        {"path": f"https://www.youtube.com/watch?v={VIDEO_ID}", "mime": "video/YouTube"}
    ], "The H5P player points to the wrong video.")
    prediction_interactions = [entry for entry in video["assets"]["interactions"]
                               if entry["action"]["library"].startswith("H5P.MultiChoice ")]
    questions = config["questions"]
    require(len(questions) == len(prediction_interactions) == 2, "Expected two timed prediction questions.")
    fps = config["video"]["fps"]
    for question, interaction in zip(questions, prediction_interactions, strict=True):
        start, stop = question["holdStartFrame"], question["revealFrame"]
        bounds = interaction["duration"]
        require(question["holdEndFrame"] == stop and stop - start == 8 * fps and
                abs(bounds["from"] - start / fps) < 1e-6 and abs(bounds["to"] - stop / fps) < 1e-6 and
                interaction["pause"], f"The native hold for {question['id']} differs from the lecture.")


def check(read):
    for path in EXACT:
        if sha256(read(path)).digest() != sha256((ROOT / path).read_bytes()).digest():
            raise ValueError(f"Content differs from source: {path}")

    home = read("index.html").decode()
    require(LESSON in home and "drude-interactive/" in home, "The homepage has lost a lesson route.")
    for path in ("band-folding.html", "K-space.html"):
        require("band-folding-interactive/" in read(path).decode(), f"Legacy note does not link to the lesson: {path}")

    config = json.loads(read(LESSON + "assets/lecture.json"))
    video = config["video"]
    require(video["id"] == VIDEO_ID and video["fps"] == 30 and video["renderedFrames"] == 9267 and
            abs(video["uploadedSeconds"] - video["renderedFrames"] / video["fps"]) < .05,
            "The configured upload and lecture timeline differ.")
    require(len(config["chapters"]) == 11 and config["chapters"][0]["startFrame"] == 0,
            "The lesson has lost its chapter navigation.")
    require(read(LESSON + "assets/band-folding-captions.vtt").startswith(b"WEBVTT"),
            "The caption download is not WebVTT.")
    check_activity(read, config)

    lab = LESSON + "python/"
    require(b"jupyter" in read(lab + "lab/index.html").lower(), "The browser lab entry page is missing.")
    listing = json.loads(read(lab + "api/contents/all.json"))
    require(any(item["path"] == NOTEBOOK for item in listing["content"]), "The browser notebook is not indexed.")
    require(read(lab + "files/" + NOTEBOOK) == (ROOT / LESSON / "lab" / NOTEBOOK).read_bytes(),
            "The browser notebook differs from its checked-in source.")
    settings = json.loads(read(lab + "jupyter-lite.json"))["jupyter-config-data"]
    kernel_name = "@jupyterlite/pyodide-kernel-extension"
    kernel = next((item for item in settings["federated_extensions"] if item["name"] == kernel_name), None)
    require(kernel and len(read(lab + "extensions/" + kernel_name + "/" + kernel["load"])) > 100,
            "The compiled Pyodide kernel extension is unavailable.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--build", type=Path)
    target.add_argument("--site-url")
    args = parser.parse_args()
    if args.build:
        check(lambda path: (args.build / path).read_bytes())
        print(f"Verified the band-folding build at {args.build}")
        return

    site_url = args.site_url.rstrip("/") + "/"
    for attempt in range(5):
        try:
            check(lambda path: fetch(site_url, path))
            require(fetch(site_url, "") == (ROOT / "index.html").read_bytes(), "The course root serves a stale homepage.")
            print(f"Verified the deployed band-folding lesson at {site_url}")
            return
        except (URLError, ValueError) as error:
            if attempt == 4:
                raise
            print(f"Waiting for published band-folding files: {error}", flush=True)
            sleep(10)


if __name__ == "__main__":
    main()
