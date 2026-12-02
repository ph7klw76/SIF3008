"""Embed the canonical model in the self-contained tight-binding notebook."""

import json
from pathlib import Path
from textwrap import dedent


LAB = (Path(__file__).resolve().parents[1] / "docs" / "electronic-structure"
       / "tight-binding-interactive" / "lab")


def cell(kind, identifier, source):
    entry = {"cell_type": kind, "id": identifier, "metadata": {},
             "source": dedent(source).strip().splitlines(keepends=True)}
    if kind == "code":
        entry.update(execution_count=None, outputs=[])
    return entry


def notebook(model):
    return {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
            "language_info": {"name": "python", "file_extension": ".py"},
            "course": {"id": "SIF3008", "assessment_ids": ["flat-band", "double-hopping", "edge-velocity"]},
        },
        "cells": [
            cell("markdown", "overview", r"""
                # Tight binding · SIF3008 Python lab

                How does one localized level become a band? Predict what happens with the hopping set to zero. Then test the dispersion and compare it with the real-space Hamiltonian of a periodic chain.

                Use **Run All** or run the cells in order. Choose **Python (Pyodide)** if prompted. The first browser launch needs a network connection to load the runtime. After it starts, the notebook uses Python's standard library and the kernel's inline display. It also runs in desktop Jupyter. Download the notebook to keep your work.

                We use a synthetic one-dimensional chain with one orthonormal orbital per site, lattice spacing $a$, and a single spin species. Sites have the same on-site energy $\varepsilon$. The Hamiltonian is translationally invariant, with real hopping and periodic boundaries. Interactions, disorder, orbital overlap, and scattering are outside this model.

                [SIF3008 tight-binding lecture notes](https://github.com/ph7klw76/SIF3008/blob/main/docs/electronic-structure/tight-binding-model.md)
            """),
            cell("markdown", "conventions", r"""
                ## The Bloch phase and the hopping sign

                Let $q=ka$ and take the nearest-neighbor matrix element to be $-t$, where $t\ge0$. For a ring of $N$ sites, permitted phases are $q=2\pi j/N$ and normalized site coefficients are $c_n=e^{iqn}/\sqrt{N}$. Write the equation at site $n$ and divide by $c_n$ to obtain

                $$E=\varepsilon-t(e^{-iq}+e^{iq})=\varepsilon-2t\cos q.$$

                A signed matrix element $\beta$ gives the equivalent form $E=\varepsilon+2\beta\cos q$ with $\beta=-t$. The lesson uses eV for energy, ångströms for $a$, and m/s for group velocity. The code embeds the model used by the lecture plots.
            """),
            cell("code", "canonical-model", model),
            cell("markdown", "flat-band", r"""
                ## Predict and measure the band

                **Flat band.** Set `T=0`. What is the energy at every phase? What happens to group velocity? Restore `T=1` and compare the two endpoints with the on-site energy.

                **Double hopping.** Set `T=2` while holding `EPSILON` and `A` fixed. Predict the new bandwidth first. Then change only `EPSILON` and explain which observations shift. The on-site energy sets the band center and is independent of its width.

                **Edge velocity.** Compare $q=\pi/2$ and $q=\pi$. Which has the larger group speed? Use the slope in the plots and the relation $v=(a/\hbar)\,dE/dq$ to explain the result. Try doubling `A` and explain why this changes the speed while the plot against $q=ka$ retains its shape.
            """),
            cell("code", "learner-parameters", """
                T = 1.0        # Nearest-neighbor hopping magnitude, eV
                EPSILON = 0.0  # On-site energy, eV
                A = 1.0        # Lattice spacing, Å
                T2 = 0.0       # Second-neighbor term, eV. Keep zero until the transfer task.
                validate(T, EPSILON, A, T2)
            """),
            cell("code", "plotting", '''
                from html import escape


                class Plot:
                    def __init__(self, title, unit, values, color):
                        self.title = title
                        self.unit = unit
                        self.values = values
                        self.color = color

                    def _repr_svg_(self):
                        low, high = min(self.values), max(self.values)
                        padding = (high - low) * 0.12 or max(abs(low) * 0.12, 0.1)
                        low, high = low - padding, high + padding
                        left, right, top, bottom = 103, 595, 48, 193
                        x_positions = [left + i * (right-left) / (len(self.values)-1)
                                       for i in range(len(self.values))]

                        def y(value):
                            return bottom - (value - low) * (bottom - top) / (high - low)

                        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 248" role="img" aria-label="{escape(self.title)}">',
                               '<rect width="620" height="248" fill="#f5f9fc"/>',
                               '<g font-family="system-ui,sans-serif" font-size="15" fill="#213047">',
                               f'<text x="{left}" y="26" font-size="18" font-weight="bold">{escape(self.title)} ({escape(self.unit)})</text>']
                        for fraction in (0.0, 0.25, 0.5, 0.75, 1.0):
                            value = low + fraction * (high - low)
                            y_value = y(value)
                            svg.append(f'<line x1="{left}" x2="{right}" y1="{y_value:.2f}" y2="{y_value:.2f}" stroke="#c4d0db"/>')
                            svg.append(f'<text x="{left-9}" y="{y_value+5:.2f}" text-anchor="end">{value:.3g}</text>')
                        for i, label in enumerate(("−π", "−π/2", "0", "π/2", "π")):
                            x = left + i * (right-left) / 4
                            svg.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{top}" y2="{bottom}" stroke="#c4d0db"/>')
                            svg.append(f'<text x="{x:.2f}" y="{bottom+22}" text-anchor="middle">{label}</text>')
                        svg.append(f'<text x="{(left+right)/2}" y="{bottom+45}" text-anchor="middle">Bloch phase q = ka</text>')
                        points = " ".join(f"{x:.2f},{y(value):.2f}" for x, value in zip(x_positions, self.values))
                        svg.append(f'<polyline points="{points}" fill="none" stroke="{self.color}" stroke-width="3" stroke-linejoin="round"/>')
                        return "".join(svg) + "</g></svg>"
            '''),
            cell("code", "energy-curve", """
                phase = [-pi + i * pi / 120 for i in range(241)]
                energy = [dispersion(q, T, EPSILON, T2) for q in phase]
                width = max(energy) - min(energy)
                print(f"Grid bandwidth: {width:.4f} eV")
                if T2 == 0:
                    exact = summary(T, EPSILON, A)
                    assert abs(width - exact["bandwidth_ev"]) < 1e-12
                    print(f'E(0) = {exact["minimum_ev"]:.3f} eV, E(π) = {exact["maximum_ev"]:.3f} eV')
                Plot("Dispersion", "eV", energy, "#036d75")
            """),
            cell("code", "velocity-curve", """
                velocity = [group_velocity(q, T, A, T2) for q in phase]
                half = group_velocity(pi / 2, T, A, T2)
                print(f"v(π/2) = {half:.0f} m/s, v(π) = {group_velocity(pi, T, A, T2):.0f} m/s")
                Plot("Group velocity", "m/s", velocity, "#8f4d00")
            """),
            cell("markdown", "finite-ring", r"""
                ## Check against a real-space ring

                Build the matrix from real-space sites and the specified bond integrals. Compute its action on every allowed Bloch vector. The Rayleigh quotient $c^\dagger Hc$ gives a measured energy for each normalized vector. We also test the residual $\|(H-E)c\|$ and the orthonormality of the full set. Small residuals and a complete orthonormal basis show that these energies give the whole ring spectrum. The ring has discrete allowed phases, so its levels can miss some extrema of the infinite-chain curve.
            """),
            cell("code", "verify-ring", '''
                sites = 9
                matrix = periodic_hamiltonian(sites, T, EPSILON, T2)
                allowed = [2 * pi * j / sites for j in range(sites)]
                modes = [bloch_coefficients(q, sites) for q in allowed]


                def inner(vector, other):
                    return sum(x.conjugate() * y for x, y in zip(vector, other))


                maximum_energy_error = 0.0
                maximum_residual = 0.0
                for q, mode in zip(allowed, modes):
                    changed = [sum(entry * coefficient for entry, coefficient in zip(row, mode))
                               for row in matrix]
                    measured = inner(mode, changed)
                    expected = dispersion(q, T, EPSILON, T2)
                    maximum_energy_error = max(maximum_energy_error, abs(measured - expected))
                    residual = sqrt(sum(abs(new - measured * old)**2 for new, old in zip(changed, mode)))
                    maximum_residual = max(maximum_residual, residual)

                maximum_overlap_error = max(abs(inner(left, right) - (i == j))
                                            for i, left in enumerate(modes) for j, right in enumerate(modes))
                assert maximum_energy_error < 1e-10 and maximum_residual < 1e-10
                assert maximum_overlap_error < 1e-12
                print(f"Maximum ring energy difference: {maximum_energy_error:.2e} eV")
                print(f"Maximum eigenvector residual: {maximum_residual:.2e} eV")
                print(f"Maximum orthonormality error: {maximum_overlap_error:.2e}")
                print("Lab checks passed.")
            '''),
            cell("markdown", "transfer", r"""
                ## Transfer task · add a second-neighbor bond

                The matrix element at distance $2a$ is $-t_2$, so the additional energy term is $-2t_2\cos(2q)$. Use `T=1`, `EPSILON=0`, `A=1`, and compare `T2=0`, `T2=0.2`, and `T2=0.4`. Predict whether the top of the band stays at $q=\pi$. Use both plots to find and explain any interior turning points. Check that the direct matrix comparison still passes.

                **Check your reasoning.** Factor the slope as $dE/dq=2\sin q\,[t+4t_2\cos q]$. An interior stationary point is possible when $|t_2|>t/4$ for nonzero $t$. At $t_2=0.4$ eV and $t=1$ eV, the two maxima occur near $q=\pm2.25$ rad. The energy grid approximates those maxima, so changing its resolution can slightly change the reported bandwidth.

                A group velocity is the velocity of a wavepacket in this band. Predicting a material's conductivity also requires information about filling and scattering. Discuss which data you would need to distinguish a completely filled broad band from a partially filled band with the same hopping.
            """),
        ],
    }


if __name__ == "__main__":
    model = (LAB / "tight_binding_model.py").read_text(encoding="utf-8")
    output = LAB / "tight-binding-lab.ipynb"
    output.write_text(json.dumps(notebook(model), indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8", newline="\n")
