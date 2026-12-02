"""Create a standalone learner notebook from the canonical lecture functions."""

import argparse
import ast
import json
from pathlib import Path
from textwrap import dedent


FUNCTIONS = {
    "chain", "square", "folded", "dimerized", "periodic_grid", "density",
    "square_supercell_grid", "square_path", "rings", "square_torus",
}


def source_functions(path):
    source = path.read_text(encoding="utf-8")
    nodes = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
    if FUNCTIONS - nodes.keys():
        raise ValueError("The canonical model is missing functions used by the lab.")
    return "\n\n\n".join(ast.get_source_segment(source, node)
                          for name, node in nodes.items() if name in FUNCTIONS)


def cell(cell_type, identifier, source):
    block = {"cell_type": cell_type, "id": identifier, "metadata": {},
             "source": dedent(source).strip().splitlines(keepends=True)}
    if cell_type == "code":
        block.update(execution_count=None, outputs=[])
    return block


def md(identifier, source):
    return cell("markdown", identifier, source)


def code(identifier, source):
    return cell("code", identifier, source)


def build(model):
    return {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
            "language_info": {"name": "python", "file_extension": ".py", "mimetype": "text/x-python"},
            "course": {"id": "SIF3008", "title": "Band Folding and the Density of States",
                       "assessment_ids": ["predict-fold", "predict-transfer"]},
        },
        "cells": [
            md("introduction", r"""
                # SIF3008 · Band folding and the density of states

                Can a wider real-space cell change the spectrum? Predict what happens, then compare energy levels, a band path and a full-zone count. Finally, change the hopping itself.

                Use **Run All** or execute the cells in order. In JupyterLite, select **Python (Pyodide)** if prompted and wait for the kernel and NumPy to load. The first launch needs a network connection for the Python runtime and packages. Download the notebook to keep your edits. On desktop, open it in Jupyter with a Python kernel that has NumPy.

                These synthetic models assume periodic boundaries, one orbital per primitive site, one spin species, nearest-neighbor hopping and no interactions. Energies are divided by positive hopping $t$, and wavevector arguments are $ka$ (radians). [Course notes](https://github.com/ph7klw76/SIF3008/blob/main/docs/electronic-structure/band-folding.md)
            """),
            md("assumptions", r"""
                ## 1 · Set up the model

                The uniform chain has $E(k)/t=-2\cos(ka)$ with zero onsite energy. Alternating hopping has levels $E_\pm/t=\pm|t_1/t+(t_2/t)e^{2iqa}|$. The square model uses the shifted zero $E/t=4-2[\cos(k_xa)+\cos(k_ya)]$ and spans $0\le E/t\le 8$. A square $N\times N$ cell uses all $N^2$ reciprocal shifts of the same primitive dispersion.

                The model functions come from the same Python source used for the video figures.
            """),
            code("model", "import numpy as np\nfrom IPython.display import SVG, display\n\nPI = np.pi\n\n" +
                 source_functions(model)),
            code("parameters", """
                # Make a prediction before changing these values, then Run All again.
                CELL_FACTOR = 3  # 1, 2, or 3 sites per chosen square cell side
                BOND_CONTRAST = 0.30  # 0 <= δ <= 1; t1/t = 1 + δ, t2/t = 1 - δ
                FERMI_LEVEL = 4.0  # 0 <= E_F/t <= 8

                if CELL_FACTOR not in (1, 2, 3) or not isinstance(CELL_FACTOR, int):
                    raise ValueError("Choose an integer CELL_FACTOR between 1 and 3.")
                if not np.isfinite(BOND_CONTRAST) or not 0 <= BOND_CONTRAST <= 1:
                    raise ValueError("Choose BOND_CONTRAST between 0 and 1.")
                if not np.isfinite(FERMI_LEVEL) or not 0 <= FERMI_LEVEL <= 8:
                    raise ValueError("Choose FERMI_LEVEL between 0 and 8.")
            """),
            code("plotting", """
                from html import escape

                def line_plot(title, x_label, y_label, xticks, yticks, curves):
                    # Lightweight inline plots work in both desktop Jupyter and Pyodide.
                    W, H = 620, 280
                    L, R, T, B = 57, 592, 52, 224
                    x0, x1 = xticks[0][0], xticks[-1][0]
                    y0, y1 = yticks[0][0], yticks[-1][0]
                    x = lambda value: L + (value - x0) / (x1 - x0) * (R - L)
                    y = lambda value: B - (value - y0) / (y1 - y0) * (B - T)
                    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}" style="width:100%;max-width:{W}px">',
                           '<rect width="100%" height="100%" fill="#f6fbfb"/>',
                           '<g font-family="system-ui,sans-serif" fill="#16313b" font-size="13">',
                           f'<text x="{W / 2}" y="25" text-anchor="middle" font-size="17" font-weight="bold">{escape(title)}</text>',
                           f'<text x="{L}" y="43">{escape(y_label)}</text>']
                    for value, label in yticks:
                        svg += [f'<line x1="{L}" x2="{R}" y1="{y(value)}" y2="{y(value)}" stroke="#c0d2d6"/>',
                                f'<text x="{L - 6}" y="{y(value) + 4}" text-anchor="end">{escape(label)}</text>']
                    for value, label in xticks:
                        svg += [f'<line x1="{x(value)}" x2="{x(value)}" y1="{T}" y2="{B}" stroke="#c0d2d6"/>',
                                f'<text x="{x(value)}" y="{B + 18}" text-anchor="middle">{escape(label)}</text>']
                    svg.append(f'<text x="{(L + R) / 2}" y="{B + 42}" text-anchor="middle">{escape(x_label)}</text>')
                    for samples, color, dash in curves:
                        points = " ".join(f"{x(px):.2f},{y(py):.2f}" for px, py in samples)
                        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
                    display(SVG("".join(svg) + "</g></svg>"))

                def ticks(values):
                    return [(value, str(value).replace("-", "−")) for value in values]

                def stair_curve(levels, edges):
                    widths = np.repeat(edges, 2)[1:-1]
                    return zip(widths, np.repeat(levels, 2))
            """),
            md("predict-fold", r"""
                ## 2 · Where does the state go?

                **Lecture prediction: fold a wavevector.** If $ka/\pi=3/4$ and $A=2a$, which equivalent $qa/\pi$ belongs in $[-1/2,1/2)$? Predict the new label and decide whether the energy changes. Try $ka/\pi=1$ and $ka/\pi=-3/4$ as well, then account for the branch at each reduced label.
            """),
            code("track-one-state", """
                k = 0.75 * PI
                q = (k + PI / 2) % PI - PI / 2
                candidates = [chain(q), chain(q + PI)]
                branch = int(np.argmin(np.abs(np.array(candidates) - chain(k))))
                assert np.isclose(candidates[branch], chain(k), rtol=0, atol=1e-12)
                print(f"ka/π = {k / PI:.2f} → qa/π = {q / PI:.2f}; E/t = {chain(k):.6f}, branch {branch + 1}")
            """),
            md("gap-activity", r"""
                ## 3 · Open a physical gap

                Vary the contrast $\delta$ while keeping $t_1+t_2=2t$. Predict the gap for $\delta=0$, $0.2$ and $1$. The solid curves use your alternating hoppings. The dashed curves keep the bonds identical and only change the cell choice. The independent check builds a real-space periodic ring and compares its full eigenvalue list.
            """),
            code("gap-check", """
                t1, t2 = 1 + BOND_CONTRAST, 1 - BOND_CONTRAST
                zone_edge = dimerized(PI / 2, t1, t2)
                gap = zone_edge[1] - zone_edge[0]
                assert np.isclose(gap, 2 * abs(t1 - t2), rtol=0, atol=1e-12)
                sites = 32
                reduced_q = PI * np.fft.fftfreq(sites // 2)
                reference = rings(sites, t1, t2)
                model = np.sort(dimerized(reduced_q, t1, t2).ravel())
                ring_error = np.max(np.abs(reference - model))
                assert ring_error < 1e-10
                print(f"Measured chain gap Δ/t = {gap:.3f}; ring comparisons agree within {ring_error:.2e}t.")

                q = np.linspace(-PI / 2, PI / 2, 241)
                uniform = folded(q)
                alternate = dimerized(q, t1, t2)
                line_plot("Folded chain bands", "qa/π", "E/t", ticks([-0.5, 0, 0.5]), ticks([-2, -1, 0, 1, 2]),
                          [(zip(q / PI, band), "#127c72", "none") for band in alternate] +
                          [(zip(q / PI, band), "#8c4b00", "6 4") for band in uniform])
            """),
            md("predict-transfer", r"""
                ## 4 · Compare a path with a full-zone count

                **Lecture prediction: choose a $3\times3$ cell.** How many states occur at each reduced wavevector? What happens to the density of states per primitive site? Run with each $N=1,2,3$. The top figure uses the high-symmetry path through $\Gamma$, $X$, $M$, and $\Gamma$ in the chosen zone. Its branches may overlap.

                The second figure compares the full primitive-zone DOS (solid teal), the chosen-cell DOS (dashed amber), and a normalized path-only histogram (dotted purple). Count equal-area grid points from all branches and divide by the number of states and energy bin width. The path histogram weights a one-dimensional trajectory. Its peaks can differ because it has no area weight. The central finite-bin peak in the full-zone DOS represents the ideal saddle-point singularity at $E/t=4$.
            """),
            code("square-spectra", """
                n = CELL_FACTOR
                s, path_bands, vertex_s, _ = square_path(n)
                labels = list(zip(vertex_s, ("Γ", "X", "M", "Γ")))
                colors = ("#127c72", "#8c4b00", "#873b8a")
                curve_styles = ("none", "7 4", "2 4")
                line_plot(f"Square-lattice {n}×{n} cell · {len(path_bands)} branches", "", "E/t",
                          labels, ticks([0, 2, 4, 6, 8]),
                          [(zip(s, values), colors[i % 3], curve_styles[i // 3])
                           for i, values in enumerate(path_bands)])

                points = 180
                q = periodic_grid(-PI, PI, points)
                full = square(q[:, None], q[None, :])
                rebinned = square_supercell_grid(n, points)
                edges = np.linspace(0, 8, 130)
                dos_primitive = density(full.round(12), edges)
                dos_chosen = density(rebinned.round(12), edges)
                primitive_path = square_path(1)[1][0]
                dos_path = density(primitive_path.round(12), edges)
                assert np.isclose(dos_primitive @ np.diff(edges), 1, rtol=0, atol=1e-12)
                assert np.array_equal(dos_primitive, dos_chosen)
                print(f"Chosen cell {n}×{n}, {len(path_bands)} branches and area ratio 1/{n*n}.")
                print(f"Full DOS integral = {dos_primitive @ np.diff(edges):.6f}, max bin count difference = 0.")

                line_plot("Full-zone DOS and path-only histogram", "E/t", "DOS", ticks([0, 2, 4, 6, 8]),
                          ticks([0, 0.25, 0.5, 0.75, 1.0]),
                          [(stair_curve(counts, edges), color, dash) for counts, color, dash in
                           zip((dos_primitive, dos_chosen, dos_path), colors, curve_styles)])
            """),
            md("occupancy-activity", r"""
                ## 5 · Change filling and check the spectrum independently

                Set $E_F/t$ to 2, 4, and 6. Compare the occupied fractions at zero temperature. The finite grid gives half weight to a sample exactly at the target energy. In the continuum such boundary points have zero area. Explain why filling can change while the DOS of the same model stays fixed.

                As an independent check, diagonalize a $12\times12$ periodic real-space lattice and compare its levels with the dispersion at its discrete wavevectors. Then propose how you would tell whether an observed gap is consistent with simple folding.
            """),
            code("filling-and-torus", """
                energy = full.round(12)
                level = FERMI_LEVEL
                fraction = (np.count_nonzero(energy < level) + 0.5 * np.count_nonzero(energy == level)) / energy.size
                print(f"Occupied fraction at E_F/t = {level:.2f}: {fraction:.2%}")
                if level == 4:
                    assert fraction == 0.5

                side = 12
                q = 2 * PI * np.fft.fftfreq(side)
                dispersion = square(q[:, None], q[None, :])
                torus_error = np.max(np.abs(square_torus(side) - np.sort(dispersion.ravel())))
                assert torus_error < 1e-10
                print(f"Independent square-torus comparison agrees within {torus_error:.2e}t.")
                print("Lab checks passed.")
            """),
            md("interpretation", """
                ### Interpret your results

                A change from one to nine branches relabels existing states when every hopping stays fixed. The DOS invariance follows from assigning the same total weight to the full collection of states. Changing alternating hoppings changes the Hamiltonian and can open a physical gap. Filling sets which available states are occupied. Use the computations above to support each conclusion.
            """),
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical-model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    result = build(options.canonical_model)
    options.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
