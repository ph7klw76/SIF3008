"""Check the Kronig–Penney lesson, course-hosted media, H5P and lab at the Pages prefix."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from zipfile import ZipFile

from check_drude_pages import fetch


ROOT = Path(__file__).resolve().parents[1]
LESSON = "docs/electronic-structure/kronig-penney-interactive/"
PAGES_URL = "https://ph7klw76.github.io/SIF3008/"
MEDIA = "media/kronig-penney.mp4"
NOTEBOOK = "kronig-penney-interactive.ipynb"
ARCHIVE = "h5p/kronig-penney-interactive-video.h5p"
VIDEO_SHA256 = "bc4a5a4e7c47a08ca396a046d87d14cb4afd748d09826891c3fff57a30b64f5f"
SOURCE_FILES = (
    "index.html", "assets/lecture.json", "assets/timeline.json", "assets/lesson.css", "assets/lesson.js",
    "assets/kronig-penney-captions.vtt", "assets/kronig-penney-captions.srt", "assets/thumbnail.png",
    "h5p/player.html", "h5p/player-runtime.js", "h5p/player-runtime.css", "h5p/player-bridge.js", "h5p/content.json",
    ARCHIVE, "lab/explorer.mjs", "lab/model.mjs", "lab/model.py", f"lab/{NOTEBOOK}", MEDIA,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_activity(archive_bytes, browser, config, captions):
    with ZipFile(BytesIO(archive_bytes)) as archive:
        require(archive.testzip() is None, "A native H5P ZIP entry failed its CRC check.")
        metadata = json.loads(archive.read("h5p.json"))
        native = json.loads(archive.read("content/content.json"))
        require(metadata["mainLibrary"] == "H5P.InteractiveVideo", "Expected native H5P Interactive Video.")
        libraries = {path.split("/")[0].split("-")[0] for path in archive.namelist() if path.endswith("/library.json")}
        require({"H5P.InteractiveVideo", "H5P.MultiChoice", "H5P.Summary", "H5P.Video"} <= libraries,
                "The H5P archive is missing an activity library.")
        require(archive.read("content/files/kronig-penney-captions.vtt") == captions,
                "The native H5P captions differ from the English caption download.")

    video = native["interactiveVideo"]
    browser_video = browser["interactiveVideo"]
    require(video["video"]["files"] == [{"path": urljoin(PAGES_URL, LESSON + MEDIA), "mime": "video/mp4"}],
            "The native H5P package does not point to the SIF3008 MP4.")
    require(video["assets"] == browser_video["assets"], "The native and browser activities have different assessment parameters.")
    interactions = [entry for entry in video["assets"]["interactions"]
                    if entry["action"]["library"].startswith("H5P.MultiChoice ")]
    questions = config["questions"]
    require(len(questions) == len(interactions) == 2, "Expected two timed prediction questions.")
    fps = config["video"]["fps"]
    for question, interaction in zip(questions, interactions, strict=True):
        start, stop = question["questionFrame"], question["revealFrame"]
        bounds = interaction["duration"]
        require(stop - start == 8 * fps and abs(bounds["from"] - start / fps) < 1e-6 and
                abs(bounds["to"] - stop / fps) < 1e-6 and interaction["pause"],
                f"The H5P hold for {question['id']} differs from the lecture timeline.")


def verify_lab(read):
    path = LESSON + "python/"
    require(b"jupyter" in read(path + "lab/index.html").lower(), "The browser lab entry page is missing.")
    listing = json.loads(read(path + "api/contents/all.json"))
    require(any(item["path"] == NOTEBOOK for item in listing["content"]), "The notebook is missing from the browser lab index.")
    require(read(path + "files/" + NOTEBOOK) == (ROOT / LESSON / "lab" / NOTEBOOK).read_bytes(),
            "The browser lab notebook differs from its checked-in source.")
    extensions = json.loads(read(path + "jupyter-lite.json"))["jupyter-config-data"]["federated_extensions"]
    kernel = next((item for item in extensions if item["name"] == "@jupyterlite/pyodide-kernel-extension"), None)
    require(kernel and len(read(path + "extensions/" + kernel["name"] + "/" + kernel["load"])) > 100,
            "The compiled Pyodide kernel extension is unavailable.")


def verify(read):
    assets = {}
    for relative in SOURCE_FILES:
        path = LESSON + relative
        served = read(path)
        require(sha256(served).digest() == sha256((ROOT / path).read_bytes()).digest(), f"Resource differs from source: {path}")
        assets[relative] = served
    require(sha256(assets[MEDIA]).hexdigest() == VIDEO_SHA256, "The course is serving a different MP4 edition.")
    require(assets["assets/kronig-penney-captions.vtt"].startswith(b"WEBVTT"), "The English caption download is not WebVTT.")

    config = json.loads(assets["assets/lecture.json"])
    timeline = json.loads(assets["assets/timeline.json"])
    video = config["video"]
    require(video["fps"] == 30 and video["renderedFrames"] == 8001 and len(config["chapters"]) == 7 and
            video["url"] == urljoin(PAGES_URL, LESSON + MEDIA) and video["renderedSha256"] == VIDEO_SHA256,
            "The lecture configuration does not match the final timeline.")
    require(timeline["status"] == "measured" and timeline["fps"] == video["fps"] and
            timeline["totalFrames"] == video["renderedFrames"] and timeline["questions"] == config["questions"] and
            [(chapter["frame"], chapter["title"]) for chapter in timeline["chapters"]] ==
            [(chapter["startFrame"], chapter["title"]) for chapter in config["chapters"]],
            "Course navigation and H5P cues differ from the measured media schedule.")
    verify_activity(assets[ARCHIVE], json.loads(assets["h5p/content.json"]), config, assets["assets/kronig-penney-captions.vtt"])
    verify_lab(read)

    for path in ("index.html", "docs/index.html", "Kronig-Penney_Model.html", "CP_derivation.html"):
        require("kronig-penney-interactive/" in read(path).decode(), f"The new lecture link is missing from {path}.")


def verify_range(site):
    request = Request(urljoin(site, LESSON + MEDIA), headers={"Range": "bytes=0-1023", "User-Agent": "SIF3008-Pages-verification"})
    with urlopen(request, timeout=20) as response:
        expected = (ROOT / LESSON / MEDIA).read_bytes()
        require(response.status == 206 and response.headers.get_content_type() == "video/mp4" and
                response.headers.get("Content-Range") == f"bytes 0-1023/{len(expected)}" and response.read() == expected[:1024],
                "The public course video did not serve the requested seekable MP4 byte range.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--build", type=Path)
    destination.add_argument("--site-url")
    args = parser.parse_args()
    if args.build:
        verify(lambda path: (args.build / path).read_bytes())
        print(f"Verified the built Kronig–Penney lesson at {args.build}")
        return
    site = args.site_url.rstrip("/") + "/"
    for attempt in range(5):
        try:
            verify(lambda path: fetch(site, path))
            verify_range(site)
            print(f"Verified the deployed Kronig–Penney lesson and MP4 byte ranges at {site}")
            return
        except (URLError, ValueError) as error:
            if attempt == 4:
                raise
            print(f"Waiting for published Kronig–Penney resources: {error}", flush=True)
            sleep(10)


if __name__ == "__main__":
    main()
