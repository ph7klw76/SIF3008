"""Build the Drude lecture's native H5P package from pinned upstream libraries."""

from argparse import ArgumentParser
from hashlib import sha256
from json import dumps, loads
from pathlib import Path, PurePosixPath
import re
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


TITLE = "Drude and free-electron models"
VIDEO_ID = "tJbWcrcRUUA"
ROOTS = ("H5P.InteractiveVideo-1.28", "H5P.MultiChoice-1.16", "H5P.Summary-1.10")
UPSTREAM = "https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo"


def read_json(path):
    return loads(path.read_text(encoding="utf-8-sig"))


def json_bytes(obj):
    return (dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def dependency(name):
    machine, version = name.rsplit("-", 1)
    major, minor = (int(number) for number in version.split("."))
    return {"machineName": machine, "majorVersion": major, "minorVersion": minor}


def dependency_order(source):
    ordered = []
    active = set()

    def visit(name):
        if name in ordered:
            return
        if name in active:
            raise ValueError(f"Circular runtime dependency in upstream library {name}")
        active.add(name)
        library = loads(source.read(name + "/library.json"))
        for item in library.get("preloadedDependencies", []):
            visit(f"{item['machineName']}-{item['majorVersion']}.{item['minorVersion']}")
        active.remove(name)
        ordered.append(name)

    for name in ROOTS:
        visit(name)
    return ordered


def action(library_name, name, params):
    library = library_name.replace("-", " ", 1)
    return {"library": library, "params": params,
            "subContentId": str(uuid5(NAMESPACE_URL, f"SIF3008/Drude/{VIDEO_ID}/{name}")),
            "metadata": {"title": name, "license": "U"}}


def choice(question):
    labels = ("2<sup>1/3</sup>", "2", "2<sup>2/3</sup>")
    feedback = (
        "Correct. Doubling the number density doubles the occupied volume in k-space. The sphere radius grows by the cube root of two.",
        "A factor of two belongs to the occupied volume. The radius and the volume grow at different rates because the volume is proportional to the radius cubed.",
        "This is the scale factor for the Fermi energy. The energy goes as the square of the Fermi radius.",
    )
    if question["choices"] != ["2^(1/3)", "2", "2^(2/3)"] or question["answerIndex"] != 0:
        raise ValueError("The source quiz changed. Recheck the distractor feedback before building.")
    return action(ROOTS[1], "Predict the Fermi radius", {
        "question": "<p>" + question["prompt"] + "</p>",
        "answers": [{"text": f"<p>{label}</p>", "correct": index == question["answerIndex"],
                     "tipsAndFeedback": {"chosenFeedback": f"<p>{message}</p>"}}
                    for index, (label, message) in enumerate(zip(labels, feedback))],
        "overallFeedback": [],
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
    groups = (
        (
            "At fixed carrier density and effective mass, doubling the relaxation time doubles the DC conductivity.",
            "Doubling the relaxation time halves the DC conductivity at fixed density and mass.",
            "The DC conductivity is independent of the relaxation time.",
            "Use the Drude relation σ₀ = ne²τ/m.",
        ),
        (
            "For a three-dimensional free-electron gas, the Fermi radius is proportional to the cube root of density.",
            "For a three-dimensional free-electron gas, the Fermi radius is proportional to density.",
            "For a three-dimensional free-electron gas, the Fermi radius is proportional to the square of density.",
            "Count the occupied states inside a sphere in k-space.",
        ),
    )
    return action(ROOTS[2], "Drude and Fermi-surface summary", {
        "intro": "<p>Select the correct statement in each group.</p>",
        "summaries": [{"summary": [f"<p>{statement}</p>" for statement in group[:3]], "tip": group[3]}
                      for group in groups],
        "overallFeedback": [],
        "solvedLabel": "Progress:", "scoreLabel": "Wrong answers:", "resultLabel": "Your result",
        "labelCorrect": "Correct.", "labelIncorrect": "Try another statement.", "alternativeIncorrectLabel": "Incorrect",
        "labelCorrectAnswers": "Correct answers.", "tipButtonLabel": "Show tip",
        "scoreBarLabel": "You got :num out of :total points", "progressText": "Progress :num of :total",
    })


def content(lecture):
    video = lecture["video"]
    video_id = video["id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("A YouTube video ID must have 11 URL-safe characters.")
    fps = video["fps"]
    question = lecture["prediction"]
    chapters = lecture["chapters"]
    prediction = next(row["frame"] for row in chapters if row["id"] == "prediction")
    reveal = next(row["frame"] for row in chapters if row["id"] == "fermi")
    start, end, review = (question[k] for k in ("holdStartFrame", "holdEndFrame", "reviewFrame"))
    if not (fps > 0 and 0 <= prediction < start < end == reveal == review < video["renderedFrames"]
            and end - start == 8 * fps):
        raise ValueError("The prediction hold and review do not agree with the published lecture chapters.")

    def seconds(frame):
        return round(frame / fps, 6)

    bookmarks = [{"time": seconds(row["frame"]), "label": row["title"]} for row in chapters]
    question_action = choice(question)
    interaction = {
        "duration": {"from": seconds(start), "to": seconds(end)},
        "pause": True, "displayType": "poster", "buttonOnMobile": True,
        "label": "<p>Predict the Fermi radius</p>", "x": 16, "y": 6, "width": 68, "height": 64,
        "libraryTitle": "Multiple Choice", "action": question_action,
        "visuals": {"backgroundColor": "rgb(255, 255, 255)", "boxShadow": True},
        "adaptivity": {
            "correct": {"seekTo": seconds(reveal), "allowOptOut": True,
                        "message": "Continue to the state-counting derivation.", "seekLabel": "Show the derivation"},
            "wrong": {"seekTo": seconds(review), "allowOptOut": True,
                      "message": "Review the sphere argument, then revisit the prediction.", "seekLabel": "Review the Fermi sphere"},
            "requireCompletion": False,
        },
    }
    return {"interactiveVideo": {
        "video": {"files": [{"path": f"https://www.youtube.com/watch?v={video_id}", "mime": "video/YouTube"}],
                  "startScreenOptions": {"title": TITLE, "hideStartTitle": False,
                                         "shortStartDescription": "Watch the lecture, then predict how the Fermi radius changes."},
                  "textTracks": {"videoTrack": []}},
        "assets": {"interactions": [interaction], "bookmarks": bookmarks, "endscreens": []},
        "summary": {"task": summary(), "displayAt": 3},
    }, "override": {"autoplay": False, "loop": False, "hasNoAutoPause": False,
                    "showSolutionButton": "off", "retryButton": "on", "showRewind10": True,
                    "showBookmarksmenuOnLoad": False, "preventSkippingMode": "none", "deactivateSound": False}}


def write_zip_file(target, name, data):
    stamp = ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0))
    stamp.compress_type = ZIP_DEFLATED
    stamp.external_attr = 0o644 << 16
    target.writestr(stamp, data, compresslevel=9)


def build(args):
    hub_digest = sha256(args.hub.read_bytes()).hexdigest()
    if hub_digest != args.hub_sha256.lower():
        raise ValueError("Upstream Hub ZIP did not match the expected SHA-256")
    lecture = read_json(args.lecture)
    params = content(lecture)
    args.output.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.hub) as upstream:
        order = dependency_order(upstream)
        metadata = {"title": TITLE, "language": "en", "mainLibrary": "H5P.InteractiveVideo",
                    "embedTypes": ["iframe"], "license": "U", "preloadedDependencies": [dependency(name) for name in order]}
        target_file = args.output / "drude-interactive-video.h5p"
        with ZipFile(target_file, "w") as target:
            for filename, data in (("h5p.json", json_bytes(metadata)), ("content/content.json", json_bytes(params))):
                write_zip_file(target, filename, data)
            for name in sorted(upstream.namelist()):
                path = PurePosixPath(name)
                if path.parts[0] in order and not name.endswith("/"):
                    if path.is_absolute() or ".." in path.parts or "\\" in name:
                        raise ValueError("Unsafe library path in upstream package")
                    write_zip_file(target, name, upstream.read(name))
        versions = {name: loads(upstream.read(name + "/library.json"))["patchVersion"] for name in order}
    with ZipFile(target_file) as archive:
        if archive.testzip() is not None or dependency_order(archive) != order:
            raise ValueError("Native archive failed CRC or dependency validation")
    (args.output / "content.json").write_bytes(json_bytes(params))
    (args.output / "provenance.json").write_bytes(json_bytes({
        "source": UPSTREAM, "sourceSHA256": hub_digest, "libraries": versions,
        "activitySHA256": sha256(target_file.read_bytes()).hexdigest(), "videoId": lecture["video"]["id"],
    }))
    print(f"Verified {target_file.name} with {len(order)} runtime libraries and {target_file.stat().st_size:,} bytes.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--hub", type=Path, required=True)
    parser.add_argument("--hub-sha256", required=True)
    parser.add_argument("--lecture", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    build(parser.parse_args())
