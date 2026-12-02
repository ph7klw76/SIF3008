"""Author the Kronig–Penney native Interactive Video from its measured timeline."""

from argparse import ArgumentParser
from hashlib import sha256
from html import escape
from json import dumps, loads
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlparse
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

TITLE = "Kronig–Penney Model"
ROOTS = ("H5P.InteractiveVideo-1.28", "H5P.MultiChoice-1.16", "H5P.Summary-1.10")
UPSTREAM = "https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo"
HUB_SHA256 = "998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723"
PACKAGE = "kronig-penney-interactive-video.h5p"
CAPTIONS = "files/kronig-penney-captions.vtt"
VIDEO_PATH = "media/kronig-penney.mp4"

QUESTIONS = {
    "folding": {
        "title": "Fold the free parabola",
        "options": ["Yes. A gap opens at the zone edge.", "No. The folded branches still touch."],
        "correct": 1,
        "wrong": {
            0: "The zone boundary changes the wavevector labels. Both free-electron branches still meet at the same energy at ka = ±π.",
        },
        "reviewLabel": "Revisit the opening question",
        "reviewMessage": "Replay the comparison with a free electron and think again about what folding changes.",
        "continueLabel": "See the folded branches",
        "continueMessage": "Continue to the explanation of why the crossing remains.",
    },
    "raise-p": {
        "title": "Raise the barrier strength",
        "options": ["The lower edge", "The upper edge", "Both edges"],
        "correct": 1,
        "wrong": {
            0: "At x = π, the standing wave vanishes at every spike. The lower edge stays at its free-electron energy.",
            2: "The lower-edge standing wave has nodes at the spikes. A larger barrier can shift the other edge while this nodal state keeps its energy.",
        },
        "reviewLabel": "Review the derivative jump",
        "reviewMessage": "Check how the change in slope depends on the wavefunction at a spike.",
        "continueLabel": "See which edge moves",
        "continueMessage": "Continue to compare the two gaps at the same lattice spacing.",
    },
}

SUMMARY = (
    (("Folding a free-electron parabola preserves its crossing at the zone boundary.",
      "Folding alone separates the two free branches in energy at the zone boundary.",
      "The free branches meet only at the center of the reduced zone."),
     "Think about whether the period enters the potential or only the wavevector labels."),
    (("A real Bloch wavevector exists at energies for which |F(E)| ≤ 1.",
      "At each fixed k, every energy satisfying |F(E)| ≤ 1 solves the dispersion equation.",
      "Real Bloch wavevectors require |F(E)| > 1."),
     "The range of cos(ka) is [−1, 1]. A particular k fixes one value in that range."),
    (("At fixed lattice spacing, the lower edge stays fixed because the wave has a node at each spike.",
      "At fixed lattice spacing, both first-gap edges move together as the strength increases.",
      "The lower-edge wave has a maximum at every spike."),
     "The derivative jump is proportional to the value of the wavefunction at the spike."),
)


def json_bytes(value):
    return (dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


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
            raise ValueError(f"Circular H5P runtime dependency: {name}.")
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
    return {"library": library.replace("-", " ", 1), "params": params,
            "subContentId": str(uuid5(NAMESPACE_URL, f"SIF3008/Kronig-Penney/{title}")),
            "metadata": {"title": title, "license": "U"}}


def choice(question, copy):
    answers = []
    for index, label in enumerate(question["options"]):
        correct = index == question["correct"]
        message = "Correct. " + question["feedback"] if correct else copy["wrong"][index]
        answers.append({"text": paragraph(label), "correct": correct,
                        "tipsAndFeedback": {"chosenFeedback": paragraph(message)}})
    return action(ROOTS[1], copy["title"], {
        "question": paragraph(question["text"]), "answers": answers, "overallFeedback": [],
        "behaviour": {"type": "single", "randomAnswers": False, "enableCheckButton": True,
                      "enableRetry": True, "enableSolutionsButton": False, "singlePoint": True,
                      "passPercentage": 100, "showScorePoints": True},
        "UI": {"checkAnswerButton": "Check", "submitAnswerButton": "Submit", "showSolutionButton": "Show solution",
               "tryAgainButton": "Retry", "tipsLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
               "tipAvailable": "Tip available", "feedbackAvailable": "Feedback available", "readFeedback": "Read feedback",
               "wrongAnswer": "Wrong answer", "correctAnswer": "Correct answer", "shouldCheck": "Select this answer",
               "shouldNotCheck": "Do not select this answer", "noInput": "Select an answer first.",
               "a11yCheck": "Check your selection and read the feedback.",
               "a11yShowSolution": "Reveal the correct answer.", "a11yRetry": "Clear your selection and try again."},
    })


def summary():
    return action(ROOTS[2], "Kronig–Penney summary", {
        "intro": paragraph("Select the correct statement in each group. Then continue to the lab invitation."),
        "summaries": [{"summary": [paragraph(statement) for statement in statements], "tip": tip}
                      for statements, tip in SUMMARY],
        "overallFeedback": [], "solvedLabel": "Progress:", "scoreLabel": "Wrong answers:",
        "resultLabel": "Your result", "labelCorrect": "Correct.", "labelIncorrect": "Try another statement.",
        "alternativeIncorrectLabel": "Incorrect", "labelCorrectAnswers": "Correct answers.",
        "tipButtonLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
        "progressText": "Progress :num of :total",
    })


def build_content(timeline, public_url):
    url = urlparse(public_url)
    if (url.scheme != "https" or not url.hostname or url.username or url.password
            or url.query or url.fragment or not url.path.endswith("/" + VIDEO_PATH)):
        raise ValueError("Expected the planned public HTTPS media URL for this lecture.")
    fps, final = timeline["fps"], timeline["totalFrames"]
    if timeline["status"] != "measured" or list(QUESTIONS) != [q["id"] for q in timeline["questions"]]:
        raise ValueError("Expected the measured lecture timeline with both original question IDs.")

    def seconds(frame):
        return round(frame / fps, 6)

    interactions = []
    for question in timeline["questions"]:
        copy = QUESTIONS[question["id"]]
        if (question["options"], question["correct"]) != (copy["options"], copy["correct"]):
            raise ValueError(f"The distractor feedback must match the final answer order for {question['id']}.")
        start, end, review = question["questionFrame"], question["revealFrame"], question["reviewFrame"]
        if not 0 <= review < start < end < final or end - start != fps * question["holdSeconds"]:
            raise ValueError(f"Invalid prediction or review interval for {question['id']}.")
        interactions.append({
            "duration": {"from": seconds(start), "to": seconds(end)}, "pause": True,
            "displayType": "poster", "buttonOnMobile": True, "label": paragraph(copy["title"]),
            "x": 16, "y": 6, "width": 68, "height": 68, "libraryTitle": "Multiple Choice",
            "action": choice(question, copy),
            "visuals": {"backgroundColor": "rgb(255, 255, 255)", "boxShadow": True},
            "adaptivity": {
                "correct": {"seekTo": seconds(end), "allowOptOut": True, "message": copy["continueMessage"],
                            "seekLabel": copy["continueLabel"]},
                "wrong": {"seekTo": seconds(review), "allowOptOut": True, "message": copy["reviewMessage"],
                          "seekLabel": copy["reviewLabel"]},
                "requireCompletion": False,
            },
        })

    summary_frame = next(scene["startFrame"] for scene in timeline["scenes"] if scene["id"] == "recap")
    if not timeline["questions"][-1]["revealFrame"] < summary_frame < final:
        raise ValueError("The Summary follows the second explanation and leaves time for the lab invitation.")
    bookmarks = [{"time": seconds(chapter["frame"]), "label": chapter["title"]} for chapter in timeline["chapters"]]
    return {"interactiveVideo": {
        "video": {"files": [{"path": public_url, "mime": "video/mp4"}],
                  "startScreenOptions": {"title": TITLE, "hideStartTitle": False,
                                         "shortStartDescription": "Watch the lecture and test two predictions."},
                  "textTracks": {"defaultTrackLabel": "Off", "videoTrack": [
                      {"label": "English", "kind": "captions", "srcLang": "en",
                       "track": {"path": CAPTIONS, "mime": "text/vtt"}}]}},
        "assets": {"interactions": interactions, "bookmarks": bookmarks, "endscreens": []},
        "summary": {"task": summary(), "displayAt": seconds(final - summary_frame)},
    }, "override": {"autoplay": False, "loop": False, "hasNoAutoPause": False, "showSolutionButton": "off",
                    "retryButton": "on", "showRewind10": True, "showBookmarksmenuOnLoad": False,
                    "preventSkippingMode": "none", "deactivateSound": False}}, summary_frame


def check_captions(data, timeline):
    def vtt_timestamp(frame):
        milliseconds = round(frame * 1000 / timeline["fps"])
        seconds, ms = divmod(milliseconds, 1000)
        minutes, sec = divmod(seconds, 60)
        hours, minute = divmod(minutes, 60)
        return f"{hours:02}:{minute:02}:{sec:02}.{ms:03}"

    vtt = data.decode("utf-8-sig").replace("\r\n", "\n").strip()
    sections = re.split(r"\n{2,}", vtt)
    if sections[0] != "WEBVTT" or len(sections) != len(timeline["captions"]) + 1:
        raise ValueError("The WebVTT cue count differs from the measured timeline.")
    for index, (cue, section) in enumerate(zip(timeline["captions"], sections[1:], strict=True), 1):
        timing = f"{vtt_timestamp(cue['startFrame'])} --> {vtt_timestamp(cue['endFrame'])}"
        if section != f"{index}\n{timing}\n{cue['text']}":
            raise ValueError(f"The WebVTT content or timing differs at cue {index}.")


def write_member(target, name, data):
    stamp = ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
    stamp.compress_type = ZIP_DEFLATED
    stamp.external_attr = 0o644 << 16
    target.writestr(stamp, data, compresslevel=9)


def build(args):
    hub_digest = sha256(args.hub.read_bytes()).hexdigest()
    if hub_digest != HUB_SHA256:
        raise ValueError("The installed H5P Hub archive does not match the verified SHA-256.")
    timeline_bytes, captions = args.timeline.read_bytes(), args.captions.read_bytes()
    timeline = loads(timeline_bytes)
    check_captions(captions, timeline)
    params, summary_frame = build_content(timeline, args.video_url)
    content = json_bytes(params)
    args.output.mkdir(parents=True, exist_ok=True)
    package = args.output / PACKAGE
    pending = package.with_suffix(".pending")
    with ZipFile(args.hub) as upstream:
        order = dependency_order(upstream)
        versions = {name: loads(upstream.read(f"{name}/library.json"))["patchVersion"] for name in order}
        if versions["H5P.Video-1.6"] != 81:
            raise ValueError("Expected the vetted H5P Video adapter 1.6.81.")
        metadata = {"title": TITLE, "language": "en", "mainLibrary": "H5P.InteractiveVideo",
                    "embedTypes": ["iframe"], "license": "U", "preloadedDependencies": list(map(dependency, order))}
        with ZipFile(pending, "w") as target:
            write_member(target, "h5p.json", json_bytes(metadata))
            write_member(target, "content/content.json", content)
            write_member(target, "content/" + CAPTIONS, captions)
            for name in sorted(upstream.namelist()):
                path = PurePosixPath(name)
                if path.parts[0] not in order or name.endswith("/"):
                    continue
                if path.is_absolute() or ".." in path.parts or "\\" in name:
                    raise ValueError("Unsafe library path in the upstream archive.")
                write_member(target, name, upstream.read(name))
    with ZipFile(pending) as native:
        if native.testzip() is not None or dependency_order(native) != order:
            raise ValueError("The native archive did not pass CRC or dependency checks.")
        if native.read("content/content.json") != content or native.read("content/" + CAPTIONS) != captions:
            raise ValueError("Native and authored content differ.")
    pending.replace(package)
    (args.output / "content.json").write_bytes(content)
    (args.output / "provenance.json").write_bytes(json_bytes({
        "source": UPSTREAM, "sourceSHA256": hub_digest, "libraries": versions,
        "activitySHA256": sha256(package.read_bytes()).hexdigest(), "videoPublicUrl": args.video_url,
        "videoPath": VIDEO_PATH, "timelineSHA256": sha256(timeline_bytes).hexdigest(),
        "captionsSHA256": sha256(captions).hexdigest(), "fps": timeline["fps"],
        "totalFrames": timeline["totalFrames"], "summaryFrame": summary_frame, "questions": timeline["questions"],
    }))
    print(f"Validated {package.name} with {len(order)} runtime libraries and {len(timeline['captions'])} caption cues.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path, required=True)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--captions", type=Path, required=True)
    parser.add_argument("--video-url", required=True)
    parser.add_argument("--output", type=Path, required=True)
    build(parser.parse_args())
