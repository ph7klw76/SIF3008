# SIF3008 Condensed Matter Physics

Course notes, mathematical derivations, and simulations covering electronic structure, dielectric response, magnetism, and superconductivity.

## Start with band folding and the density of states

If you double a crystal’s unit cell, does an energy gap open? Use a tight-binding chain and square lattice to connect the real-space period to the Brillouin zone and the way electronic states are counted.

[Open the course site](https://ph7klw76.github.io/SIF3008/) · [Watch the lecture](https://youtu.be/LQZxZXpzkoc) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/python/lab/index.html?path=band-folding-lab.ipynb)

[Watch & Question](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/#watch) · [Model explorer](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/#explore) · [Download the notebook](docs/electronic-structure/band-folding-interactive/lab/band-folding-lab.ipynb)

### Learn and investigate

- Fold a wavevector into a smaller Brillouin zone and identify its new branch.
- Vary alternating hopping amplitudes and calculate the band gap at the zone edge.
- Compare full-zone and symmetry-path histograms and explain why their state weights differ.
- Check whether a change of unit-cell convention changes the density of states per primitive cell.

## Also explore the Drude and free-electron models

How does a metal respond when an electric field switches on, and why do only electrons near the Fermi surface contribute appreciably to its heat capacity?

[Open the course site](https://ph7klw76.github.io/SIF3008/) · [Watch the 4:38 lecture](https://youtu.be/tJbWcrcRUUA) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/drude-interactive/python/lab/index.html?path=drude-lab.ipynb)

[Interactive notes on GitHub](docs/electronic-structure/drude-interactive/) · [Download the notebook](docs/electronic-structure/drude-interactive/lab/drude-lab.ipynb) · [Pages build and deployment runs](https://github.com/ph7klw76/SIF3008/actions/workflows/pages.yml)

### Learn and investigate

- Use the Drude model to relate conductivity to carrier density and momentum relaxation time.
- Compare current after a field step with the amplitude and phase of an AC response.
- Predict how doubling electron density changes the Fermi radius, then check your reasoning in the timed video activity.
- Test the model with live sliders or run the Python notebook and explain where the free-electron picture breaks down.

## Course chapters

| Chapter | Topics |
| --- | --- |
| [1. Electronic structure and transport](docs/README.md#chapter-1-electronic-structure-and-transport) | Drude and Sommerfeld models, the Fermi surface, transport, and electronic bands |
| [2. Dielectrics and ferroelectrics](docs/README.md#chapter-2-dielectrics-and-ferroelectrics) | Polarization, dielectric loss, piezoelectricity, and ferroelectric hysteresis |
| [3. Magnetism and magnetic recording](docs/README.md#chapter-3-magnetism-and-magnetic-recording) | Exchange, molecular fields, thermal stability, and recording technologies |
| [4. Superconductivity](docs/README.md#chapter-4-superconductivity) | London equations, BCS theory, Ginzburg–Landau theory, and quantum locking |

The [course index](docs/README.md) includes all notes, [questions and answers](docs/README.md#questions-and-answers), and [learning resources](docs/README.md#learning-resources).

## Band-folding lesson source map

| Location | Purpose |
| --- | --- |
| [Band folding](docs/electronic-structure/band-folding.md) and [reciprocal-space notes](docs/electronic-structure/reciprocal-space-and-density-of-states.md) | Derivations and companion notes |
| [Interactive lesson](docs/electronic-structure/band-folding-interactive/index.html) | Watch & Question, model explorer, and practice |
| [Video and timing data](docs/electronic-structure/band-folding-interactive/assets/lecture.json) | Video edition, chapters, captions, and prediction cues |
| [Native H5P activity](docs/electronic-structure/band-folding-interactive/h5p/band-folding-interactive-video.h5p) and [rebuild source](docs/electronic-structure/band-folding-interactive/h5p/source/) | Interactive Video with timed questions and a Summary |
| [Browser model](docs/electronic-structure/band-folding-interactive/lab/band-folding-explorer.js) and [canonical Python model](docs/electronic-structure/band-folding-interactive/lab/band_folding_model.py) | Band dispersion, energy gaps, filling, and state counting |
| [Python lab](docs/electronic-structure/band-folding-interactive/lab/band-folding-lab.ipynb) | Numerical checks, plots, and a transfer exercise |
| [Lesson verification](docs/electronic-structure/band-folding-interactive/verification.json) | Uploaded edition, interactive playback, model parity, and notebook execution |
| [Pages workflow](.github/workflows/pages.yml) and [build guide](docs/pages-build.md) | Checks, browser-lab builds, and GitHub Pages deployment |

## Drude lesson source map

| Location | Purpose |
| --- | --- |
| [Lecture notes](docs/electronic-structure/drude-and-free-electron-models.md) | Drude transport, Fermi statistics, derivations and assumptions |
| [Interactive lesson](docs/electronic-structure/drude-interactive/index.html) | Chapter navigation, transcript, model explorer, and independent practice |
| [Video and timing data](docs/electronic-structure/drude-interactive/assets/lecture.json) | YouTube edition, chapters, captions, and question cues |
| [H5P activity and rebuild](docs/electronic-structure/drude-interactive/h5p/source/) | Native activity and same-page video player |
| [Python lab](docs/electronic-structure/drude-interactive/lab/drude-lab.ipynb) | Electron transport and Fermi-gas calculations |
| [Verification](docs/electronic-structure/drude-interactive/verification.json) | Playback, quiz, and model checks for this lecture edition |
| [Pages workflow](.github/workflows/pages.yml) | Check, publish, and verify the course site |

## Build and run

Pages builds the existing Jekyll notes, then adds the browser Python labs. The [Pages build guide](docs/pages-build.md) gives local preview commands and deployment checks. The first browser Python session downloads its kernel. Choose **Python (Pyodide)** if prompted and download any work you want to retain.

To run the original two-dimensional Laplace equation example from the repository root:

```bash
python -m pip install numpy scipy matplotlib
python examples/python/laplace_equation_2d.py
```

The [examples guide](examples/README.md) lists the other Python scripts, the Kronig–Penney notebook, and simulations embedded in the notes.

## License

This repository is available under the [MIT license](LICENSE). Bundled H5P and Lumi components retain their upstream licenses. [Band-folding notices](docs/electronic-structure/band-folding-interactive/h5p/NOTICE.md) · [Drude notices](docs/electronic-structure/drude-interactive/h5p/NOTICE.md) · [Earlier repository layout](https://github.com/ph7klw76/SIF3008/tree/eb24ce8f30d58a4c4fb6e3e89a4a21db4a7a3b5e)
