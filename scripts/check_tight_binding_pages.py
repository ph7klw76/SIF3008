"""Check the built or public tight-binding lesson at the SIF3008 Pages prefix."""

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
LESSON = "docs/electronic-structure/tight-binding-interactive/"
NOTEBOOK = "tight-binding-lab.ipynb"
VIDEO = LESSON + "media/tight-binding-jett.mp4"
PUBLIC_URL = "https://ph7klw76.github.io/SIF3008/"
PLAYER = "h5p/tight-binding-interactive-video.h5p"
EXACT_ASSETS = (
    "index.html",
    *(LESSON + name for name in (
        "index.html", "assets/lesson.css", "assets/explorer.mjs", "assets/tight-binding.mjs",
        "assets/cover.webp", "assets/lecture.json", "assets/timeline.json",
        "assets/watch.js", "assets/watch.css", "assets/tight-binding-captions.vtt", "assets/video-verification.json",
        "h5p/player.html", "h5p/player-runtime.js", "h5p/player-runtime.css",
        "h5p/player-bridge.js", "h5p/content.json", "h5p/provenance.json", PLAYER, "lab/" + NOTEBOOK,
    )),
    VIDEO,
)


def check(read):
    verified_video = json.loads(read(LESSON + "assets/video-verification.json"))["web"]
    verified_video_hash = verified_video["sha256"]
    audio = verified_video["audio"]
    if audio["codec"] != "aac" or audio["voice"]["voiceId"] != "Jett_en-energetic_M_1":
        raise ValueError("The verified web encode is missing Jett narration")
    config = json.loads(read(LESSON + "assets/lecture.json"))
    video_config = config["video"]
    if video_config["sha256"] != verified_video_hash or video_config["publicUrl"] != PUBLIC_URL + VIDEO:
        raise ValueError("The player configuration does not identify the verified public MP4")
    if video_config["timingMode"] not in {"new-lecture-measured-takes", "renarration-recut", "renarration-preserve"}:
        raise ValueError("The player is missing the measured narration timeline")
    asset_hashes = {}
    for path in EXACT_ASSETS:
        source = (ROOT / path).read_bytes()
        served_hash = sha256(read(path)).hexdigest()
        if served_hash != sha256(source).hexdigest():
            raise ValueError(f"Content differs from source: {path}")
        asset_hashes[path] = served_hash

    provenance = json.loads(read(LESSON + "h5p/provenance.json"))
    for archive_path, field in (
        (VIDEO, "videoSHA256"),
        (LESSON + "assets/timeline.json", "timelineSHA256"),
        (LESSON + "assets/tight-binding-captions.vtt", "captionSHA256"),
        (LESSON + PLAYER, "activitySHA256"),
    ):
        if asset_hashes[archive_path] != provenance[field]:
            raise ValueError(f"The published asset differs from the H5P provenance: {archive_path}")
    if asset_hashes[VIDEO] != verified_video_hash:
        raise ValueError("The published MP4 does not match the verified web encode")
    if (
        verified_video["timelineSHA256"] != provenance["timelineSHA256"]
        or verified_video["video"]["frames"] != video_config["totalFrames"]
    ):
        raise ValueError("The live player timeline does not match the verified video frames")

    for path in ("docs/index.html", "Tight.html"):
        if (PUBLIC_URL + LESSON).encode() not in read(path):
            raise ValueError(f"The course index or notes lack a direct lesson link: {path}")

    with ZipFile(BytesIO(read(LESSON + PLAYER))) as activity:
        if activity.testzip() is not None:
            raise ValueError("A native H5P ZIP entry failed its CRC check")
        metadata = json.loads(activity.read("h5p.json"))
        content = json.loads(activity.read("content/content.json"))
        if metadata["mainLibrary"] != "H5P.InteractiveVideo":
            raise ValueError("The activity is missing its native Interactive Video library")
    if content != json.loads(read(LESSON + "h5p/content.json")):
        raise ValueError("The H5P download and browser activity use different parameters")
    interactive_video = content["interactiveVideo"]
    if interactive_video["video"]["files"] != [{"path": PUBLIC_URL + VIDEO, "mime": "video/mp4"}]:
        raise ValueError("The native activity does not use the public lesson video")
    interactions = [
        entry for entry in interactive_video["assets"]["interactions"]
        if entry["action"]["library"].startswith("H5P.MultiChoice ")
    ]
    fps = video_config["fps"]
    for item, question in zip(interactions, config["questions"], strict=True):
        start, stop = question["holdStartFrame"], question["revealFrame"]
        duration = item["duration"]
        adaptivity = item["adaptivity"]
        if (
            not item["pause"] or stop != question["holdEndFrame"]
            or stop - start != 8 * fps
            or abs(duration["from"] - start / fps) > 1e-6
            or abs(duration["to"] - stop / fps) > 1e-6
            or abs(adaptivity["wrong"]["seekTo"] - question["reviewFrame"] / fps) > 1e-6
            or abs(adaptivity["correct"]["seekTo"] - stop / fps) > 1e-6
        ):
            raise ValueError(f"The native question timing differs from the video for {question['id']}")

    lab = LESSON + "python/"
    if b"jupyter" not in read(lab + "lab/index.html").lower():
        raise ValueError("Missing JupyterLite launch page")
    contents = json.loads(read(lab + "api/contents/all.json"))
    if not any(item["path"] == NOTEBOOK for item in contents["content"]):
        raise ValueError("The browser lab does not index the tight-binding notebook")
    config = json.loads(read(lab + "jupyter-lite.json"))["jupyter-config-data"]
    kernel = next(
        (entry for entry in config["federated_extensions"] if entry["name"] == "@jupyterlite/pyodide-kernel-extension"),
        None,
    )
    if kernel is None or not read(f"{lab}extensions/{kernel['name']}/{kernel['load']}"):
        raise ValueError("The browser lab is missing its Pyodide extension")
    if read(lab + "files/" + NOTEBOOK) != (ROOT / LESSON / "lab" / NOTEBOOK).read_bytes():
        raise ValueError("The browser lab notebook differs from its source")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--build", type=Path)
    target.add_argument("--site-url")
    args = parser.parse_args()

    if args.build:
        check(lambda path: (args.build / path).read_bytes())
        print(f"Verified the tight-binding build at {args.build}")
        return

    site = args.site_url.rstrip("/") + "/"
    for attempt in range(5):
        try:
            check(lambda path: fetch(site, path))
            if fetch(site, "") != (ROOT / "index.html").read_bytes():
                raise ValueError("The root URL does not serve the current homepage")
            print(f"Verified tight binding and its public files at {site}{LESSON}")
            return
        except (URLError, ValueError) as error:
            if attempt == 4:
                raise
            print(f"Waiting for the current deployment: {error}", flush=True)
            sleep(10)


if __name__ == "__main__":
    main()
