# Kronig–Penney model

[Open the interactive lesson](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/) · [Watch & Question](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/#watch) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/python/lab/index.html?path=kronig-penney-interactive.ipynb)

Learn why a delta comb opens an energy gap. Solve the Bloch condition for two bands, track the first gap’s two edges as the barriers strengthen, and compare changes in lattice spacing at fixed dimensionless strength and fixed integrated strength.

- [Measured video timeline](assets/timeline.json) and [active course configuration](assets/lecture.json)
- [English captions](assets/kronig-penney-captions.vtt) and [native H5P package](h5p/kronig-penney-interactive-video.h5p)
- [Canonical Python model](lab/model.py), [browser solver](lab/model.mjs) and [editable notebook](lab/kronig-penney-interactive.ipynb)
- [Course notes](../kronig-penney-model.md) and [delta-comb derivation](../kronig-penney-delta-comb-derivation.md)

## Build and verify

The lecture uses one SIF3008-hosted MP4. The same measured timeline supplies the course chapter controls and H5P question positions. To stage a new verified edition, run these commands from the repository root with paths to the authoritative final timeline and its delivery directory.

```powershell
python scripts/build_kronig_penney_config.py --timeline $timeline --delivery $delivery
python scripts/generate_kronig_penney_notebook.py
python scripts/check_kronig_penney_model.py
```

The configuration script checks the published MP4, caption and thumbnail hashes against the delivery report and copies the timing source into `assets/timeline.json`. Rebuild the H5P archive and HTML player from that timeline and the authorized media URL. [H5P build instructions](h5p/source/README.md)

The existing Pages workflow builds the lesson, checks the JavaScript and Python band solvers, and builds the notebook at its JupyterLite route. The H5P scores run in the browser. The course page also provides the original `.h5p` package for import into an H5P host.
