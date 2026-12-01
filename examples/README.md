# Simulations and Examples

The standalone examples generate their own inputs. Run the commands from the repository root. Matplotlib scripts open plot windows, and Dash examples run in a browser.

## Python scripts

| Example | What it does | Dependencies |
| --- | --- | --- |
| [P4 · Two-dimensional Laplace equation](python/laplace_equation_2d.py) | Solves for the potential on a square with Dirichlet boundary conditions | NumPy, SciPy, Matplotlib |
| [P5 · Driven quantum well](python/driven_quantum_well.py) | Tracks a wavefunction and state populations under a periodic drive | NumPy, SciPy, Matplotlib |
| [Epidemic simulation dashboard](python/epidemic_simulation_dashboard.py) | Visualizes an agent-based epidemic model | NumPy, Plotly, `dash<3` |

To run the plotting scripts, install NumPy, SciPy, and Matplotlib.

```bash
python -m pip install numpy scipy matplotlib
python examples/python/laplace_equation_2d.py
python examples/python/driven_quantum_well.py
```

For the epidemic dashboard, use Dash 2 because the script calls its server API.

```bash
python -m pip install numpy plotly "dash<3"
python examples/python/epidemic_simulation_dashboard.py
```

With the dashboard running, open [localhost port 8051](http://127.0.0.1:8051/) in a browser.

## Kronig–Penney notebook

The [Kronig–Penney notebook](notebooks/kronig-penney-model.ipynb) uses a Dash interface to explore how lattice geometry and potential strength affect the allowed energy bands. Open it in Jupyter or [Google Colab](https://colab.research.google.com/github/ph7klw76/SIF3008/blob/main/examples/notebooks/kronig-penney-model.ipynb), run the dependency cell, and then run the model cell. For a local session, stop the epidemic dashboard first if it is running on port 8051.

## Python within the notes

The notes contain both runnable demos and shorter code walkthroughs. Use the imports in each code block to identify its dependencies.

- Electronic structure demos include the [Fermi surface](../docs/electronic-structure/fermi-surface-visualization.md), [reciprocal space](../docs/electronic-structure/reciprocal-space-and-density-of-states.md), and [band folding](../docs/electronic-structure/band-folding.md).
- Dielectric and ferroelectric demos include [polarization](../docs/dielectrics-and-ferroelectrics/dielectric-polarization-viewer.md), [piezoelectricity](../docs/dielectrics-and-ferroelectrics/piezoelectric-effect-simulator.md), [hysteresis](../docs/dielectrics-and-ferroelectrics/ferroelectric-hysteresis.md), and [microwave heating](../docs/dielectrics-and-ferroelectrics/microwave-heating.md).
- The [Monte Carlo magnetism notes](../docs/magnetism/monte-carlo-magnetism.md) include spin-system simulations.
