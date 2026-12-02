# Kronig–Penney Watch & Question

The activity uses the SIF3008-hosted MP4 and the same measured timeline as the standalone lecture. The two questions pause at 20.667 s and 206.467 s during the lecture’s eight-second prediction holds. Each answer offers feedback and either a review seek or the worked explanation. The three-group Summary opens at the Python lab handoff at 249.567 s.

Serve `player.html`, `player-runtime.css`, `player-runtime.js` and `player-bridge.js` together in the lesson’s `h5p/` directory over HTTP or HTTPS. The browser player resolves the MP4 relative to the lesson. The native archive uses the public absolute URL. The selectable English captions match the archive’s WebVTT file, and the downloadable VTT shares the verified caption timeline.

The player receives `sif3008-kronig-penney-h5p-seek` messages with `seconds` and `play` from its same-origin parent window. The parent can listen for the `-ready`, `-size` and `-error` messages after validating the origin and source window.

## Rebuild

Use [the H5P Hub Interactive Video archive](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo) with SHA-256 `998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723`, [H5P Core 1.28.0](https://github.com/h5p/h5p-php-library/tree/1.28.0) and [Lumi HTML Exporter 10.0.4](https://www.npmjs.com/package/@lumieducation/h5p-html-exporter/v/10.0.4). Run the source scripts using the final timeline, verified WebVTT and authorized HTTPS MP4 URL.

```powershell
python build_h5p.py --hub $hubZip --timeline $finalTimeline --captions $captions --video-url $publicVideoUrl --output $release
python stage_package.py "$release/kronig-penney-interactive-video.h5p" $storage
node export_html.cjs $lumiInstall $h5pCore $storage "$release/player.html"
```

## Verify the local player

The browser test serves the exact final lecture at the course path on an isolated local byte-range server. It exercises the same native player assets as the course, including selectable captions, chapter seeks, both timed pauses, wrong-answer feedback and review, a correct retry, the Summary and fullscreen controls. Retain the report separately from any deployed playback check.

```powershell
node probe_browser.cjs $playwrightInstall $chromePath $release $finalTimeline $lectureMP4 $evidence
```

Append the exact integrated lesson URL to test the compiled or deployed page, its chapter controls and its standalone player. In this mode the test also compares the served MP4 SHA-256 with the verified local file.

```powershell
node probe_browser.cjs $playwrightInstall $chromePath $release $finalTimeline $lectureMP4 $evidence $lessonUrl
```
