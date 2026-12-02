"""Stage the final MP4, captions, thumbnail, and measured learner timeline."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "docs/electronic-structure/kronig-penney-interactive"
VIDEO_FILE = "media/kronig-penney.mp4"
PUBLIC_MODULE = "https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build(timeline_path, delivery):
    timeline = read_json(timeline_path)
    verified = read_json(delivery / "media-checks.json")
    video = delivery / "kronig-penney.mp4"
    digest = sha256(video.read_bytes()).hexdigest()
    if timeline["status"] != "measured" or verified["fullDecode"] != "passed":
        raise ValueError("Publishing requires measured timing and a decoded final MP4.")
    if digest != verified["hashesSHA256"][video.name] or timeline["totalFrames"] != verified["frames"]:
        raise ValueError("The verified MP4 and measured timeline differ.")

    chapters = []
    for index, chapter in enumerate(timeline["chapters"]):
        start = chapter["frame"]
        stop = timeline["chapters"][index + 1]["frame"] if index + 1 < len(timeline["chapters"]) else timeline["totalFrames"]
        scene = next(scene for scene in timeline["scenes"] if scene["startFrame"] == start)
        chapters.append({"id": scene["id"], "title": chapter["title"], "startFrame": start, "endFrame": stop})

    config = {
        "schemaVersion": 1,
        "video": {
            "kind": "mp4", "url": PUBLIC_MODULE + VIDEO_FILE, "path": VIDEO_FILE,
            "fps": timeline["fps"], "renderedFrames": timeline["totalFrames"],
            "renderedSeconds": verified["durationSeconds"], "renderedSha256": digest,
        },
        "h5p": {"player": "h5p/player.html", "download": "h5p/kronig-penney-interactive-video.h5p"},
        "chapters": chapters,
        "questions": timeline["questions"],
    }
    assets = {
        video.name: VIDEO_FILE,
        "kronig-penney.en.vtt": "assets/kronig-penney-captions.vtt",
        "kronig-penney.en.srt": "assets/kronig-penney-captions.srt",
        "thumbnail.png": "assets/thumbnail.png",
    }
    for source, target in assets.items():
        source_path = delivery / source
        if sha256(source_path.read_bytes()).hexdigest() != verified["hashesSHA256"][source]:
            raise ValueError(f"The delivery checksum does not match {source}.")
        target_path = LESSON / target
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path, target_path)
    stored_timeline = LESSON / "assets/timeline.json"
    if timeline_path.resolve() != stored_timeline.resolve():
        shutil.copyfile(timeline_path, stored_timeline)
    (LESSON / "assets/lecture.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline", required=True, type=Path)
    parser.add_argument("--delivery", required=True, type=Path)
    args = parser.parse_args()
    build(args.timeline, args.delivery)
