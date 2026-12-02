# Watch & Question

The activity pauses at the spin-pair, chain, and coupling-inference predictions. Each distractor has specific feedback and a review jump. The three-statement Summary precedes the end of the lecture.

The native archive and browser player use the same source questions and frame schedule. The published source address, chapters, and assessment seconds are in [the derived player configuration](timeline-derived.json). The package and input hashes are in [provenance.json](provenance.json). An MP4 edition includes WebVTT captions in the native package and browser player. A YouTube edition uses the caption tracks available through YouTube.

## Rebuild

Use the [H5P Hub archive](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo) with SHA-256 `998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723` and [H5P Core 1.28.0](https://github.com/h5p/h5p-php-library/archive/refs/tags/1.28.0.zip) with archive SHA-256 `86d64580b9385a2495f07650c12bd38392f94e89c85e3e6218f40a7b9399463c`. Install `@lumieducation/h5p-html-exporter@10.0.4` in its own npm directory.

From this Watch & Question directory, use the [measured timeline](source/timeline.json) and [authored questions](source/lesson.json). Set the other variables to the release VTT and the tool locations. Pass the verified YouTube ID with `--youtube-id` or an HTTPS media address with `--public-mp4`.

```powershell
python source/build_h5p.py --hub $hub --timeline source/timeline.json --lesson source/lesson.json --captions $vtt --staging $staging --output . --public-mp4 $mediaUrl --video-sha256 $mediaDigest
node source/export_html.cjs $lumi $core $staging .
```

The builder validates frames and dependencies, writes the native archive, and stages the same activity for Lumi. The browser export consists of `player.html`, `player-runtime.js`, `player-runtime.css`, and `player-bridge.js`. Serve those files together with [component notices](NOTICE.md).

## Verify the release

A local preview uses a separate output directory and `--preview` as the video choice. Run the same export command against the preview staging and output. Serve the final local MP4 through the probe's byte-range loopback server.

```powershell
node source/probe_browser.cjs $playwright $chrome $preview $localEvidence local $mp4 $lessonDirectory
node source/probe_browser.cjs $playwright $chrome . $publicEvidence $publicLessonUrl
```

The probe opens the real player on desktop and phone, uses the parent chapter control, crosses the timed predictions, checks feedback and review seeks, retries for score, and completes the Summary. It also verifies fullscreen return and starting the standalone export.
