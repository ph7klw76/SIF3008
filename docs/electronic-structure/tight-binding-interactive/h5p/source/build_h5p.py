"""Build the native tight-binding activity from the final lecture timeline."""

from argparse import ArgumentParser
from hashlib import sha256
from html import escape
from json import dumps, loads
from pathlib import Path, PurePosixPath
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


TITLE = "The tight-binding model"
ROOTS = ("H5P.InteractiveVideo-1.28", "H5P.MultiChoice-1.16", "H5P.Summary-1.10")
HUB_URL = "https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo"
HUB_SHA256 = "998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723"
LESSON_URL = "https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/"
VIDEO_PATH = "media/tight-binding-jett.mp4"
CAPTIONS_PATH = "assets/tight-binding-captions.vtt"
NATIVE_CAPTIONS_PATH = "files/tight-binding-captions.vtt"
PACKAGE = "tight-binding-interactive-video.h5p"

QUESTIONS = {
    "flat-band": {
        "title": "Set hopping to zero",
        "prompt": "What happens when the hopping t drops to zero?",
        "options": ["The band is flat at ε₀.", "Its width stays the same.", "It splits into two bands."],
        "answerIndex": 0,
        "feedback": [
            "Correct. All sites have energy ε₀ and the hopping term vanishes. Every wavevector has the same energy.",
            "The bandwidth is 4t for this model. Taking t to zero reduces that width to zero.",
            "The model has one orbital per primitive cell, so there is one band. Setting t to zero makes its energies degenerate.",
        ],
        "reviewLabel": "Review the isolated-site limit",
        "reviewMessage": "Revisit what happens when the orbitals are decoupled.",
        "continueLabel": "See the flat-band result",
        "continueMessage": "Continue to compare the energies across the zone.",
    },
    "double-hopping": {
        "title": "Double the hopping amplitude",
        "prompt": "If t doubles while ε₀ stays fixed, what happens to the bandwidth?",
        "options": ["It stays the same.", "It doubles.", "It quadruples."],
        "answerIndex": 1,
        "feedback": [
            "The fixed on-site energy holds the centre of the band steady. Each edge is 2t from that centre, so the width changes.",
            "Correct. The edges are ε₀ − 2t and ε₀ + 2t. Their separation is 4t and doubles with t.",
            "Each edge moves linearly with t. The bandwidth follows that same linear dependence.",
        ],
        "reviewLabel": "Review the two band edges",
        "reviewMessage": "Check how ε₀ and t enter the edge energies.",
        "continueLabel": "See the new bandwidth",
        "continueMessage": "Continue to compare the two dispersions.",
    },
    "edge-velocity": {
        "title": "Predict the zone-edge velocity",
        "prompt": "What is the group velocity at q = π?",
        "options": ["It is positive.", "It is negative.", "It is zero."],
        "answerIndex": 2,
        "feedback": [
            "The energy rises as q approaches π from below, but the derivative at π itself vanishes. Group velocity is proportional to that local derivative.",
            "The sign comes from the local slope, which is proportional to sin(q). At q = π that slope vanishes.",
            "Correct. Group velocity is proportional to dE/dk. The dispersion has a horizontal tangent at q = π.",
        ],
        "reviewLabel": "Review group velocity and slope",
        "reviewMessage": "Compare the local slope at the edge with the slope inside the zone.",
        "continueLabel": "See the stationary band edge",
        "continueMessage": "Continue to the group velocity at the zone edge.",
    },
}


def json_bytes(value, *, pretty=True):
    return (dumps(value, ensure_ascii=False, indent=2 if pretty else None) + "\n").encode("utf-8")


def dependency(name):
    machine, version = name.rsplit("-", 1)
    major, minor = map(int, version.split("."))
    return {"machineName": machine, "majorVersion": major, "minorVersion": minor}


def dependency_order(source):
    ordered = []
    active = set()

    def visit(name):
        if name in ordered:
            return
        if name in active:
            raise ValueError(f"Circular H5P dependency: {name}")
        active.add(name)
        library = loads(source.read(f"{name}/library.json"))
        for item in library.get("preloadedDependencies", []):
            visit(f"{item['machineName']}-{item['majorVersion']}.{item['minorVersion']}")
        active.remove(name)
        ordered.append(name)

    for name in ROOTS:
        visit(name)
    return ordered


def paragraph(text):
    return f"<p>{escape(text)}</p>"


def action(library, title, params):
    return {
        "library": library.replace("-", " ", 1),
        "params": params,
        "subContentId": str(uuid5(NAMESPACE_URL, f"{LESSON_URL}#{title}")),
        "metadata": {"title": title, "license": "U"},
    }


def multiple_choice(copy):
    answers = [
        {
            "text": paragraph(option),
            "correct": index == copy["answerIndex"],
            "tipsAndFeedback": {"chosenFeedback": paragraph(feedback)},
        }
        for index, (option, feedback) in enumerate(zip(copy["options"], copy["feedback"], strict=True))
    ]
    return action(ROOTS[1], copy["title"], {
        "question": paragraph(copy["prompt"]),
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


def summary():
    groups = (
        (("The on-site energy ε₀ sets the band centre.",
          "The on-site energy ε₀ equals the bandwidth.",
          "The band centre is fixed by the lattice spacing alone."),
         "Compare what moves when you change ε₀ while holding t fixed."),
        (("A stronger hopping amplitude widens the band in proportion to t.",
          "Increasing t adds a second band to the one-orbital chain.",
          "Increasing t shifts all energies upward by the same amount."),
         "Compare the separation of the two band edges as t grows."),
        (("A horizontal band tangent gives zero group velocity at that wavevector.",
          "Group velocity is proportional to the energy at the wavevector.",
          "Every Bloch state moves forward whenever hopping is present."),
         "Group velocity comes from the local derivative with respect to k."),
    )
    return action(ROOTS[2], "Tight-binding summary", {
        "intro": paragraph("Select the correct statement in each group. Then continue to the Python lab invitation."),
        "summaries": [{"summary": [paragraph(statement) for statement in statements], "tip": tip}
                      for statements, tip in groups],
        "overallFeedback": [],
        "solvedLabel": "Progress:", "scoreLabel": "Wrong answers:", "resultLabel": "Your result",
        "labelCorrect": "Correct.", "labelIncorrect": "Try another statement.",
        "alternativeIncorrectLabel": "Incorrect", "labelCorrectAnswers": "Correct answers.",
        "tipButtonLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
        "progressText": "Progress :num of :total",
    })


def build_content(timeline):
    fps = timeline["fps"]
    last_frame = timeline["totalFrames"]
    questions = timeline["questions"]
    chapters = timeline["chapters"]
    if [q["id"] for q in questions] != list(QUESTIONS):
        raise ValueError("The final video must contain the three authored tight-binding questions in order.")
    if not isinstance(fps, int) or fps < 1 or not isinstance(last_frame, int) or last_frame < fps:
        raise ValueError("Expected an integer video frame rate and duration.")
    if not chapters or chapters[0]["startFrame"] != 0:
        raise ValueError("Chapters must begin at the start of the lecture.")
    starts = [chapter["startFrame"] for chapter in chapters]
    if starts != sorted(set(starts)) or starts[-1] >= last_frame:
        raise ValueError("Chapter starts must increase within the video.")

    def seconds(frame):
        return round(frame / fps, 6)

    interactions = []
    previous_end = 0
    for question in questions:
        copy = QUESTIONS[question["id"]]
        if (question["prompt"], question["options"], question["answerIndex"]) != (
            copy["prompt"], copy["options"], copy["answerIndex"]
        ):
            raise ValueError(f"Review distractor feedback against the final options for {question['id']}.")
        start, end = question["holdStartFrame"], question["holdEndFrame"]
        review, reveal, prompt = question["reviewFrame"], question["revealFrame"], question["promptFrame"]
        if not (
            0 <= review < prompt <= start < end <= reveal < last_frame
            and previous_end < start and 6 * fps <= end - start <= 10 * fps
        ):
            raise ValueError(f"Unexpected review and prediction timings for {question['id']}.")
        previous_end = end
        interactions.append({
            "duration": {"from": seconds(start), "to": seconds(end)},
            "pause": True, "displayType": "poster", "buttonOnMobile": True,
            "label": paragraph(copy["title"]),
            "x": 16, "y": 6, "width": 68, "height": 68,
            "libraryTitle": "Multiple Choice", "action": multiple_choice(copy),
            "visuals": {"backgroundColor": "rgb(255, 255, 255)", "boxShadow": True},
            "adaptivity": {
                "correct": {"seekTo": seconds(reveal), "allowOptOut": True,
                            "message": copy["continueMessage"], "seekLabel": copy["continueLabel"]},
                "wrong": {"seekTo": seconds(review), "allowOptOut": True,
                          "message": copy["reviewMessage"], "seekLabel": copy["reviewLabel"]},
                "requireCompletion": False,
            },
        })

    summary_frame = timeline["labFrame"]
    if not questions[-1]["revealFrame"] < summary_frame < last_frame:
        raise ValueError("Place the Summary after the last worked answer and before the end of the lecture.")
    return {
        "interactiveVideo": {
            "video": {
                "files": [{"path": LESSON_URL + VIDEO_PATH, "mime": "video/mp4"}],
                "startScreenOptions": {
                    "title": TITLE, "hideStartTitle": False,
                    "shortStartDescription": "Watch the lecture and test three predictions.",
                },
                "textTracks": {
                    "defaultTrackLabel": "Off" if timeline["timingMode"] == "captioned-visual-reading-intervals" else "English",
                    "videoTrack": [{"label": "English", "kind": "captions", "srcLang": "en",
                                    "track": {"path": NATIVE_CAPTIONS_PATH, "mime": "text/vtt"}}],
                },
            },
            "assets": {
                "interactions": interactions,
                "bookmarks": [{"time": seconds(ch["startFrame"]), "label": ch["title"]} for ch in chapters],
                "endscreens": [],
            },
            "summary": {"task": summary(), "displayAt": seconds(last_frame - summary_frame)},
        },
        "override": {
            "autoplay": False, "loop": False, "hasNoAutoPause": False,
            "showSolutionButton": "off", "retryButton": "on", "showRewind10": True,
            "showBookmarksmenuOnLoad": False, "preventSkippingMode": "none",
            "deactivateSound": False,
        },
    }


def write_zip_file(target, name, data):
    record = ZipInfo(name)
    record.compress_type = ZIP_DEFLATED
    record.external_attr = 0o644 << 16
    target.writestr(record, data, compresslevel=9)


def build(args):
    hub_digest = sha256(args.hub.read_bytes()).hexdigest()
    if hub_digest != HUB_SHA256:
        raise ValueError("The H5P Hub archive does not match the tested SHA-256.")
    timeline_source, captions = args.timeline.read_bytes(), args.captions.read_bytes()
    if not captions.decode("utf-8-sig").startswith("WEBVTT"):
        raise ValueError("Expected the released WEBVTT caption file.")
    timeline = loads(timeline_source.decode("utf-8-sig"))
    params = build_content(timeline)
    video_digest = sha256(args.video.read_bytes()).hexdigest()
    output = args.lesson / "h5p"
    assets = args.lesson / "assets"
    output.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)
    package = output / PACKAGE
    pending = package.with_suffix(".pending")
    with ZipFile(args.hub) as upstream:
        order = dependency_order(upstream)
        versions = {name: loads(upstream.read(f"{name}/library.json"))["patchVersion"] for name in order}
        if versions["H5P.Video-1.6"] != 81 or versions["H5P.InteractiveVideo-1.28"] != 38:
            raise ValueError("Unexpected H5P Video or Interactive Video release.")
        metadata = {
            "title": TITLE, "language": "en", "mainLibrary": "H5P.InteractiveVideo",
            "embedTypes": ["iframe"], "license": "U",
            "preloadedDependencies": list(map(dependency, order)),
        }
        with ZipFile(pending, "w") as target:
            write_zip_file(target, "h5p.json", json_bytes(metadata))
            write_zip_file(target, "content/content.json", json_bytes(params))
            write_zip_file(target, f"content/{NATIVE_CAPTIONS_PATH}", captions)
            for name in sorted(upstream.namelist()):
                path = PurePosixPath(name)
                if path.parts[0] not in order or name.endswith("/"):
                    continue
                if path.is_absolute() or ".." in path.parts or "\\" in name:
                    raise ValueError("Unsafe library path in the upstream archive.")
                write_zip_file(target, name, upstream.read(name))
    with ZipFile(pending) as native:
        if native.testzip() is not None or dependency_order(native) != order:
            raise ValueError("The native package failed its CRC or dependency check.")
        if native.read("content/content.json") != json_bytes(params):
            raise ValueError("The native activity differs from the authored content.")
        if native.read(f"content/{NATIVE_CAPTIONS_PATH}") != captions:
            raise ValueError("The native captions differ from the released captions.")
    pending.replace(package)
    activity_digest = sha256(package.read_bytes()).hexdigest()
    asset_version = sha256((video_digest + activity_digest).encode("ascii")).hexdigest()[:12]

    (output / "content.json").write_bytes(json_bytes(params))
    (output / "provenance.json").write_bytes(json_bytes({
        "source": HUB_URL, "sourceSHA256": hub_digest, "libraries": versions,
        "activitySHA256": activity_digest, "assetVersion": asset_version,
        "videoURL": LESSON_URL + VIDEO_PATH, "videoSHA256": video_digest,
        "captionSHA256": sha256(captions).hexdigest(), "timelineSHA256": sha256(timeline_source).hexdigest(),
        "fps": timeline["fps"], "totalFrames": timeline["totalFrames"], "summaryFrame": timeline["labFrame"],
    }))
    (assets / "lecture.json").write_bytes(json_bytes({
        "title": TITLE,
        "video": {"path": VIDEO_PATH, "publicUrl": LESSON_URL + VIDEO_PATH, "sha256": video_digest,
                  "fps": timeline["fps"], "totalFrames": timeline["totalFrames"], "timingMode": timeline["timingMode"]},
        "captionPath": CAPTIONS_PATH,
        "h5p": {"player": f"h5p/player.html?v={asset_version}",
                "download": f"h5p/{PACKAGE}?v={activity_digest[:12]}", "assetVersion": asset_version},
        "chapters": timeline["chapters"], "captions": timeline["cues"],
        "questions": [{**entry, **QUESTIONS[entry["id"]]} for entry in timeline["questions"]],
    }))
    (assets / "timeline.json").write_bytes(timeline_source)
    (args.lesson / CAPTIONS_PATH).write_bytes(captions)
    print(f"Verified {PACKAGE} with {len(order)} runtime libraries and {package.stat().st_size:,} bytes.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path, required=True)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--captions", type=Path, required=True)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--lesson", type=Path, required=True)
    build(parser.parse_args())
