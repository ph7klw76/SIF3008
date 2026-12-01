# SIF3008 Condensed Matter Physics

Course notes, mathematical derivations, and simulations covering electronic structure, dielectric response, magnetism, and superconductivity.

## Course chapters

| Chapter | Topics |
| --- | --- |
| [1. Electronic structure and transport](docs/README.md#chapter-1-electronic-structure-and-transport) | Drude and Sommerfeld models, the Fermi surface, transport, and electronic bands |
| [2. Dielectrics and ferroelectrics](docs/README.md#chapter-2-dielectrics-and-ferroelectrics) | Polarization, dielectric loss, piezoelectricity, and ferroelectric hysteresis |
| [3. Magnetism and magnetic recording](docs/README.md#chapter-3-magnetism-and-magnetic-recording) | Exchange, molecular fields, thermal stability, and recording technologies |
| [4. Superconductivity](docs/README.md#chapter-4-superconductivity) | London equations, BCS theory, Ginzburg–Landau theory, and quantum locking |

The [course index](docs/README.md) includes all notes, [questions and answers](docs/README.md#questions-and-answers), and [learning resources](docs/README.md#learning-resources).

## Run an example

From the repository root, run the two-dimensional Laplace equation example to plot the potential on a square.

```bash
python -m pip install numpy scipy matplotlib
python examples/python/laplace_equation_2d.py
```

The [examples guide](examples/README.md) lists the other Python scripts, the Kronig–Penney notebook, and simulations embedded in the notes.

## License

This repository is available under the [MIT license](LICENSE). Earlier file paths are available in the [previous layout](https://github.com/ph7klw76/SIF3008/tree/eb24ce8f30d58a4c4fb6e3e89a4a21db4a7a3b5e).
