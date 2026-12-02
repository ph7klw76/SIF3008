"""Build the Band Folding native Interactive Video from the release timeline."""

from argparse import ArgumentParser
from hashlib import sha256
from html import escape
from json import dumps, loads
from pathlib import Path, PurePosixPath
import re
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


TITLE = "Band Folding and the Density of States"
ROOTS = ("H5P.InteractiveVideo-1.28", "H5P.MultiChoice-1.16", "H5P.Summary-1.10")
UPSTREAM = "https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo"
HUB_SHA256 = "998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723"
PACKAGE = "band-folding-interactive-video.h5p"
QUESTION_COPY = {
    "predict-fold": {
        "title": "Fold a wavevector",
        "prompt": "The real-space cell doubles from a to 2a. Where does k = 3π/(4a) fold in the reduced zone?",
        "options": ["−π/(4a)", "+π/(4a)", "0"], "answerIndex": 0,
        "feedback": (
            "Correct. The reciprocal spacing is π/a. Subtract it from 3π/(4a) to get −π/(4a).",
            "This has the right magnitude and the opposite sign. Subtract a full π/a from 3π/(4a) to move across zero.",
            "A state folds to zero when its original wavevector is an integer multiple of π/a. Here the original wavevector is three quarters of that interval.",
        ),
        "reviewLabel": "Review the folding rule",
        "reviewMessage": "Review the reciprocal shift, then revisit this prediction.",
        "continueLabel": "Show the folded wavevector",
        "continueMessage": "Continue to the worked fold.",
    },
    "predict-transfer": {
        "title": "Regroup the square lattice",
        "prompt": "Regroup the unchanged square lattice into 3×3 supercells. How many folded branches appear, and what happens to the DOS per primitive cell?",
        "options": ["3 branches · same DOS", "9 branches · same DOS", "9 branches · new DOS"], "answerIndex": 1,
        "feedback": (
            "Three is the count along one axis. Each of the three reciprocal shifts along x combines with three along y, giving 3×3 branches.",
            "Correct. The nine branches relabel the original states. Their energies and the DOS per primitive cell stay the same.",
            "Nine is the right branch count. The hopping and spectrum stay fixed, so the normalized energy count per primitive cell stays the same as well.",
        ),
        "reviewLabel": "Review state counting",
        "reviewMessage": "Review the link between reciprocal-zone area and branch count, then revisit the prediction.",
        "continueLabel": "Show the nine-branch reasoning",
        "continueMessage": "Continue to the worked example.",
    },
}


def read_json(path):
    return loads(path.read_text(encoding="utf-8-sig"))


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
            raise ValueError(f"Circular H5P runtime dependency: {name}")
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
            "subContentId": str(uuid5(NAMESPACE_URL, f"SIF3008/Band-Folding/{title}")),
            "metadata": {"title": title, "license": "U"}}


def choice(question, copy):
    return action(ROOTS[1], copy["title"], {
        "question": paragraph(copy["prompt"]),
        "answers": [{"text": paragraph(label), "correct": index == question["answerIndex"],
                     "tipsAndFeedback": {"chosenFeedback": paragraph(message)}}
                    for index, (label, message) in enumerate(zip(question["options"], copy["feedback"], strict=True))],
        "overallFeedback": [],
        "behaviour": {"type": "single", "randomAnswers": False, "enableCheckButton": True,
                      "enableRetry": True, "enableSolutionsButton": False, "singlePoint": True,
                      "passPercentage": 100, "showScorePoints": True},
        "UI": {"checkAnswerButton": "Check", "submitAnswerButton": "Submit", "showSolutionButton": "Show solution",
               "tryAgainButton": "Retry", "tipsLabel": "Show tip", "scoreBarLabel": "You got :num out of :total points",
               "tipAvailable": "Tip available", "feedbackAvailable": "Feedback available", "readFeedback": "Read feedback",
               "wrongAnswer": "Wrong answer", "correctAnswer": "Correct answer", "shouldCheck": "Select this answer",
               "shouldNotCheck": "Do not select this answer", "noInput": "Select an answer first.",
               "a11yCheck": "Check your selection and read the feedback.", "a11yShowSolution": "Reveal the correct answer.",
               "a11yRetry": "Clear your selection and try again."},
    })


def summary():
    groups = (
        (("A doubled bookkeeping cell gives a narrower zone and more branches with the same original states.",
          "A doubled bookkeeping cell doubles the total number of electronic states.",
          "A doubled bookkeeping cell makes the reduced Brillouin zone wider."),
         "Compare the reduced-zone width with the number of branches."),
        (("Alternating the hopping amplitudes changes the Hamiltonian and can open a gap at the zone edge.",
          "Grouping consecutive sites into pairs always opens a gap at the zone edge.",
          "The zone-edge gap is fixed by the bookkeeping cell length alone."),
         "Compare the uniform chain and the chain with alternating bonds."),
        (("Normalizing per primitive cell gives the same DOS after pure folding of the unchanged square lattice.",
          "Sampling only a high-symmetry path gives the two-dimensional DOS.",
          "The DOS per primitive cell is multiplied by the number of folded branches."),
         "Count each original state once with weights over the full two-dimensional zone."),
    )
    return action(ROOTS[2], "Band folding and DOS summary", {
        "intro": paragraph("Select the correct statement in each group. Then continue to the lab invitation."),
        "summaries": [{"summary": [paragraph(statement) for statement in statements], "tip": tip}
                      for statements, tip in groups],
        "overallFeedback": [], "solvedLabel": "Progress:", "scoreLabel": "Wrong answers:", "resultLabel": "Your result",
        "labelCorrect": "Correct.", "labelIncorrect": "Try another statement.", "alternativeIncorrectLabel": "Incorrect",
        "labelCorrectAnswers": "Correct answers.", "tipButtonLabel": "Show tip",
        "scoreBarLabel": "You got :num out of :total points", "progressText": "Progress :num of :total",
    })


def build_content(timeline, config):
    fps = timeline["fps"]
    final_frame = timeline["totalFrames"]
    video = config["video"]
    video_id = video["id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Expected an eleven-character YouTube video ID.")
    if (video["fps"], video["renderedFrames"], config["questions"]) != (fps, final_frame, timeline["questions"]):
        raise ValueError("Lecture configuration does not match the authoritative video schedule.")
    if [q["id"] for q in timeline["questions"]] != list(QUESTION_COPY):
        raise ValueError("Expected the two final Band Folding prediction checkpoints.")

    def seconds(frame):
        return round(frame / fps, 6)

    interactions = []
    for question in timeline["questions"]:
        copy = QUESTION_COPY[question["id"]]
        if (question["options"], question["answerIndex"]) != (copy["options"], copy["answerIndex"]):
            raise ValueError(f"Check distractor feedback against the latest option order: {question['id']}.")
        start, end = question["holdStartFrame"], question["holdEndFrame"]
        review, reveal, prompt = question["reviewFrame"], question["revealFrame"], question["promptFrame"]
        if not 0 <= review < prompt < start < end == reveal < final_frame or end - start != 8 * fps:
            raise ValueError(f"Unexpected prediction or review frame timing: {question['id']}.")
        interactions.append({
            "duration": {"from": seconds(start), "to": seconds(end)}, "pause": True,
            "displayType": "poster", "buttonOnMobile": True, "label": paragraph(copy["title"]),
            "x": 16, "y": 6, "width": 68, "height": 68, "libraryTitle": "Multiple Choice",
            "action": choice(question, copy),
            "visuals": {"backgroundColor": "rgb(255, 255, 255)", "boxShadow": True},
            "adaptivity": {
                "correct": {"seekTo": seconds(reveal), "allowOptOut": True, "message": copy["continueMessage"],
                            "seekLabel": copy["continueLabel"]},
                "wrong": {"seekTo": seconds(review), "allowOptOut": True, "message": copy["reviewMessage"],
                          "seekLabel": copy["reviewLabel"]}, "requireCompletion": False,
            },
        })

    summary_frame = timeline["labFrame"]
    if not timeline["questions"][-1]["revealFrame"] < summary_frame < final_frame:
        raise ValueError("The Summary must follow the final worked explanation and precede the end.")
    bookmarks = [{"time": seconds(chapter["startFrame"]), "label": chapter["title"]}
                 for chapter in timeline["chapters"]]
    content = {"interactiveVideo": {
        "video": {"files": [{"path": f"https://www.youtube.com/watch?v={video_id}", "mime": "video/YouTube"}],
                  "startScreenOptions": {"title": TITLE, "hideStartTitle": False,
                                         "shortStartDescription": "Watch the lecture and make two predictions."},
                  "textTracks": {"videoTrack": []}},
        "assets": {"interactions": interactions, "bookmarks": bookmarks, "endscreens": []},
        "summary": {"task": summary(), "displayAt": seconds(final_frame - summary_frame)},
    }, "override": {"autoplay": False, "loop": False, "hasNoAutoPause": False,
                    "showSolutionButton": "off", "retryButton": "on", "showRewind10": True,
                    "showBookmarksmenuOnLoad": False, "preventSkippingMode": "none", "deactivateSound": False}}
    return content, summary_frame


def write_zip_file(target, name, data):
    stamp = ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0))
    stamp.compress_type = ZIP_DEFLATED
    stamp.external_attr = 0o644 << 16
    target.writestr(stamp, data, compresslevel=9)


def build(args):
    hub_digest = sha256(args.hub.read_bytes()).hexdigest()
    if hub_digest != HUB_SHA256:
        raise ValueError("The installed H5P Hub archive does not match the tested SHA-256.")
    config = read_json(args.config)
    timeline_digest = config["provenance"]["timelineSHA256"]
    if args.timeline:
        timeline = read_json(args.timeline)
        if sha256(args.timeline.read_bytes()).hexdigest() != timeline_digest:
            raise ValueError("The release configuration points to a different production timeline.")
    else:
        timeline = {
            "fps": config["video"]["fps"], "totalFrames": config["video"]["renderedFrames"],
            "questions": config["questions"], "labFrame": config["labFrame"],
            "chapters": config["chapters"],
        }
    params, summary_frame = build_content(timeline, config)
    args.output.mkdir(parents=True, exist_ok=True)
    package = args.output / PACKAGE
    pending = package.with_suffix(".pending")
    with ZipFile(args.hub) as upstream:
        order = dependency_order(upstream)
        versions = {name: loads(upstream.read(f"{name}/library.json"))["patchVersion"] for name in order}
        if versions.get("H5P.Video-1.6") != 81:
            raise ValueError("Expected the vetted YouTube adapter 1.6.81.")
        metadata = {"title": TITLE, "language": "en", "mainLibrary": "H5P.InteractiveVideo",
                    "embedTypes": ["iframe"], "license": "U", "preloadedDependencies": list(map(dependency, order))}
        with ZipFile(pending, "w") as target:
            write_zip_file(target, "h5p.json", json_bytes(metadata))
            write_zip_file(target, "content/content.json", json_bytes(params))
            for name in sorted(upstream.namelist()):
                path = PurePosixPath(name)
                if path.parts[0] not in order or name.endswith("/"):
                    continue
                if path.is_absolute() or ".." in path.parts or "\\" in name:
                    raise ValueError("Unsafe library path in the upstream archive.")
                write_zip_file(target, name, upstream.read(name))
    with ZipFile(pending) as native:
        if native.testzip() is not None or dependency_order(native) != order:
            raise ValueError("The native H5P package did not pass its CRC or dependency check.")
        if native.read("content/content.json") != json_bytes(params):
            raise ValueError("Native package and authored content differ.")
    pending.replace(package)
    (args.output / "content.json").write_bytes(json_bytes(params))
    (args.output / "provenance.json").write_bytes(json_bytes({
        "source": UPSTREAM, "sourceSHA256": hub_digest, "libraries": versions,
        "activitySHA256": sha256(package.read_bytes()).hexdigest(), "videoId": config["video"]["id"],
        "timelineSHA256": timeline_digest, "fps": timeline["fps"],
        "totalFrames": timeline["totalFrames"], "summaryFrame": summary_frame, "questions": timeline["questions"],
    }))
    print(f"Verified {PACKAGE} with {len(order)} runtime libraries and {package.stat().st_size:,} bytes.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path, required=True)
    parser.add_argument("--timeline", type=Path, help="Optional original production timeline for a consistency check")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    build(parser.parse_args())
