"""Generate the self-contained notebook and the browser-model parity fixture."""

import argparse
import json
from math import pi
from pathlib import Path
from textwrap import dedent

from exchange_model import classical_pair_energy, hubbard_gap, magnon_energy, pair_levels


LAB = Path(__file__).resolve().parent


def cell(kind, identifier, source):
    entry = {
        "cell_type": kind,
        "id": identifier,
        "metadata": {},
        "source": dedent(source).strip().splitlines(keepends=True),
    }
    if kind == "code":
        entry.update(execution_count=None, outputs=[])
    return entry


def notebook(model):
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python (Pyodide)", "language": "python", "name": "python"},
            "language_info": {"name": "python", "file_extension": ".py"},
            "course": {"id": "SIF3008", "assessment_ids": ["bond-sign", "ring-mode", "triangle-transfer"]},
        },
        "cells": [
            cell("markdown", "overview", r"""
                # Exchange interaction · SIF3008 Python lab

                Which state has lower energy when an exchange coupling changes sign? Predict the answer, test it with a spin-½ dimer, then use the same convention to follow a spin wave through a ferromagnetic ring.

                You should be able to multiply matrices and recognize Pauli matrices and Bloch phases. Use **Run All** or run the cells in order. In the browser, select **Python (Pyodide)** if prompted. A network connection loads the kernel on first use. The cells use the Python standard library, with an inline plot displayed by Jupyter. Download the notebook to keep a copy of your work.

                [SIF3008 exchange-interaction chapter](https://github.com/ph7klw76/SIF3008/blob/main/docs/magnetism/exchange-interaction.md)
            """),
            cell("markdown", "conventions", r"""
                ## A single exchange bond

                We use $H=-J\,\mathbf{s}_1\cdot\mathbf{s}_2$ with dimensionless spin operators $\mathbf{s}=\mathbf{S}/\hbar$ and $J$ in meV. Each bond is counted once, so an ordered sum over both $(i,j)$ and $(j,i)$ would use half our $J$. The model assumes isotropic coupling, no applied field and no additional bond interactions. All numerical parameters in this lab are synthetic.

                With $\mathbf{s}_{\text{tot}}=\mathbf{s}_1+\mathbf{s}_2$, use $2\mathbf{s}_1\cdot\mathbf{s}_2=\mathbf{s}_{\text{tot}}^2-\mathbf{s}_1^2-\mathbf{s}_2^2$. The singlet ($s_{\text{tot}}=0$) has $E_S=3J/4$, and the three triplet states ($s_{\text{tot}}=1$) have $E_T=-J/4$. Their signed gap is $E_T-E_S=-J$.

                For two fixed, orthogonal spatial orbitals, let $D=\langle ab|V|ab\rangle$ and $K=\langle ab|V|ba\rangle$ be the direct and off-diagonal matrix elements of the Coulomb repulsion. Fermionic antisymmetry pairs the symmetric spatial combination with the singlet ($D+K$) and the antisymmetric spatial combination with the triplet ($D-K$). Under these assumptions $E_T-E_S=-2K$, so the equivalent single-bond exchange is $J=2K$. Orbital overlap changes the normalization, and virtual hopping can add a contribution of the opposite sign.
            """),
            cell("code", "canonical-model", model),
            cell("markdown", "bond-sign", r"""
                ## Predict which level is lower

                Run the next two cells with `J=6`, then `J=-6`, then `J=0`. Before each run, predict the ground-state degeneracy. Compare the $|\uparrow\downarrow\rangle$ state's energy expectation with the singlet energy. How does its energy spread show that it is a superposition of energy eigenstates when $J\ne0$?
            """),
            cell("code", "learner-parameters", """
                J = 6.0       # Dimer exchange in meV
                J_FM = 4.0    # Uniform ferromagnetic ring exchange in meV
                SPIN = 0.5    # Dimensionless spin quantum number per ring site
                SITES = 12    # Change to 11 when comparing odd and even rings
            """),
            cell("code", "pair-check", """
                from math import isclose, pi
                from cmath import exp

                def act(matrix, state):
                    return tuple(sum(element * coefficient for element, coefficient in zip(row, state))
                                 for row in matrix)

                def inner(left, right):
                    return sum(x.conjugate() * y for x, y in zip(left, right))

                def norm(state):
                    return sqrt(inner(state, state).real)

                E_singlet, E_triplet = pair_levels(J)
                inverse_sqrt_two = 1 / sqrt(2)
                basis = ((0, inverse_sqrt_two, -inverse_sqrt_two, 0),
                         (1, 0, 0, 0), (0, inverse_sqrt_two, inverse_sqrt_two, 0), (0, 0, 0, 1))
                H = pauli_bond_hamiltonian(J)
                for i, (state, energy) in enumerate(zip(basis, [E_singlet] + [E_triplet] * 3)):
                    for j, other_state in enumerate(basis):
                        assert abs(inner(state, other_state) - (i == j)) < 1e-12
                    residual = tuple(value - energy * component for value, component in zip(act(H, state), state))
                    assert norm(residual) < 1e-12 * max(abs(J), 1)

                opposite_product = (0, 1, 0, 0)
                H_product = act(H, opposite_product)
                expectation = inner(opposite_product, H_product).real
                spread = norm(tuple(val - expectation * x for val, x in zip(H_product, opposite_product)))
                print(f"Singlet {E_singlet:g} meV, triplet {E_triplet:g} meV, E_T − E_S = {E_triplet - E_singlet:g} meV")
                print(f"Opposite product: mean {expectation:g} meV, energy standard deviation {spread:g} meV")
                print("Pauli-operator checks passed.")
            """),
            cell("markdown", "ring-mode", r"""
                ## Follow a magnon around a periodic chain

                Now take $J_{\mathrm{FM}}>0$, one spin of length $S$ per site, a uniform lattice spacing $a$, periodic boundaries, and only nearest-neighbor exchange. Lower one spin relative to the fully polarized state. In the resulting one-magnon sector, each of the two adjacent bonds shifts the diagonal by $JS$. The two spin-flip terms let the deviation hop left or right with matrix element $-JS$. A Bloch state at phase $q=ka$ then gives

                $$\hbar\omega(q)=2JS(1-\cos q)=4JS\sin^2(q/2).$$

                Predict the $q=0$ and $q=\pi$ energies. Why does the $q=0$ mode cost zero energy? Is $q=\pi$ allowed on an 11-site ring? Change `SITES` and re-run the checks and plot before reading the feedback.
            """),
            cell("code", "ring-check", """
                ring = one_magnon_ring(SITES, J_FM, SPIN)
                phases = [2 * pi * j / SITES for j in range(SITES)]
                phases = [q if q <= pi else q - 2 * pi for q in phases]
                calculated = []
                errors = []
                residuals = []
                modes = [tuple(exp(1j * q * n) / sqrt(SITES) for n in range(SITES)) for q in phases]
                orthogonality_error = max(abs(inner(left, right) - (i == j))
                                          for i, left in enumerate(modes) for j, right in enumerate(modes))
                for q, mode in zip(phases, modes):
                    changed = act(ring, mode)
                    measured = inner(mode, changed)
                    calculated.append(measured.real)
                    errors.append(abs(measured - magnon_energy(J_FM, SPIN, q)))
                    residuals.append(norm(tuple(value - measured * component
                                                for value, component in zip(changed, mode))))
                tolerance = 1e-10 * max(J_FM * SPIN, 1)
                assert max(errors) < tolerance and max(residuals) < tolerance
                assert orthogonality_error < 1e-12
                print(f"Ring maximum {max(calculated):.5g} meV, continuous zone edge {magnon_energy(J_FM, SPIN, pi):.5g} meV")
                print(f"Maximum energy difference {max(errors):.2e} meV, residual {max(residuals):.2e} meV")
                print("Real-space ring check passed.")
            """),
            cell("code", "ring-plot", '''
                class DispersionPlot:
                    def _repr_svg_(self):
                        left, right, top, bottom = 64, 610, 50, 235
                        maximum = 4 * J_FM * SPIN or 1

                        def x(q):
                            return left + (q + pi) * (right - left) / (2 * pi)

                        def y(energy):
                            return bottom - energy * (bottom - top) / maximum

                        svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 295" role="img" '
                               'aria-label="Magnon energy curve and finite-ring modes versus phase ka">',
                               '<rect width="650" height="295" fill="#f6f8fc"/>',
                               '<g font-family="system-ui,sans-serif" font-size="13" fill="#213047">',
                               '<text x="64" y="28" font-size="16" font-weight="bold">Magnon energy (meV)</text>']
                        for i in range(5):
                            value = i * maximum / 4
                            yy = y(value)
                            svg.append(f'<path d="M{left} {yy}H{right}" stroke="#c7d0df"/>')
                            svg.append(f'<text x="{left - 8}" y="{yy + 4}" text-anchor="end">{value:.3g}</text>')
                        for q, label in ((-pi, "−π"), (-pi/2, "−π/2"), (0, "0"), (pi/2, "π/2"), (pi, "π")):
                            svg.append(f'<text x="{x(q)}" y="{bottom + 21}" text-anchor="middle">{label}</text>')
                        svg.append(f'<text x="{x(0)}" y="280" text-anchor="middle">Bloch phase ka (radians)</text>')
                        grid = [-pi + 2 * pi * i / 160 for i in range(161)]
                        points = ' '.join(f'{x(q):.2f},{y(magnon_energy(J_FM, SPIN, q)):.2f}' for q in grid)
                        svg.append(f'<polyline points="{points}" fill="none" stroke="#395baf" stroke-width="2"/>')
                        for q, energy in zip(phases, calculated):
                            svg.append(f'<circle cx="{x(q):.2f}" cy="{y(energy):.2f}" r="4" fill="#974304"/>')
                        return ''.join(svg) + '</g></svg>'

                    def __repr__(self):
                        return f"Magnon dispersion with {SITES} finite-ring modes (inline SVG in Jupyter)."

                DispersionPlot()
            '''),
            cell("markdown", "ring-feedback", r"""
                **Check your reasoning.** The singlet is lowest for negative $J$, the triplet is lowest for positive $J$, and all four dimer states are degenerate at $J=0$. The opposite product state has equal singlet and $m=0$ triplet weights. For the chain, the uniform $q=0$ mode is generated by lowering the total spin projection of the polarized ground state. Rotational symmetry gives both states the same energy. The zone-edge excitation costs $4JS$. Only an even ring admits $q=\pi$ because $q_j=2\pi j/N$ must satisfy periodicity.
            """),
            cell("markdown", "virtual-hopping", r"""
                ## Compare virtual hopping and direct Coulomb exchange

                In a half-filled two-site Hubbard model the repulsion $U>0$ penalizes double occupancy and $t$ hops between sites. The triplet has energy zero in the chosen reference. The singly occupied singlet couples to an even double-occupation state via $-2t$, giving $E_T-E_S=(\sqrt{U^2+16t^2}-U)/2>0$ for $t\ne0$. The large-$U$ approximation is $4t^2/U$. In our Heisenberg convention this corresponds to $J<0$, whereas the fixed-orbital direct Coulomb contribution gives $J=2K>0$ when $K>0$.

                Compare `t=10` and `t=60` meV with `U=400` meV. Predict how increasing $t/U$ affects the large-$U$ approximation. Try negative $t$ and zero $t$ and explain the gap in each case.
            """),
            cell("code", "hubbard-investigation", """
                t, U = 10.0, 400.0
                exact = hubbard_gap(t, U)
                leading_order = 4 * t**2 / U
                # The singlet block has det(H − EI) = E² − UE − 4t².
                assert isclose(exact * (U + exact), 4 * t**2, rel_tol=1e-12, abs_tol=1e-12)
                print(f"Exact gap {exact:.6g} meV, large-U gap {leading_order:.6g} meV")
                print(f"Leading-order excess {(leading_order - exact):.6g} meV")
            """),
            cell("markdown", "triangle-transfer", r"""
                ## Transfer task · three antiferromagnetic bonds

                Put three classical vectors of equal length on a triangle with $J=-6$ meV on every edge. Try the angles $(0,\pi,0)$ and $(0,2\pi/3,4\pi/3)$. Predict which has the lower total energy and whether any of these configurations makes all bonds antiparallel. Use `classical_pair_energy` with each bond's angle difference and sum the three values. Explain why a pair-level preference alone cannot determine lattice order. This classical exercise assumes planar vectors and carries no claim about the quantum triangle's spectrum.

                **Check your reasoning.** The collinear state has two favorable bonds and one unfavorable bond, giving $-|J|S^2$. At $120^\circ$ every bond contributes $-|J|S^2/2$ for a total of $-3|J|S^2/2$. The geometry prevents all three bonds from satisfying the isolated antiparallel preference. Real materials can also have inequivalent bonds and anisotropy, so a measurement of an ordering temperature alone cannot identify all microscopic exchange parameters.
            """),
        ],
    }


def parity_fixture():
    pair = []
    for J in (-12, -3.5, 0, 4, 12):
        singlet, triplet = pair_levels(J)
        pair.append({"J": J, "singlet": singlet, "triplet": triplet})
    return {
        "pair": pair,
        "classical": [
            {"J": J, "spin": spin, "theta": q, "energy": classical_pair_energy(J, spin, q)}
            for J, spin, q in [(-12, 0.5, 0), (-3.5, 1.5, pi), (0, 1, pi / 3),
                                (12, 0.5, pi / 2), (4, 2.5, pi / 5)]
        ],
        "magnon": [
            {"J": J, "spin": spin, "ka": q, "energy": magnon_energy(J, spin, q)}
            for J, spin, q in [(0, 0.5, pi), (4, 0.5, 0), (4, 0.5, 0.0001),
                                (4, 1.5, -pi / 3), (6.5, 2.5, pi / 2), (12, 2.5, pi)]
        ],
        "hubbard": [
            {"t": t, "U": U, "gap": hubbard_gap(t, U)}
            for t, U in [(-60, 400), (0, 400), (0.001, 1e6), (10, 400), (60, 400)]
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated outputs for drift.")
    args = parser.parse_args()
    model = (LAB / "exchange_model.py").read_text(encoding="utf-8")
    outputs = {"exchange-interaction-lab.ipynb": notebook(model), "model-parity.json": parity_fixture()}
    for name, payload in outputs.items():
        path = LAB / name
        generated = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != generated:
                raise SystemExit(f"{name} is stale. Run generate_lab.py.")
        else:
            path.write_text(generated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
