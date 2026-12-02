# Watch & Question

The H5P Interactive Video pauses at three predictions about the isolated-site limit, bandwidth and group velocity. Incorrect choices link to the relevant explanation. A three-part Summary opens near the lab invitation. The public MP4 is served by the course site.

The editable question feedback is in [build_h5p.py](source/build_h5p.py). The frame schedule, captions and public file are recorded in the [lecture configuration](../assets/lecture.json), [source timeline](../assets/timeline.json) and [package provenance](provenance.json). The native activity includes the captions and refers to the public MP4. The static browser export uses the same caption cues and MP4 relative to its own URL.

## Rebuild

Use the same final MP4, timeline and WebVTT files from the video production run.

1. Download the [Interactive Video Hub archive](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo). Its SHA-256 is `998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723`.
2. Extract [H5P Core 1.28.0](https://github.com/h5p/h5p-php-library/archive/refs/tags/1.28.0.zip). The source archive SHA-256 is `86d64580b9385a2495f07650c12bd38392f94e89c85e3e6218f40a7b9399463c`.
3. Install `@lumieducation/h5p-html-exporter@10.0.4` in an isolated npm directory.

Run these commands from the lesson directory using fresh staging storage.

```powershell
python h5p/source/build_h5p.py --hub interactive-video-hub.zip --timeline assets/timeline.json --captions assets/tight-binding-captions.vtt --video media/tight-binding-jett.mp4 --lesson .
python h5p/source/stage_package.py h5p/tight-binding-interactive-video.h5p staging
node h5p/source/export_html.cjs lumi-install h5p-core staging h5p/player.html
```

For browser QA, install `playwright-core` in an isolated npm directory and use a Chrome executable. Pass the lesson directory and an output directory for screenshots and machine-readable evidence. Use `local` for a loopback server at the repository path or the full HTTPS lesson URL for the published build.

```powershell
node h5p/source/probe_browser.cjs playwright-install "C:/Program Files/Google/Chrome/Application/chrome.exe" . evidence local
```

[Bundled component notices and licenses](NOTICE.md)
