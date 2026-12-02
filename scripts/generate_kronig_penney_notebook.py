"""Build the standalone Kronig–Penney lab from the canonical lecture model."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
from textwrap import dedent


LESSON = Path(__file__).resolve().parents[1] / "docs/electronic-structure/kronig-penney-interactive/lab"
CONSTANTS = {"PLANCK_J_S", "HBAR_J_S", "ELECTRON_MASS_KG", "JOULES_PER_EV", "DEFAULT_A_NM"}
FUNCTIONS = {"energy_scale_ev", "_check_strength", "discriminant", "_bisect", "_band_start_offset",
             "band_edges_x", "dispersion_x"}


def source_model(path):
    source = path.read_text(encoding="utf-8")
    constants, functions = {}, {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in CONSTANTS:
                constants[name] = ast.get_source_segment(source, node)
        if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS:
            functions[node.name] = ast.get_source_segment(source, node)
    if constants.keys() != CONSTANTS or functions.keys() != FUNCTIONS:
        raise ValueError("A function or constant required by the notebook is missing from the model.")
    imports = "from math import cos, isclose, isfinite, pi, sin, sqrt\nfrom IPython.display import SVG, display"
    return "\n\n\n".join([imports, "\n".join(constants.values()), *functions.values()])


def cell(kind, identifier, source):
    content = {"cell_type": kind, "id": identifier, "metadata": {},
               "source": dedent(source).strip().splitlines(keepends=True)}
    if kind == "code":
        content.update(execution_count=None, outputs=[])
    return content


def build(model):
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
            "language_info": {"name": "python", "file_extension": ".py", "mimetype": "text/x-python"},
            "course": {"id": "SIF3008", "title": "Kronig–Penney model", "assessment_ids": ["folding", "raise-p"],
                       "model_sha256": hashlib.sha256(model.read_bytes()).hexdigest()},
        },
        "cells": [
            cell("markdown", "introduction", r"""
                # Kronig–Penney model

                Use the control cell to investigate how a periodic delta potential opens a band gap. You will compare the folded free-electron spectrum with two strengths of the same potential, identify the edges of the first gap, and check how changing the lattice spacing depends on what you hold fixed.

                Use **Run → Run All Cells** or execute the cells in order. If asked for a kernel in JupyterLite, choose **Python (Pyodide)** and wait for it to start. The first launch needs a network connection. Download the notebook to keep your edits. On desktop, open the downloaded notebook in a Jupyter Python kernel.
            """),
            cell("markdown", "model-notes", r"""
                ## Model and units

                An electron moves in an infinite one-dimensional repulsive comb $V(z)=U\sum_n\delta(z-na)$. The electron has its free mass $m$, $U$ is the integrated barrier strength (energy × length), and the zero of energy is between barriers. The model neglects interactions. All plotted data are calculations for this idealized system.

                Write $x=a\sqrt{2mE}/\hbar$, $\theta=ka$, and $P=maU/\hbar^2$. Over one period the transfer matrix has unit determinant, with half trace $F(x)=\cos x+P\sin x/x$. Its $x=0$ value is $1+P$. Energies with $|F(x)|\leq 1$ admit a real Bloch phase. For a chosen phase, solve $F(x)=\cos\theta$ within each band and convert to eV with $E=[\hbar^2/(2ma^2)]x^2$.

                The functions in the next cell are extracted from the same canonical model as the lecture figures. [Course notes](https://github.com/ph7klw76/SIF3008/blob/main/docs/electronic-structure/kronig-penney-model.md)
            """),
            cell("code", "model", source_model(model)),
            cell("code", "parameters", """
                # Predict the effect of a change, then edit the values and Run All Cells.
                SPACING_NM = 0.50
                BARRIER_STRENGTH = 10.0  # dimensionless P, >= 0
                SPACING_FACTOR = 2.0    # ratio of the new spacing to the original spacing

                scale = energy_scale_ev(SPACING_NM)
                _check_strength(BARRIER_STRENGTH)
                if not isfinite(SPACING_FACTOR) or SPACING_FACTOR <= 0:
                    raise ValueError("Choose a finite, positive spacing factor.")
            """),
            cell("code", "plotting", """
                from html import escape

                def dispersion_plot(title, curves, energy_ticks):
                    # Samples use reduced phase ka/π. Only presentation is computed here.
                    width, height = 660, 315
                    left, right, top, bottom = 73, 632, 53, 246
                    y_max = energy_ticks[-1]
                    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
                           f'width="{width}" role="img" aria-label="{escape(title)}">',
                           '<rect width="100%" height="100%" rx="10" fill="#eef6f5"/>',
                           '<g fill="#122230" font-family="system-ui,sans-serif" font-size="15">',
                           f'<text x="{width / 2}" y="29" text-anchor="middle" font-size="20" font-weight="700">{escape(title)}</text>',
                           f'<text x="{left}" y="48">Energy (eV)</text>']

                    def x(value):
                        return left + (value + 1) * (right - left) / 2

                    def y(value):
                        return bottom - value * (bottom - top) / y_max

                    for value in energy_ticks:
                        svg.append(f'<path d="M {left} {y(value):.2f} H {right}" stroke="#b9cece"/>')
                        svg.append(f'<text x="{left - 8}" y="{y(value) + 5:.2f}" text-anchor="end">{value:.3g}</text>')
                    for value in (-1, 0, 1):
                        svg.append(f'<path d="M {x(value):.2f} {top} V {bottom}" stroke="#b9cece"/>')
                        svg.append(f'<text x="{x(value):.2f}" y="{bottom + 18}" text-anchor="middle">{value}</text>')
                    svg.append(f'<text x="{(left + right) / 2}" y="{bottom + 42}" text-anchor="middle">Bloch phase ka/π</text>')
                    for values, color, dash in curves:
                        points = " ".join(f"{x(phase):.2f},{y(energy):.2f}" for phase, energy in values)
                        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3" '
                                   f'stroke-dasharray="{dash}" stroke-linejoin="round"/>')
                    display(SVG("".join(svg) + "</g></svg>"))

                phases = [pi * i / 90 for i in range(-90, 91)]

                def branches(strength):
                    return [[(phase / pi, scale * dispersion_x(phase, strength, band)**2) for phase in phases]
                            for band in range(2)]

                def gap_edges_ev(spacing_nm, strength):
                    conversion = energy_scale_ev(spacing_nm)
                    return (conversion * band_edges_x(strength, 0)[1]**2,
                            conversion * band_edges_x(strength, 1)[0]**2)
            """),
            cell("markdown", "folding", r"""
                ## 1 · Folding a free spectrum

                **Lecture question `folding`.** If you relabel the free parabola using the first Brillouin zone, can that operation split the two branches at $ka=\pi$? Predict before running this cell. The independent comparison folds free energies $[\hbar^2/(2ma^2)](ka+2\pi j)^2$ by sorting over reciprocal-lattice shifts $j$. Inspect both zone edges in the plot.
            """),
            cell("code", "free-check", """
                free = branches(0)
                free_error = 0.0
                for i, phase in enumerate(phases):
                    folded = sorted(scale * (phase + 2 * pi * shift)**2 for shift in range(-2, 3))[:2]
                    free_error = max(free_error, *(abs(free[band][i][1] - folded[band]) for band in range(2)))
                assert free_error <= 1e-12 * scale
                free_gap = free[1][-1][1] - free[0][-1][1]
                assert free_gap == 0.0
                print(f"Folded free gap = {free_gap:.3f} eV. The two branches meet at ka = ±π.")
                y_max = max(value for branch in free for _, value in branch)
                dispersion_plot("Folded free-electron bands", [(band, "#08796d", "none") for band in free],
                                [y_max * i / 4 for i in range(5)])
            """),
            cell("markdown", "raise-p", r"""
                ## 2 · Moving the gap edges

                **Lecture question `raise-p`.** Keep $a$ fixed and compare $P=2$ with $P=10$. Which gap edge moves? Try $P=0$, $2$, $5$, and $10$ in the control cell. Compare the dashed $P=2$ curves with the solid curves for your $P$. Do the edges have the same energy at $ka=\pm\pi$?

                The standing wave at the lower edge has $x=\pi$ and vanishes at every spike. Substitution into the derivative jump gives zero, which pins the energy of that state at fixed $a$. The adjacent branch boundary must satisfy the same $F(x)=-1$ condition at a different $x$ when $P>0$.
            """),
            cell("code", "gap-check", """
                reference = branches(2)
                selected = branches(BARRIER_STRENGTH)
                lower, upper = gap_edges_ev(SPACING_NM, BARRIER_STRENGTH)
                baseline_lower, baseline_upper = gap_edges_ev(SPACING_NM, 2)
                gap = upper - lower
                assert isclose(lower, baseline_lower, rel_tol=1e-12)
                assert isclose(lower, scale * pi**2, rel_tol=1e-12)
                residual = max(abs(discriminant(sqrt(energy / scale), BARRIER_STRENGTH) - cos(phase))
                               for branch in selected for phase, (_, energy) in zip(phases, branch))
                assert residual < 1e-10
                print(f"P = 2 reference gap = {baseline_upper - baseline_lower:.3f} eV")
                print(f"P = {BARRIER_STRENGTH:g}: gap = {gap:.3f} eV (edges {lower:.3f} and {upper:.3f} eV)")
                print(f"Largest Bloch residual = {residual:.2e}")
                y_max = max(value for branch in reference + selected for _, value in branch)
                curves = [(band, "#9c520e", "7 5") for band in reference]
                curves += [(band, "#08796d", "none") for band in selected]
                dispersion_plot(f"P = {BARRIER_STRENGTH:g} (solid), P = 2 (dashed)", curves,
                                [y_max * i / 4 for i in range(5)])
            """),
            cell("markdown", "transfer", r"""
                ## 3 · Transfer: what do you hold fixed?

                Before running the next cell, predict the gap when $a$ is doubled with $P$ held fixed. Then predict what changes when the physical barrier area $U$ is held fixed instead. The first experiment holds the dimensionless spectrum fixed. In the second, use $P=maU/\hbar^2$ to find the new dimensionless strength. Compare the results and explain why changing the spacing at fixed $U$ is a different experiment.
            """),
            cell("code", "spacing-check", """
                new_a = SPACING_FACTOR * SPACING_NM
                new_P_at_fixed_U = SPACING_FACTOR * BARRIER_STRENGTH
                new_edges_fixed_P = gap_edges_ev(new_a, BARRIER_STRENGTH)
                new_edges_fixed_U = gap_edges_ev(new_a, new_P_at_fixed_U)
                fixed_P = new_edges_fixed_P[1] - new_edges_fixed_P[0]
                fixed_U = new_edges_fixed_U[1] - new_edges_fixed_U[0]
                assert isclose(fixed_P, gap / SPACING_FACTOR**2, rel_tol=1e-12, abs_tol=1e-12)
                print(f"Change a from {SPACING_NM:g} to {new_a:g} nm")
                print(f"Fixed P: new gap = {fixed_P:.3f} eV")
                print(f"Fixed U: P becomes {new_P_at_fixed_U:g}, new gap = {fixed_U:.3f} eV")
                print("Lab checks passed.")
            """),
            cell("markdown", "interpretation", r"""
                ## Explain your result

                Record the two edge energies for your parameters. Explain why the finite gap comes from the potential and why one edge stays fixed as $P$ varies at fixed $a$. Then compare the spacing experiments. At fixed $P$, $x$ at a band edge is unchanged, so every edge and the gap scale as $a^{-2}$. At fixed $U$, a change in $a$ also changes $P$ and moves one edge in dimensionless units. Your answer should specify which quantity you held fixed.
            """),
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=LESSON / "model.py")
    parser.add_argument("--output", type=Path, default=LESSON / "kronig-penney-interactive.ipynb")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(build(args.model), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
