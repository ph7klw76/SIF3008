"""Build the native SIF3008 activity and stage its matching Lumi export."""

from argparse import ArgumentParser
from hashlib import sha256
from html import escape
from json import dumps, loads
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlparse
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


TITLE = "Magnetic free energy and Landau–Lifshitz dynamics"
LESSON = "https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/"
MEDIA_FILE = "magnetic-free-energy-and-landau-lifshitz.mp4"
PUBLIC_MEDIA = LESSON + "media/" + MEDIA_FILE
PREVIEW_VIDEO = "https://local-preview.invalid/" + MEDIA_FILE
HUB_URL = "https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo"
HUB_SHA256 = "998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723"
ROOTS = ("H5P.InteractiveVideo-1.28", "H5P.MultiChoice-1.16", "H5P.Summary-1.10")
PACKAGE = "magnetic-free-energy-video.h5p"
PRACTICE_PACKAGE = "magnetic-free-energy-practice.h5p"
CAPTIONS = "files/magnetic-free-energy-captions.vtt"

REVIEW = {
    "fixed-angle": ("Review the effective field", "Relate the direction of the torque to the field.",
                    "See the precession cone", "Compare your prediction with the undamped trajectory."),
    "metastability": ("Review the energy trace", "Decide which changes of direction reduce energy.",
                      "See both energy landscapes", "Compare the curvature near the reverse direction."),
}
QUESTION_TITLES = {"fixed-angle": "Predict the tilt", "metastability": "Test stability"}
SUMMARY_TIPS = (
    "A variation of a vector with fixed magnitude is tangent to the unit sphere.",
    "Take the dot product of the precession velocity with the fixed field.",
    "Imagine a small tilt away from a stationary direction and compare the two energies.",
)


def read_json(path):
    return loads(path.read_text(encoding="utf-8-sig"))


def json_bytes(value):
    return (dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def dependency(name):
    machine, version = name.rsplit("-", 1)
    major, minor = map(int, version.split("."))
    return {"machineName": machine, "majorVersion": major, "minorVersion": minor}


def dependency_order(archive, roots=ROOTS):
    ordered, active = [], set()

    def visit(name):
        if name in ordered:
            return
        if name in active:
            raise ValueError(f"Circular H5P dependency: {name}")
        active.add(name)
        library = loads(archive.read(f"{name}/library.json"))
        for item in library.get("preloadedDependencies", []):
            visit(f"{item['machineName']}-{item['majorVersion']}.{item['minorVersion']}")
        active.remove(name)
        ordered.append(name)

    for name in roots:
        visit(name)
    return ordered


def paragraph(text):
    return f"<p>{escape(text)}</p>"


def action(library, identifier, title, params):
    return {
        "library": library.replace("-", " ", 1),
        "params": params,
        "subContentId": str(uuid5(NAMESPACE_URL, f"{LESSON}#{identifier}")),
        "metadata": {"title": title, "license": "U"},
    }


def multiple_choice(question):
    answers = [
        {"text": paragraph(option), "correct": index == question["answerIndex"],
         "tipsAndFeedback": {"chosenFeedback": paragraph(feedback)}}
        for index, (option, feedback) in enumerate(zip(question["options"], question["feedback"], strict=True))
    ]
    return action(ROOTS[1], question["id"], question["title"], {
        "question": paragraph(question["prompt"]),
        "answers": answers,
        "overallFeedback": [],
        "behaviour": {
            "type": "single", "randomAnswers": False, "enableCheckButton": True,
            "enableRetry": True, "enableSolutionsButton": False, "singlePoint": True,
            "passPercentage": 100, "showScorePoints": True,
        },
        "UI": {
            "checkAnswerButton": "Check", "submitAnswerButton": "Submit", "showSolutionButton": "Show solution",
            "tryAgainButton": "Retry", "tipsLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
            "tipAvailable": "Tip available", "feedbackAvailable": "Feedback available", "readFeedback": "Read feedback",
            "wrongAnswer": "Wrong answer", "correctAnswer": "Correct answer", "shouldCheck": "Select this answer",
            "shouldNotCheck": "Do not select this answer", "noInput": "Select an answer first.",
            "a11yCheck": "Check your selection and read the feedback.",
            "a11yShowSolution": "Reveal the correct answer.", "a11yRetry": "Clear your selection and try again.",
        },
    })


def summary(groups):
    if len(groups) != len(SUMMARY_TIPS) or any(len(choices) < 2 for choices in groups):
        raise ValueError("Expected three concept statements with at least one distractor each.")
    return action(ROOTS[2], "summary", "Magnetic free energy summary", {
        "intro": paragraph("Select the correct statement in each group. Then continue to the Python lab invitation."),
        "summaries": [{"summary": [paragraph(statement) for statement in choices], "tip": tip}
                      for choices, tip in zip(groups, SUMMARY_TIPS, strict=True)],
        "overallFeedback": [],
        "solvedLabel": "Progress:", "scoreLabel": "Wrong answers:", "resultLabel": "Your result",
        "labelCorrect": "Correct.", "labelIncorrect": "Try another statement.",
        "alternativeIncorrectLabel": "Incorrect", "labelCorrectAnswers": "Correct answers.",
        "tipButtonLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
        "progressText": "Progress :num of :total",
    })


def video_source(args):
    if args.preview:
        if args.output.resolve() == Path(__file__).resolve().parents[1]:
            raise ValueError("Use a separate private directory for the local preview.")
        return {"path": PREVIEW_VIDEO, "mime": "video/mp4"}
    if args.youtube_id:
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", args.youtube_id):
            raise ValueError("Expected an 11-character YouTube video ID.")
        return {"path": f"https://www.youtube.com/watch?v={args.youtube_id}", "mime": "video/YouTube"}
    url = urlparse(args.public_mp4)
    if url.scheme != "https" or not url.hostname or not url.path.endswith(".mp4") or url.username or url.password:
        raise ValueError("Use the final public HTTPS MP4 URL.")
    return {"path": args.public_mp4, "mime": "video/mp4"}


def build_content(timeline, lesson, video, include_track):
    fps, last_frame = timeline["fps"], timeline["totalFrames"]
    questions, chapters = timeline["questions"], timeline["chapters"]
    copy_by_id = {item["id"]: item for item in lesson["questions"]}
    if [item["id"] for item in questions] != list(REVIEW) or set(copy_by_id) != set(REVIEW):
        raise ValueError("The lesson and timeline must contain the fixed-angle and metastability predictions.")
    if type(fps) is not int or fps < 1 or type(last_frame) is not int or last_frame < fps:
        raise ValueError("Expected a whole-number frame rate and duration.")
    chapter_starts = [chapter["startFrame"] for chapter in chapters]
    if (not chapter_starts or chapter_starts[0] != 0 or chapter_starts != sorted(set(chapter_starts))
            or chapter_starts[-1] >= last_frame or any(type(frame) is not int for frame in chapter_starts)):
        raise ValueError("Expected increasing, unique chapter starts within the video.")

    def seconds(frame):
        return round(frame / fps, 6)

    interactions, derived = [], []
    previous_end = -1
    for timing in questions:
        identifier = timing["id"]
        authored = copy_by_id[identifier]
        copy = {"id": identifier, "title": QUESTION_TITLES[identifier], "prompt": authored["prompt"],
                "options": authored["choices"], "answerIndex": authored["correct"], "feedback": authored["feedback"]}
        expected = {"prompt": copy["prompt"], "options": copy["options"], "answerIndex": copy["answerIndex"],
                    "choices": copy["options"], "correct": copy["answerIndex"]}
        if any(key in timing and timing[key] != value for key, value in expected.items()):
            raise ValueError(f"The timeline and lesson disagree about the question {identifier}.")
        if len(copy["options"]) != len(copy["feedback"]) or not 0 <= copy["answerIndex"] < len(copy["options"]):
            raise ValueError(f"Expected one feedback entry per option and a valid answer for {identifier}.")
        start, end = timing["holdStartFrame"], timing["holdEndFrame"]
        review, reveal = timing["reviewFrame"], timing["revealFrame"]
        prompt = timing["questionStartFrame"]
        if (any(type(frame) is not int for frame in (start, end, review, reveal, prompt))
                or not (0 <= review < prompt <= start < end <= reveal < last_frame
                        and previous_end < start and end - start == authored["holdSeconds"] * fps)):
            raise ValueError(f"Unexpected review, hold, or reveal frames for {identifier}.")
        previous_end = end
        review_label, review_message, continue_label, continue_message = REVIEW[identifier]
        interactions.append({
            "duration": {"from": seconds(start), "to": seconds(end)},
            "pause": True, "displayType": "poster", "buttonOnMobile": True,
            "label": paragraph(copy["title"]),
            "x": 14, "y": 5, "width": 72, "height": 68, "libraryTitle": "Multiple Choice",
            "action": multiple_choice(copy),
            "visuals": {"backgroundColor": "rgb(255, 255, 255)", "boxShadow": True},
            "adaptivity": {
                "correct": {"seekTo": seconds(reveal), "allowOptOut": True,
                            "message": continue_message, "seekLabel": continue_label},
                "wrong": {"seekTo": seconds(review), "allowOptOut": True,
                          "message": review_message, "seekLabel": review_label},
                "requireCompletion": False,
            },
        })
        derived.append({**timing, **copy, "seconds": seconds(start), "holdEndSeconds": seconds(end),
                        "reviewSeconds": seconds(review), "revealSeconds": seconds(reveal)})

    summary_frame = next(scene["startFrame"] for scene in timeline["scenes"] if scene["id"] == "closing")
    if type(summary_frame) is not int or not questions[-1]["revealFrame"] < summary_frame < last_frame:
        raise ValueError("Place the Summary after the last worked answer and before the end.")
    track = [{"label": "English", "kind": "captions", "srcLang": "en",
              "track": {"path": CAPTIONS, "mime": "text/vtt"}}] if include_track else []
    chapter_cues = [{**chapter, "seconds": seconds(chapter["startFrame"])} for chapter in chapters]
    content = {
        "interactiveVideo": {
            "video": {
                "files": [video],
                "startScreenOptions": {"title": TITLE, "hideStartTitle": False,
                                       "shortStartDescription": "Compare precession and damping, then test two predictions."},
                "textTracks": {"defaultTrackLabel": "English" if track else "Off", "videoTrack": track},
            },
            "assets": {"interactions": interactions,
                       "bookmarks": [{"time": ch["seconds"], "label": ch["title"]} for ch in chapter_cues],
                       "endscreens": []},
            "summary": {"task": summary(lesson["summary"]), "displayAt": seconds(last_frame - summary_frame)},
        },
        "override": {"autoplay": False, "loop": False, "hasNoAutoPause": False, "showSolutionButton": "off",
                     "retryButton": "on", "showRewind10": True, "showBookmarksmenuOnLoad": False,
                     "preventSkippingMode": "none", "deactivateSound": False},
    }
    return content, {"title": TITLE, "video": dict(video), "fps": fps, "totalFrames": last_frame,
                     "chapters": chapter_cues, "questions": derived, "summarySeconds": seconds(summary_frame)}


def archive_path(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Unexpected archive path: {name}")
    return path


def verify_captions(captions, timeline):
    def clock(seconds):
        hours, remainder = divmod(round(seconds * 1000), 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        seconds, milliseconds = divmod(remainder, 1000)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"

    actual = captions.decode("utf-8-sig")
    if not actual.startswith("WEBVTT"):
        raise ValueError("Expected a WebVTT caption file.")
    if "captions" in timeline:
        cues = [
            f'{clock(cue["startSeconds"])} --> {clock(cue["endSeconds"])}\n{cue["text"]}'
            for cue in timeline["captions"]
        ]
        if actual.strip() != "\n\n".join(["WEBVTT", *cues]):
            raise ValueError("Caption text or timing differs from the authoritative timeline.")


def write_entry(target, name, data):
    record = ZipInfo(name)
    record.compress_type = ZIP_DEFLATED
    record.external_attr = 0o644 << 16
    target.writestr(record, data, compresslevel=9)


def stage(archive, staging, content_id):
    with ZipFile(archive) as source:
        for entry in source.infolist():
            if entry.is_dir():
                continue
            path = archive_path(entry.filename)
            if path.parts[0] == "content":
                target = staging / "content-storage" / content_id / Path(*path.parts[1:])
            elif path.name == "h5p.json" and len(path.parts) == 1:
                target = staging / "content-storage" / content_id / path.name
            else:
                target = staging / "libraries" / Path(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read(entry))


def write_package(output, upstream, title, roots, content, files=()):
    order = dependency_order(upstream, roots)
    main = dependency(roots[0])["machineName"]
    metadata = {"title": title, "language": "en", "mainLibrary": main,
                "embedTypes": ["iframe"], "license": "U", "preloadedDependencies": list(map(dependency, order))}
    serialized = json_bytes(content)
    with ZipFile(output.with_suffix(".pending"), "w") as target:
        write_entry(target, "h5p.json", json_bytes(metadata))
        write_entry(target, "content/content.json", serialized)
        for name, data in files:
            write_entry(target, "content/" + name, data)
        for name in sorted(upstream.namelist()):
            if archive_path(name).parts[0] in order and not name.endswith("/"):
                write_entry(target, name, upstream.read(name))
    with ZipFile(output.with_suffix(".pending")) as target:
        if target.testzip() is not None or dependency_order(target, roots) != order:
            raise ValueError(f"{main} failed its CRC or dependency check.")
        if target.read("content/content.json") != serialized or any(
            target.read("content/" + name) != data for name, data in files
        ):
            raise ValueError(f"{main} differs from the authored parameters or resources.")
    output.with_suffix(".pending").replace(output)
    return {name: loads(upstream.read(f"{name}/library.json"))["patchVersion"] for name in order}


def build(args):
    hub_digest = sha256(args.hub.read_bytes()).hexdigest()
    if hub_digest != HUB_SHA256:
        raise ValueError("The H5P Hub archive does not match the tested SHA-256.")
    video = video_source(args)
    captions = args.captions.read_bytes().replace(b"\r\n", b"\n")
    include_track = video["mime"] == "video/mp4"
    lesson, timeline = read_json(args.lesson), read_json(args.timeline)
    verify_captions(captions, timeline)
    timeline_bytes = args.timeline.read_bytes().replace(b"\r\n", b"\n")
    lesson_bytes = args.lesson.read_bytes()
    content, derived = build_content(timeline, lesson, video, include_track)
    if args.preview or args.public_mp4 == PUBLIC_MEDIA:
        derived["video"]["browserPath"] = "../media/" + MEDIA_FILE
    if args.video_sha256:
        if not re.fullmatch(r"[0-9a-f]{64}", args.video_sha256):
            raise ValueError("Expected a lowercase SHA-256 digest of the final lecture file.")
        derived["video"]["sha256"] = args.video_sha256
    args.output.mkdir(parents=True, exist_ok=True)
    package = args.output / PACKAGE
    practice_package = args.output / PRACTICE_PACKAGE
    practice = lesson["practice"]
    practice_data = multiple_choice(practice)["params"]
    if sum(answer["correct"] for answer in practice_data["answers"]) != 1:
        raise ValueError("Expected exactly one correct answer in the practice activity.")
    with ZipFile(args.hub) as upstream:
        versions = write_package(package, upstream, TITLE, ROOTS, content,
                                 ((CAPTIONS, captions),) if include_track else ())
        if versions["H5P.Video-1.6"] != 81 or versions["H5P.InteractiveVideo-1.28"] != 38:
            raise ValueError("The package does not contain the tested video adapter and Interactive Video versions.")
        practice_versions = write_package(practice_package, upstream, practice["title"], (ROOTS[1],), practice_data)
    (args.output / "content.json").write_bytes(json_bytes(content))
    (args.output / "practice-content.json").write_bytes(json_bytes(practice_data))
    (args.output / "timeline-derived.json").write_bytes(json_bytes(derived))
    (args.output / "captions.vtt").write_bytes(captions)
    if not args.preview:
        source = args.output / "source"
        source.mkdir(exist_ok=True)
        (source / "lesson.json").write_bytes(lesson_bytes)
        (source / "timeline.json").write_bytes(timeline_bytes)
    (args.output / "provenance.json").write_bytes(json_bytes({
        "mode": "local-preview" if args.preview else "release",
        "source": HUB_URL, "sourceSHA256": hub_digest, "libraries": versions,
        "activitySHA256": sha256(package.read_bytes()).hexdigest(), "video": derived["video"],
        "practice": {"activitySHA256": sha256(practice_package.read_bytes()).hexdigest(), "libraries": practice_versions},
        "timelineSHA256": sha256(timeline_bytes).hexdigest(),
        "lessonSHA256": sha256(lesson_bytes).hexdigest(),
        "captionSHA256": sha256(captions).hexdigest(),
        "fps": derived["fps"], "totalFrames": derived["totalFrames"], "summarySeconds": derived["summarySeconds"],
    }))
    stage(package, args.staging, "1")
    stage(practice_package, args.staging, "2")
    print(f"Verified {package} with {len(versions)} runtime libraries and {package.stat().st_size:,} bytes.")
    print(f"Verified {practice_package} with {len(practice_versions)} runtime libraries and {practice_package.stat().st_size:,} bytes.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path, required=True)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--lesson", type=Path, required=True)
    parser.add_argument("--captions", type=Path, required=True)
    parser.add_argument("--staging", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--video-sha256")
    edition = parser.add_mutually_exclusive_group(required=True)
    edition.add_argument("--youtube-id")
    edition.add_argument("--public-mp4")
    edition.add_argument("--preview", action="store_true")
    build(parser.parse_args())
