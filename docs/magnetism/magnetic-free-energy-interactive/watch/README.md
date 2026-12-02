# Watch & Question

The video presents two prediction questions about undamped precession and the stability of the reverse direction. Each choice has feedback. The review buttons return to the relevant explanation, and the final three-statement Summary prepares learners for the Python lab. The independent practice question explores how a sudden field reversal changes Zeeman energy.

[Timed video activity](magnetic-free-energy-video.h5p) · [Transfer practice activity](magnetic-free-energy-practice.h5p) · [Browser practice](practice.html)

## Authoring and rebuild

The [measured timeline](source/timeline.json) supplies the frame bounds for chapters, both question pauses, review targets and reveals, the Summary, and captions. The [authored activity](source/lesson.json) adds feedback, the concept Summary, and the transfer question. The [derived configuration](timeline-derived.json) provides the runtime times and media source. The browser player resolves its same-origin media path from the current lesson address so the same export can run on the staged Pages site. The native video archive uses the absolute HTTPS address so the video can also load in a compatible LMS or authoring tool.

Use the pinned [H5P Hub archive](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo) with SHA-256 `998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723` and [H5P Core 1.28.0](https://github.com/h5p/h5p-php-library/archive/refs/tags/1.28.0.zip) with SHA-256 `86d64580b9385a2495f07650c12bd38392f94e89c85e3e6218f40a7b9399463c`. Use `@lumieducation/h5p-html-exporter@10.0.4` in a separate npm directory. Component notices and output hashes are in [NOTICE.md](NOTICE.md) and [provenance.json](provenance.json).

From this directory, assign the variables to the local inputs and the verified finished MP4. Keep staging directories outside the course checkout.

```powershell
$mediaUrl = 'https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/media/magnetic-free-energy-and-landau-lifshitz.mp4'
$mediaDigest = (Get-FileHash -Algorithm SHA256 -LiteralPath $finishedMp4).Hash.ToLowerInvariant()
python source/build_h5p.py --hub $hub --timeline source/timeline.json --lesson source/lesson.json --captions $vtt --staging $staging --output . --public-mp4 $mediaUrl --video-sha256 $mediaDigest
node source/export_html.cjs $lumi $core $staging .
Copy-Item -LiteralPath $srt -Destination captions.srt
```

The browser video uses `player.html`, `player-runtime.js`, `player-runtime.css`, and `player-bridge.js` together. The practice player is a single HTML export. The two `.h5p` packages include their content and runtime dependencies. The static browser activities keep scoring in the current browser session.

## Verify playback

Use a separate `--preview` build with its own staging and export directories to run the finished local MP4 through a byte-range server. Use the release build when checking the public URL.

```powershell
node source/probe_browser.cjs $playwright $chrome $preview $localEvidence local $finishedMp4 $lessonDirectory
node source/probe_browser.cjs $playwright $chrome . $publicEvidence $lessonUrl
```

The probe checks advancing playback, English captions, chapter seeking, timed pauses, feedback, review, retries, answer reveals, Summary continuation, and fullscreen return at desktop and phone sizes. It also checks the standalone player and both wrong choices in the independent practice.
