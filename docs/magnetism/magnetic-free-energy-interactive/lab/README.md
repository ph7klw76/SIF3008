# Magnetic free energy Python lab

Run the [notebook](magnetic-free-energy-lab.ipynb) to compare the projected magnetization under different damping ratios, estimate the energy curvature at the reverse direction, and test how ellipsoid shape changes its stability. The first run uses a 60° initial tilt, a damping ratio of 0.18, and a 0.05 T field in the anisotropy exercise. The field-only dynamics use 0.10 T.

Start the published browser lab from the companion lesson. Choose **Python (Pyodide)** if prompted, then select **Run → Run All Cells**. The first launch retrieves the kernel over the network. The exercises use the standard library and inline Jupyter figures. Download the notebook to retain your changes.

## Build and verify

The notebook includes the canonical [macrospin model](macrospin_model.py) used for the lecture. The [parity fixture](model-parity.json) records numerical RK4 trajectories and energy landscape samples for browser-explorer checks.

From the repository root, install the pinned dependencies in `requirements-pages-lab.txt`, then run the following commands.

```sh
python -B docs/magnetism/magnetic-free-energy-interactive/lab/generate_lab.py --check
python -B docs/magnetism/magnetic-free-energy-interactive/lab/generate_parity.py --check
python scripts/build_magnetic_free_energy_lab.py --output-dir _pages/docs/magnetism/magnetic-free-energy-interactive/python
```

To verify every code cell in a desktop Jupyter kernel, install `nbclient` and `ipykernel` and run `python docs/magnetism/magnetic-free-energy-interactive/lab/check_notebook.py`. The script tests the default state, a higher damping ratio with a supercritical field, and the zero-damping threshold case.

The Playwright probe in [check_browser.cjs](check_browser.cjs) accepts the local preview directory containing `SIF3008/` or the exact web launch URL, followed by the output JSON path. It launches a clean Chromium context, runs every cell in actual Pyodide, checks both calculated curves, changes the damping ratio and applied field in the notebook, then reruns the experiment. It needs Playwright and Chromium, plus network access for the pinned Pyodide kernel. Set `MAGNETIC_PLAYWRIGHT` or `MAGNETIC_CHROMIUM` to use separately installed copies.
