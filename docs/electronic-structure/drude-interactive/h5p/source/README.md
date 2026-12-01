# Drude Interactive Video activity

The activity uses YouTube video `tJbWcrcRUUA`. The Fermi-radius prediction spans frames 4031–4271 of the 30 fps lecture, and the feedback review link seeks to frame 4271. The final Summary covers the dependence of conductivity on relaxation time and the dependence of Fermi radius on carrier density.

## Rebuild

1. Download the [H5P Hub Interactive Video package](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo). The tested archive SHA-256 is `998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723`.
2. Download and extract [H5P Core 1.28.0](https://github.com/h5p/h5p-php-library/archive/refs/tags/1.28.0.zip). The tested source archive SHA-256 is `86d64580b9385a2495f07650c12bd38392f94e89c85e3e6218f40a7b9399463c`.
3. Install `@lumieducation/h5p-html-exporter@10.0.4` into an isolated directory with npm. The published `../../assets/lecture.json` is the source for the video ID, chapter markers, and question timing.

```powershell
python build_h5p.py --hub interactive-video.zip --hub-sha256 998af2aea0a7ac342a601919b45e68c0e3afc9f828faf6a6d19831e166fc6723 --lecture ../../assets/lecture.json --output published
python stage_package.py published/drude-interactive-video.h5p staged
node export_html.cjs lumi-install h5p-core staged published/player.html
```

Serve the four browser files together under the lecture’s `h5p/` directory. The parent page sends `sif3008-drude-h5p-seek` with numeric `seconds` and a `play` boolean. The child announces `sif3008-drude-h5p-ready` and reports its height in a `sif3008-drude-h5p-size` message. Both pages use the same origin and check the source window.

The native download contains the 14 runtime libraries listed in `published/provenance.json`. The browser player and native package use the same generated `content.json`. [Third-party notices](../NOTICE.md)
