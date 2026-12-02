"""Build the learner-facing chapter, assessment and transcript data."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import re


PRACTICE = [
    {
        "prompt": "Two folded bands touch at the new zone edge. Which change can split them in this chain?",
        "choices": [
            {"text": "Label the same chain with a larger cell again.",
             "feedback": "Regrouping sites leaves the hopping and spectrum unchanged. Look for a change in the bonds."},
            {"text": "Make alternate hopping amplitudes unequal.",
             "feedback": "Correct. Unequal hopping breaks translation by one site and opens a gap of 2|t₁ − t₂| at the new edge."},
            {"text": "Change the Fermi energy while keeping both hoppings equal.",
             "feedback": "The Fermi energy changes occupation. The single-particle energies and crossing stay where they were."},
        ],
        "answerIndex": 1,
        "reviewChapter": "gap",
    },
    {
        "prompt": "A student builds a DOS histogram from Γ–X–M–Γ alone. Why can the bin heights differ from a full-zone histogram?",
        "choices": [
            {"text": "The path does not sample equal areas across the zone.",
             "feedback": "Correct. The path selects directions with zero area in the zone. A DOS counts states throughout the zone."},
            {"text": "A histogram cannot use the units E/t.",
             "feedback": "Either E or E/t works with consistent bin widths. The sampling measure is the issue here."},
            {"text": "Band folding always changes the energy spectrum.",
             "feedback": "The same crystal described with a larger cell has the same energies. Compare path and full-zone samples for a fixed cell."},
        ],
        "answerIndex": 0,
        "reviewChapter": "dos",
    },
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path)
    parser.add_argument("verification", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--youtube-id", required=True)
    parser.add_argument("--uploaded-seconds", type=float, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", args.youtube_id):
        parser.error("--youtube-id must be an 11-character video ID")
    if not math.isfinite(args.uploaded_seconds) or args.uploaded_seconds <= 0:
        parser.error("--uploaded-seconds must be the positive measured upload duration")

    raw_timeline = args.timeline.read_bytes()
    timeline = json.loads(raw_timeline)
    verification = json.loads(args.verification.read_bytes())
    if verification["timelineSHA256"] != hashlib.sha256(raw_timeline).hexdigest() or verification["fullDecode"] != "pass":
        raise ValueError("Only a render-verified timeline can supply the public lecture data.")

    fps, frames = timeline["fps"], timeline["totalFrames"]
    config = {
        "schemaVersion": 1,
        "video": {"id": args.youtube_id, "url": f"https://youtu.be/{args.youtube_id}", "fps": fps,
                  "renderedFrames": frames, "renderedSeconds": frames / fps,
                  "uploadedSeconds": args.uploaded_seconds, "renderedSha256": verification["sha256"]},
        "h5p": {"player": "h5p/player.html", "download": "h5p/band-folding-interactive-video.h5p"},
        "chapters": timeline["chapters"],
        "captions": [{key: cue[key] for key in ("text", "startFrame", "endFrame")} for cue in timeline["cues"]],
        "questions": timeline["questions"],
        "summaryFrame": timeline["summaryFrame"],
        "labFrame": timeline["labFrame"],
        "practice": PRACTICE,
        "provenance": {"timelineSHA256": verification["timelineSHA256"], "notesBlob": timeline["sources"][0]["blob"],
                       "voice": timeline["voice"]["label"]},
    }
    args.output.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
