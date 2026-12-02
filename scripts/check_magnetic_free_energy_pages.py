"""Verify the built or served magnetic free energy lesson against its release sources."""

import argparse
from functools import cache
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from math import isclose
from pathlib import Path
import re
import subprocess
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile

from check_drude_pages import fetch


ROOT = Path(__file__).resolve().parents[1]
COURSE = "https://ph7klw76.github.io/SIF3008/"
LESSON = "docs/magnetism/magnetic-free-energy-interactive/"
BROWSER_LAB = LESSON + "python/"
WATCH = LESSON + "watch/"
MEDIA = LESSON + "media/magnetic-free-energy-and-landau-lifshitz.mp4"
NOTEBOOK = "magnetic-free-energy-lab.ipynb"
KERNEL = "@jupyterlite/pyodide-kernel-extension"
TRACK = "files/magnetic-free-energy-captions.vtt"
VIDEO_PACKAGE = "magnetic-free-energy-video.h5p"
PRACTICE_PACKAGE = "magnetic-free-energy-practice.h5p"
WATCH_ASSETS = (
    "player.html", "practice.html", "player-bridge.js", "player-runtime.js", "player-runtime.css",
    "timeline-derived.json", "provenance.json", "content.json", "practice-content.json",
    "captions.srt", "captions.vtt", "source/timeline.json", "source/lesson.json",
    "H5P-CORE-LICENSE.txt", VIDEO_PACKAGE, PRACTICE_PACKAGE,
)
RELEASE_ASSETS = (
    "index.html",
    LESSON + "index.html",
    LESSON + "physics-notes.html",
    LESSON + "assets/lesson.css",
    LESSON + "assets/watch.js",
    LESSON + "assets/model.js",
    LESSON + "assets/explorer.js",
    LESSON + "assets/video-verification.json",
    LESSON + f"lab/{NOTEBOOK}",
    LESSON + "lab/macrospin_model.py",
    *(WATCH + path for path in WATCH_ASSETS),
)


class Page(HTMLParser):
    def __init__(self, body):
        super().__init__()
        self.links = []
        self.frames = []
        self.scripts = []
        self.feed(body.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and attributes.get("href"):
            self.links.append(attributes["href"])
        if tag == "iframe":
            self.frames.append(attributes)
        if tag == "script" and attributes.get("src"):
            self.scripts.append(attributes["src"])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def comparable_url(url):
    parts = urlsplit(url)
    path = parts.path.removesuffix("index.html") if parts.path.endswith("/index.html") else parts.path
    return parts.scheme, parts.netloc, path, parts.query


def link(page, document, target):
    available = {comparable_url(urljoin(COURSE + page, href)) for href in document.links}
    require(comparable_url(COURSE + target) in available, f"{page} does not link to {target}.")


def check_navigation(read):
    for page in ("index.html", "docs/index.html", "free_energy_masgnetism.html"):
        link(page, Page(read(page)), LESSON)

    page = LESSON + "index.html"
    lesson = Page(read(page))
    require(len(lesson.frames) == 1 and lesson.frames[0].get("id") == "watch-player",
            "The lesson must embed one Watch & Question player.")
    require(any(urljoin(COURSE + page, source) == COURSE + LESSON + "assets/watch.js"
                for source in lesson.scripts), "The course page does not load the Watch & Question player bridge.")
    watch_script = read(LESSON + "assets/watch.js").decode("utf-8")
    require(bool(re.search(r"\.src\s*=\s*['\"]watch/player\.html(?:\?[^'\"]*)?['\"]", watch_script)),
            "The Watch & Question bridge does not load the same-site HTML player.")
    for target in (LESSON + "physics-notes.html", LESSON + f"lab/{NOTEBOOK}",
                   BROWSER_LAB + f"lab/index.html?path={NOTEBOOK}",
                   WATCH + "captions.vtt", WATCH + VIDEO_PACKAGE, WATCH + PRACTICE_PACKAGE, WATCH + "practice.html"):
        link(page, lesson, target)


def check_lab(read, expected):
    launch = read(BROWSER_LAB + f"lab/index.html?path={NOTEBOOK}")
    require(b"jupyter" in launch.lower(), "The browser lab launch page is missing.")
    contents = json.loads(read(BROWSER_LAB + "api/contents/all.json"))["content"]
    require(any(item["path"] == NOTEBOOK for item in contents), "The browser notebook is absent from the contents index.")
    require(read(BROWSER_LAB + f"files/{NOTEBOOK}") == expected(LESSON + f"lab/{NOTEBOOK}"),
            "The deployed browser notebook differs from the checked-in notebook.")
    config = json.loads(read(BROWSER_LAB + "jupyter-lite.json"))["jupyter-config-data"]
    kernel = next((entry for entry in config["federated_extensions"] if entry["name"] == KERNEL), None)
    require(kernel and len(read(BROWSER_LAB + f"extensions/{KERNEL}/{kernel['load']}")) > 100,
            "The compiled Pyodide kernel extension is missing.")


def checked_package(read, package_name, main_library, parameters_name, captions=None):
    with ZipFile(BytesIO(read(WATCH + package_name))) as package:
        require(package.testzip() is None, f"The native {package_name} package failed its CRC check.")
        manifest = json.loads(package.read("h5p.json"))
        require(manifest["mainLibrary"] == main_library, f"Unexpected main library in {package_name}.")
        libraries = {entry["machineName"] for entry in manifest["preloadedDependencies"]}
        require(main_library in libraries, f"{package_name} lacks its main-library dependency.")
        for dependency in manifest["preloadedDependencies"]:
            machine = dependency["machineName"]
            version = f"{dependency['majorVersion']}.{dependency['minorVersion']}"
            library = json.loads(package.read(f"{machine}-{version}/library.json"))
            require(library["machineName"] == machine, f"Invalid bundled library {machine} in {package_name}.")
        if captions is not None:
            require(package.read("content/" + TRACK) == captions, "Native H5P uses an outdated English track.")
        parameters = json.loads(package.read("content/content.json"))
    require(parameters == json.loads(read(WATCH + parameters_name)),
            f"Native {package_name} and its static-export parameters differ.")
    return parameters


def timestamp(value):
    hour, minute, second = value.replace(",", ".").split(":")
    return 3600 * int(hour) + 60 * int(minute) + float(second)


def check_captions(track, measured, label):
    blocks = "\n".join(track.decode("utf-8").splitlines()).split("\n\n")
    cues = []
    for block in blocks:
        lines = block.splitlines()
        for index, row in enumerate(lines):
            if " --> " in row:
                start, end = row.split(" --> ")
                cues.append((timestamp(start), timestamp(end), "\n".join(lines[index + 1:])))
                break
    require(len(cues) == len(measured), f"The {label} does not contain all measured caption cues.")
    for number, ((start, end, text), source) in enumerate(zip(cues, measured, strict=True), start=1):
        require(text == source["text"] and isclose(start, source["startSeconds"], abs_tol=0.00051) and
                isclose(end, source["endSeconds"], abs_tol=0.00051),
                f"Caption cue {number} in {label} differs from the measured caption text or timing.")


def check_provenance(read, derived):
    provenance = json.loads(read(WATCH + "provenance.json"))
    require(provenance["mode"] == "release" and provenance["video"] == derived["video"],
            "The H5P provenance does not describe the release player.")
    hashes = {
        VIDEO_PACKAGE: provenance["activitySHA256"],
        PRACTICE_PACKAGE: provenance["practice"]["activitySHA256"],
        "source/timeline.json": provenance["timelineSHA256"],
        "source/lesson.json": provenance["lessonSHA256"],
        "captions.vtt": provenance["captionSHA256"],
        **provenance["browserExport"]["sha256"],
    }
    for path, digest in hashes.items():
        require(sha256(read(WATCH + path)).hexdigest() == digest, f"The H5P release digest differs for {path}.")


def check_watch(read, expected):
    original_timeline = json.loads(read(WATCH + "source/timeline.json"))
    derived = json.loads(read(WATCH + "timeline-derived.json"))
    check_provenance(read, derived)
    for player in ("player-runtime.js", "practice.html"):
        _, assignment, payload = read(WATCH + player).decode("utf-8").partition("window.H5PIntegration = ")
        require(assignment, f"H5P Integration options are missing from {player}.")
        options, _ = json.JSONDecoder().raw_decode(payload)
        require(options.get("postUserStatistics") is False,
                f"The static export {player} attempts to send scores to a server.")
    fps = original_timeline["fps"]
    require(derived["totalFrames"] == original_timeline["totalFrames"] and derived["fps"] == fps,
            "The exported timeline changes the measured lecture clock.")
    chap = derived["chapters"]
    require([(row["id"], row["startFrame"]) for row in chap] ==
            [(row["id"], row["startFrame"]) for row in original_timeline["chapters"]],
            "The exported chapter targets differ from the measured timeline.")
    video = derived["video"]
    require(video["path"] == COURSE + MEDIA and video["mime"] == "video/mp4",
            "The timeline points to the wrong hosted lecture media.")
    require(urljoin(COURSE + WATCH, video["browserPath"]) == video["path"],
            "The embedded player and native package point to different media.")
    source_media = expected(MEDIA)
    digest = sha256(source_media).hexdigest()
    require(digest == video["sha256"], "The MP4 in the checkout differs from the configured media digest.")
    require(sha256(read(MEDIA)).hexdigest() == digest, "The built or served MP4 differs from the configured media digest.")
    render = json.loads(read(LESSON + "assets/video-verification.json"))
    require(render["fullDecode"] == "passed" and render["frames"] == derived["totalFrames"] and
            render["files"][Path(MEDIA).name]["sha256"] == digest,
            "The hosted media differs from the fully decoded and verified lecture export.")

    captions = read(WATCH + "captions.vtt")
    require(captions.startswith(b"WEBVTT"), "The caption track does not have a WebVTT header.")
    check_captions(captions, original_timeline["captions"], "VTT")
    check_captions(read(WATCH + "captions.srt"), original_timeline["captions"], "SRT")

    params = checked_package(read, VIDEO_PACKAGE, "H5P.InteractiveVideo", "content.json", captions)["interactiveVideo"]
    require(params["video"]["files"][0]["path"] == video["path"], "The native H5P targets different lecture media.")
    tracks = params["video"]["textTracks"]["videoTrack"]
    require(any(track["kind"] == "captions" and track["track"]["path"] == TRACK for track in tracks),
            "The packaged captions are not configured in the native player.")
    interactions = params["assets"]["interactions"]
    derivation = derived["questions"]
    measured = original_timeline["questions"]
    require(len(interactions) == len(derivation) == len(measured) > 0, "The timed H5P interaction count differs.")
    for item, exported, source in zip(interactions, derivation, measured, strict=True):
        require(exported["id"] == source["id"] and exported["holdStartFrame"] == source["holdStartFrame"] and
                exported["holdEndFrame"] == source["holdEndFrame"] and exported["reviewFrame"] == source["reviewFrame"],
                f"Question {source['id']} timings differ from the measured lesson.")
        start = source["holdStartFrame"] / fps
        end = source["holdEndFrame"] / fps
        require(item["pause"] and isclose(item["duration"]["from"], start, abs_tol=1e-5) and
                isclose(item["duration"]["to"], end, abs_tol=1e-5),
                f"Native interaction {source['id']} is outside its measured reasoning hold.")
    checked_package(read, PRACTICE_PACKAGE, "H5P.MultiChoice", "practice-content.json")
    return source_media, digest


def check(read, expected):
    read, expected = cache(read), cache(expected)
    for path in RELEASE_ASSETS:
        require(read(path) == expected(path), f"Built or served content differs from source: {path}.")
    check_navigation(read)
    check_lab(read, expected)
    return check_watch(read, expected)


def committed(path):
    # Git's blob is what the release runner checks out, including on Windows with autocrlf enabled.
    return subprocess.check_output(["git", "cat-file", "blob", f"HEAD:{path}"], cwd=ROOT)


def check_range(base, media):
    size = min(4096, len(media))
    request = Request(urljoin(base, MEDIA), headers={
        "Range": f"bytes=0-{size - 1}",
        "User-Agent": "SIF3008-Pages-verification",
    })
    with urlopen(request, timeout=20) as response:
        require(response.status == 206, "The media host did not honor a byte-range request.")
        require(response.headers.get_content_type() == "video/mp4", "The media host serves the wrong MIME type.")
        require(response.headers.get("Content-Range") == f"bytes 0-{size - 1}/{len(media)}",
                "The media host reported the wrong byte-range extent.")
        require(response.read() == media[:size], "The partial response does not match the checked MP4.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--build", type=Path)
    target.add_argument("--site-url")
    args = parser.parse_args()
    if args.build:
        def read(path):
            return (args.build / urlsplit(path).path).read_bytes()

        _, digest = check(read, lambda path: (ROOT / path).read_bytes())
        print(f"Verified the Jekyll and JupyterLite build at {args.build}. MP4 SHA-256 {digest}")
        return

    site_url = args.site_url.rstrip("/") + "/"
    media, digest = check(lambda path: fetch(site_url, path), committed)
    require(fetch(site_url, "") == committed("index.html"), "The course root serves a stale homepage.")
    check_range(site_url, media)
    print(f"Verified the deployed lesson at {site_url + LESSON}. MP4 SHA-256 {digest}. Byte-range response passed.")


if __name__ == "__main__":
    main()
