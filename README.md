# SIF3008 Condensed Matter Physics

Course notes, mathematical derivations, and simulations covering electronic structure, dielectric response, magnetism, and superconductivity.

## Start with the Drude and free-electron models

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

Pages builds the existing Jekyll notes, then adds the browser Python lab. The [Pages build guide](docs/pages-build.md) gives local preview commands and deployment checks. The first browser Python session downloads its kernel. Choose **Python (Pyodide)** if prompted and download any work you want to retain.

To run the original two-dimensional Laplace equation example from the repository root:

```bash
python -m pip install numpy scipy matplotlib
python examples/python/laplace_equation_2d.py
```

The [examples guide](examples/README.md) lists the other Python scripts, the Kronig–Penney notebook, and simulations embedded in the notes.

## License

This repository is available under the [MIT license](LICENSE). The bundled H5P and Lumi components retain their [upstream licenses](docs/electronic-structure/drude-interactive/h5p/NOTICE.md). Earlier file paths are available in the [previous layout](https://github.com/ph7klw76/SIF3008/tree/eb24ce8f30d58a4c4fb6e3e89a4a21db4a7a3b5e).
