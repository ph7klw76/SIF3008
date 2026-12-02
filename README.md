# SIF3008 Condensed Matter Physics

Course notes, mathematical derivations, and simulations covering electronic structure, dielectric response, magnetism, and superconductivity.

## Start with tight binding

How does an atomic energy level become a band? Predict what happens when the hopping doubles, then test the prediction with a one-dimensional chain.

[Open the course site](https://ph7klw76.github.io/SIF3008/) · [Watch the lecture](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/media/tight-binding-jett.mp4) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/python/lab/index.html?path=tight-binding-lab.ipynb)

[Watch & Question](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/#watch) · [Model explorer](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/#explore) · [Download the notebook](docs/electronic-structure/tight-binding-interactive/lab/tight-binding-lab.ipynb)

The tight-binding lecture has English narration synthesized locally with ZONOS3-Mini Jett and selectable English captions.

### Learn and investigate

- Derive the cosine dispersion by combining the Bloch phases from the two neighboring sites.
- Predict the effect of hopping and on-site energy on the band width, energy and group velocity.
- Compare the analytic dispersion with the spectrum of a finite periodic Hamiltonian.
- Add second-neighbor hopping and find where the curvature at the zone center reverses.

## Explore the Kronig–Penney model

Why does a periodic array of barriers leave some electron energies forbidden? Derive the allowed-energy condition and predict which edge of the first gap moves as the barriers get stronger.

[Open the interactive lesson](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/) · [Watch & Question](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/#watch) · [Model explorer](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/#explore) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/python/lab/index.html?path=kronig-penney-interactive.ipynb)

[Lesson source](docs/electronic-structure/kronig-penney-interactive/index.html) · [Download the notebook](docs/electronic-structure/kronig-penney-interactive/lab/kronig-penney-interactive.ipynb)

## Also explore band folding and the density of states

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

## Explore exchange interaction

When the exchange coupling changes sign, which of two spin states has the lower energy? Predict the level ordering, then use the model and Python lab to test it.

[Open the interactive lesson](https://ph7klw76.github.io/SIF3008/docs/magnetism/exchange-interaction-interactive/) · [Watch & Question](https://ph7klw76.github.io/SIF3008/docs/magnetism/exchange-interaction-interactive/#watch) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/magnetism/exchange-interaction-interactive/python/lab/index.html?path=exchange-interaction-lab.ipynb)

[Interactive lesson source](docs/magnetism/exchange-interaction-interactive/index.html) · [Derivations](docs/magnetism/exchange-interaction-interactive/notes.html) · [Download the Python notebook](docs/magnetism/exchange-interaction-interactive/lab/exchange-interaction-lab.ipynb)

- Use the exchange Hamiltonian to predict the singlet and triplet energies and degeneracies.
- Explain how a product state with opposite spin projections combines the singlet and one triplet state.
- Relate the two-spin result to a spin chain and explain the model’s limits for a solid.

## Explore magnetic free energy

Why does a tilted magnet precess, and what changes when damping is turned on? Use a single-domain model to connect the energy slope to motion and test when a reverse magnetization loses stability.

[Open the interactive lesson](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/) · [Watch & Question](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/#watch) · [Model explorer](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/#explore) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/python/lab/index.html?path=magnetic-free-energy-lab.ipynb)

[Lesson source](docs/magnetism/magnetic-free-energy-interactive/index.html) · [Derivations](docs/magnetism/magnetic-free-energy-interactive/physics-notes.html) · [Download the notebook](docs/magnetism/magnetic-free-energy-interactive/lab/magnetic-free-energy-lab.ipynb)

- Derive the effective field from the free energy and identify the condition for a stationary direction.
- Compare the orbit and the energy trace with and without damping.
- Locate the reverse-direction stability threshold and explain the model’s assumptions.

## Course chapters

| Chapter | Topics |
| --- | --- |
| [1. Electronic structure and transport](docs/README.md#chapter-1-electronic-structure-and-transport) | Drude and Sommerfeld models, the Fermi surface, transport, and electronic bands |
| [2. Dielectrics and ferroelectrics](docs/README.md#chapter-2-dielectrics-and-ferroelectrics) | Polarization, dielectric loss, piezoelectricity, and ferroelectric hysteresis |
| [3. Magnetism and magnetic recording](docs/README.md#chapter-3-magnetism-and-magnetic-recording) | Exchange, molecular fields, thermal stability, and recording technologies |
| [4. Superconductivity](docs/README.md#chapter-4-superconductivity) | London equations, BCS theory, Ginzburg–Landau theory, and quantum locking |

The [course index](docs/README.md) includes all notes, [questions and answers](docs/README.md#questions-and-answers), and [learning resources](docs/README.md#learning-resources).

## Tight-binding lesson source map

| Location | Purpose |
| --- | --- |
| [Lecture notes](docs/electronic-structure/tight-binding-model.md) | Localized orbitals, hopping integrals and the Bloch derivation |
| [Interactive lesson](docs/electronic-structure/tight-binding-interactive/index.html) | Watch & Question, model explorer and practice |
| [Model](docs/electronic-structure/tight-binding-interactive/lab/tight_binding_model.py) | Canonical chain Hamiltonian and dispersion |
| [Lecture configuration](docs/electronic-structure/tight-binding-interactive/assets/lecture.json) and [timeline](docs/electronic-structure/tight-binding-interactive/assets/timeline.json) | Video, chapters, captions and question timing |
| [Native H5P activity](docs/electronic-structure/tight-binding-interactive/h5p/tight-binding-interactive-video.h5p) | Timed questions and a Summary |
| [Jupyter notebook](docs/electronic-structure/tight-binding-interactive/lab/tight-binding-lab.ipynb) | Finite-ring calculation, plots and a transfer problem |
| [Video verification](docs/electronic-structure/tight-binding-interactive/assets/video-verification.json) | Frame count, chapter and caption checks, and video hashes |
| [Pages workflow](.github/workflows/pages.yml) and [deployment runs](https://github.com/ph7klw76/SIF3008/actions/workflows/pages.yml) | Site builds, browser-lab packaging and live asset checks |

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

## Exchange-interaction lesson source map

| Location | Purpose |
| --- | --- |
| [Exchange notes](docs/magnetism/exchange-interaction.md) | Two-electron exchange, Heisenberg coupling, and magnetic materials |
| [Interactive lesson](docs/magnetism/exchange-interaction-interactive/index.html) | Predictions, model explorer, practice feedback, and lab launch |
| [Watch & Question activity](docs/magnetism/exchange-interaction-interactive/watch/) | Native H5P package, HTML player, caption track, and chapter and question timings |
| [Companion derivations](docs/magnetism/exchange-interaction-interactive/notes.html) | Exchange integrals, sign conventions, ordering estimates, spin waves, and domain walls |
| [Canonical Python model](docs/magnetism/exchange-interaction-interactive/lab/exchange_model.py) and [notebook](docs/magnetism/exchange-interaction-interactive/lab/exchange-interaction-lab.ipynb) | Spin spectra, spin waves, and independent numerical checks |
| [Build the browser lab](scripts/build_exchange_interaction_lab.py) and [check Pages output](scripts/check_exchange_interaction_pages.py) | JupyterLite packaging and route verification |

## Magnetic-free-energy lesson source map

| Location | Purpose |
| --- | --- |
| [Course notes](docs/magnetism/magnetic-free-energy-and-landau-lifshitz.md) and [derivation](docs/magnetism/magnetic-free-energy-interactive/physics-notes.html) | Free-energy terms, dynamics, and stability |
| [Watch & Question source](docs/magnetism/magnetic-free-energy-interactive/watch/source/) and [native video activity](docs/magnetism/magnetic-free-energy-interactive/watch/magnetic-free-energy-video.h5p) | Timing, timed questions, feedback, review seeks and summary |
| [Canonical model](docs/magnetism/magnetic-free-energy-interactive/lab/macrospin_model.py), [browser explorer](docs/magnetism/magnetic-free-energy-interactive/assets/model.js) and [video verification](docs/magnetism/magnetic-free-energy-interactive/assets/video-verification.json) | Synthetic macrospin calculations and rendered media evidence |
| [Notebook](docs/magnetism/magnetic-free-energy-interactive/lab/magnetic-free-energy-lab.ipynb) and [lab builder](scripts/build_magnetic_free_energy_lab.py) | Desktop and browser exercises on energy decay and metastability |
| [Pages build guide](docs/pages-build.md) and [verification script](scripts/check_magnetic_free_energy_pages.py) | Build instructions, routing and publication checks |

## Build and run

Pages builds the existing Jekyll notes, then adds the browser Python labs. The [Pages build guide](docs/pages-build.md) gives local preview commands and deployment checks. The first browser Python session downloads its kernel. Choose **Python (Pyodide)** if prompted and download any work you want to retain.

To run the original two-dimensional Laplace equation example from the repository root:

```bash
python -m pip install numpy scipy matplotlib
python examples/python/laplace_equation_2d.py
```

The [examples guide](examples/README.md) lists the other Python scripts, the Kronig–Penney notebook, and simulations embedded in the notes.

## License

This repository is available under the [MIT license](LICENSE). Bundled H5P and Lumi components retain their upstream licenses. [Tight-binding notices](docs/electronic-structure/tight-binding-interactive/h5p/NOTICE.md) · [Band-folding notices](docs/electronic-structure/band-folding-interactive/h5p/NOTICE.md) · [Drude notices](docs/electronic-structure/drude-interactive/h5p/NOTICE.md) · [Earlier repository layout](https://github.com/ph7klw76/SIF3008/tree/eb24ce8f30d58a4c4fb6e3e89a4a21db4a7a3b5e)
