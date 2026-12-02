# Rebuild Watch & Question

The learner page, native H5P archive and static Lumi player use the [release configuration](../../assets/lecture.json). It records the video ID, timed predictions and chapter cues derived from the lecture’s 30 fps timeline. The caption link supplies the lecture’s English VTT. The embedded YouTube player uses the caption tracks exposed by YouTube.

## Build the native activity

Download the tested [H5P Hub archive](https://hub-api.h5p.org/v1/content-types/H5P.InteractiveVideo) and verify its SHA-256 against [provenance.json](../provenance.json). The builder checks the hash, compatible native libraries, and timing before writing the package. With a production timeline available, pass it with `--timeline` to cross-check the release configuration.

```sh
python build_h5p.py --hub interactive-video.zip --config ../../assets/lecture.json --output published
python stage_package.py published/band-folding-interactive-video.h5p native
node export_html.cjs /path/to/lumi-install /path/to/h5p-core-1.28.0 native published/player.html
```

Use Lumi H5P HTML Exporter 10.0.4 and H5P Core 1.28.0. Copy the source bridge beside the generated player. Keep [the upstream notices](../NOTICE.md) with the browser bundles and native package.
