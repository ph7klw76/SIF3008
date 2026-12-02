"""Build a self-contained SIF3008 lab notebook from the validated macrospin module."""

import argparse
import json
from pathlib import Path
from textwrap import dedent


LAB = Path(__file__).resolve().parent
NOTEBOOK = LAB / "magnetic-free-energy-lab.ipynb"


def cell(kind, identifier, source):
    entry = {"cell_type": kind, "id": identifier, "metadata": {},
             "source": dedent(source).strip().splitlines(keepends=True)}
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
            "course": {"id": "SIF3008", "assessment_ids": ["fixed-angle", "metastability"]},
        },
        "cells": [
            cell("markdown", "overview", r"""
                # Magnetic free energy and Landau–Lifshitz dynamics

                A tilted magnet can precess while its energy stays constant. What changes once damping is present? Then ask whether a tiny tilt away from a torque-free direction grows or shrinks.

                You will compare a simulated trajectory with a closed form and estimate the curvature of an energy landscape from finite displacements. The examples use a fixed-length, single-domain macrospin, a static field, zero temperature and no strain. All parameters are synthetic.

                Select **Run → Run All Cells**. In the browser, choose **Python (Pyodide)** if prompted. First use requires a network connection to load the kernel. All calculations and plots use the Python standard library and Jupyter's inline display. To work in desktop Jupyter, select your Python kernel. Use **File → Download** to keep a copy.
            """),
            cell("markdown", "si-conventions", r"""
                ## One SI convention

                With $\mathbf{m}=\mathbf{M}/M_s$, define $\tau=\gamma_B B_0t$, $\mathbf{h}=\mu_0\mathbf{H}_{\mathrm{eff}}/B_0$ and $e=f/(M_s B_0)$. Here $\gamma_B>0$ is the Landau–Lifshitz precession coefficient in rad/(s·T). The dimensionless equation is

                $$\frac{d\mathbf{m}}{d\tau}=-\mathbf{m}\times\mathbf{h}-\alpha\,\mathbf{m}\times(\mathbf{m}\times\mathbf{h}),\qquad \mathbf{h}=-\nabla_{\mathbf{m}}e.$$

                Both terms are tangent to the unit sphere. For a static energy, $de/d\tau=-\alpha|\mathbf{m}\times\mathbf{h}|^2$. In the uniform axial-field example below, the field is the only energy contribution and $e=-m_z$. The next cell contains the same RK4 model used to generate the lecture examples.
            """),
            cell("code", "canonical-model", model),
            cell("markdown", "fixed-angle", r"""
                ## Prediction 1 · will the angle change?

                Begin at $\theta_0=60^\circ$ in a $0.10$ T field along $+z$. Predict how $m_z$ and the azimuth change with $\alpha=0$. Now predict which changes when $\alpha>0$. Change `DAMPING` to `0`, then `0.40`, and compare the final $m_z$ and the plotted time series. The solid curve is the chosen case. The dashed curve has zero damping.

                For this field, the azimuth advances at one radian per unit $\tau$, and $m_z(\tau)=\tanh[\operatorname{artanh}(m_z(0))+\alpha\tau]$ for a nonaxial start. Use this independent expression to check the numerical solution.
            """),
            cell("code", "learner-parameters", """
                DAMPING = 0.18
                FIELD_T = 0.05
                INITIAL_DEGREES = 60.0
            """),
            cell("code", "trajectory-check", """
                from math import radians

                theta_start = radians(INITIAL_DEGREES)
                m_start = (sin(theta_start), 0.0, cos(theta_start))
                undamped = trajectory(initial=m_start)
                chosen = trajectory(damping=DAMPING, initial=m_start)
                exact_error = max(hypot(*(a - b for a, b in zip(row["m"], exact_axial_field(row["tau"], DAMPING, m_start))))
                                  for row in chosen)
                length_error = max(abs(hypot(*row["m"]) - 1.0) for row in chosen)
                max_gain = max(b["energy"] - a["energy"] for a, b in zip(chosen, chosen[1:]))
                assert exact_error < 2e-7 and length_error < 2e-8 and max_gain < 1e-12
                assert max(abs(row["energy"] - undamped[0]["energy"]) for row in undamped) < 1e-12
                print(f"Damping {DAMPING:.2f} · m_z at τ = 12: {chosen[-1]['m'][2]:.6f}")
                print(f"Initial m_z: {m_start[2]:.6f} · energy change: {chosen[-1]['energy_j_m3'] - chosen[0]['energy_j_m3']:.1f} J/m³")
                print(f"Precession period: {2 * pi * FIELD_ONLY.ns_per_tau:.6f} ns · max trajectory error: {exact_error:.2e}")
                print("Axial trajectory, spin length and energy checks passed.")
            """),
            cell("code", "trajectory-plot", '''
                from html import escape

                class InlinePlot:
                    def __init__(self, title, x_label, x_ticks, y_ticks, series):
                        self.title = title
                        self.x_label = x_label
                        self.x_ticks, self.y_ticks = x_ticks, y_ticks
                        self.series = series

                    def _repr_svg_(self):
                        left, right, top, bottom = 75, 650, 56, 250
                        x_min, x_max = self.x_ticks[0], self.x_ticks[-1]
                        y_min, y_max = self.y_ticks[0], self.y_ticks[-1]

                        def x(value):
                            return left + (value - x_min) * (right - left) / (x_max - x_min)

                        def y(value):
                            return bottom - (value - y_min) * (bottom - top) / (y_max - y_min)

                        svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 690 330" role="img" '
                               f'aria-label="{escape(self.title, quote=True)} versus {escape(self.x_label, quote=True)}">',
                               '<rect width="690" height="330" fill="#f5f8fc"/>',
                               '<g font-family="system-ui, sans-serif" font-size="14" fill="#24364d">',
                               f'<text x="75" y="32" font-size="19" font-weight="bold">{escape(self.title)}</text>']
                        for tick in self.y_ticks:
                            yy = y(tick)
                            svg.extend([f'<path d="M{left} {yy}H{right}" stroke="#c9d3df"/>',
                                        f'<text x="{left - 11}" y="{yy + 5}" text-anchor="end">{tick:g}</text>'])
                        for tick in self.x_ticks:
                            xx = x(tick)
                            svg.extend([f'<path d="M{xx} {top}V{bottom}" stroke="#c9d3df"/>',
                                        f'<text x="{xx}" y="{bottom + 19}" text-anchor="middle">{tick:g}</text>'])
                        svg.append(f'<text x="{(left + right) / 2}" y="{bottom + 43}" text-anchor="middle">{escape(self.x_label)}</text>')
                        for index, (name, points, dashed) in enumerate(self.series):
                            color = ("#005a70", "#914100")[index]
                            dash = ' stroke-dasharray="7 4"' if dashed else ""
                            coordinates = " ".join(f"{x(a):.2f},{y(b):.2f}" for a, b in points)
                            legend_x = left + 270 * index
                            svg.extend([
                                f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>',
                                f'<path d="M{legend_x} 311h28" stroke="{color}" stroke-width="2.5"{dash}/>',
                                f'<text x="{legend_x + 36}" y="316">{escape(name)}</text>',
                            ])
                        return "".join(svg) + "</g></svg>"

                InlinePlot("Longitudinal component m_z", "Dimensionless time τ", (0, 3, 6, 9, 12),
                           (-1, -0.5, 0, 0.5, 1),
                           [(f"Damping {DAMPING:.2f}", [(row["tau"], row["m"][2]) for row in chosen], False),
                            ("Undamped", [(row["tau"], row["m"][2]) for row in undamped], True)])
            '''),
            cell("markdown", "trajectory-feedback", r"""
                **Check your reasoning.** With the field alone, precession preserves $m_z$ and the polar angle. Damping tilts the moment toward $+z$, so $m_z$ increases and energy decreases. The increasing azimuth still describes rotation around $+z$. The simulated moment retains unit length without an explicit normalization step.
            """),
            cell("markdown", "metastability", r"""
                ## Prediction 2 · which stationary direction is stable?

                Keep the axis and applied field along $+z$ and add $K=4.0\times10^4$ J/m³ of uniaxial anisotropy. Now $e(\theta)=k\sin^2\theta-h\cos\theta$ with $k=K/(M_s B_0)$ and $h=B/B_0$. Both axial states have zero torque. Use a small angular displacement to estimate the second derivative at the reverse state, $\theta=180^\circ$.

                Predict its sign for `FIELD_T = 0.05`, `0.10` and `0.125`. Run all cells again after each change. The plot covers applied fields from 0 to 0.15 T. Exactly at the threshold, the quadratic test is inconclusive. Use the leading fourth-order energy change to decide which way a tiny perturbation goes.
            """),
            cell("code", "landscape-check", """
                K = 4e4
                critical_field = 2.0 * K / FIELD_ONLY.saturation_a_m
                if not 0.0 <= FIELD_T <= 0.15:
                    raise ValueError("Choose FIELD_T between 0 and 0.15 T for this axial-field comparison.")

                def landscape(angle, system):
                    return energy_density((sin(angle), 0.0, cos(angle)), system)

                def axial_system(field):
                    return Macrospin(applied_h=(0.0, 0.0, field / FIELD_ONLY.reference_t), anisotropy_j_m3=K)

                def reverse_curvature(system, step=1e-3):
                    return (landscape(pi - step, system) + landscape(pi + step, system)
                            - 2 * landscape(pi, system)) / step**2

                selected = axial_system(FIELD_T)
                threshold = axial_system(critical_field)
                measured_curvature = reverse_curvature(selected)
                predicted_curvature = 2 * selected.anisotropy_k - selected.applied_h[2]
                assert abs(measured_curvature - predicted_curvature) < 1e-6
                assert reverse_curvature(axial_system(0.05)) > 0 and reverse_curvature(axial_system(0.125)) < 0
                tilt = 0.01
                fourth_order = (landscape(pi - tilt, threshold) - landscape(pi, threshold)) / tilt**4
                assert abs(fourth_order + threshold.anisotropy_k / 4) < 2e-5
                print(f"Field {FIELD_T:.3f} T · reverse curvature: {predicted_curvature:+.3f} · threshold: {critical_field:.3f} T")
                print(f"Threshold quartic coefficient: {fourth_order:+.5f}")
                print("Reverse-state curvature and threshold checks passed.")
            """),
            cell("code", "landscape-plot", """
                angles = range(0, 181, 2)
                InlinePlot("Normalized free energy e", "Angle to field (degrees)", (0, 45, 90, 135, 180),
                           (-1.5, -1, -0.5, 0, 0.5, 1, 1.5),
                           [(f"Selected {FIELD_T:.3f} T", [(angle, landscape(radians(angle), selected)) for angle in angles], False),
                            ("Threshold 0.100 T", [(angle, landscape(radians(angle), threshold)) for angle in angles], True)])
            """),
            cell("markdown", "landscape-feedback", r"""
                **Check your reasoning.** The reverse state is a local minimum at $0.05$ T and unstable at $0.125$ T. At $0.10$ T its curvature vanishes and the negative quartic term makes it unstable to a tilt. All three cases have exactly zero torque at $180^\circ$. The threshold is for axial coherent rotation in this uniform zero-temperature model. Domain nucleation and thermal switching are outside its scope.
            """),
            cell("markdown", "shape-transfer", r"""
                ## Transfer · does shape keep the reverse state stable?

                The lecture's anisotropy example omitted shape energy. Now compare a sphere, with $(N_x,N_y,N_z)=(1/3,1/3,1/3)$, against an oblate ellipsoid with $(0.20,0.20,0.60)$. Keep $K$ and the weak $+z$ field unchanged. In an ellipsoid, $f_d=\mu_0M_s^2 (N_xm_x^2+N_ym_y^2+N_zm_z^2)/2$. Predict what each shape does to the reverse-state stability before running the last cell. Try a prolate case with $N_z<N_x=N_y$. Explain the result by grouping the terms proportional to $\sin^2\theta$.
            """),
            cell("code", "transfer-check", """
                weak_field = 0.05 / FIELD_ONLY.reference_t
                sphere = Macrospin(applied_h=(0, 0, weak_field), anisotropy_j_m3=K, demag_factors=(1/3, 1/3, 1/3))
                oblate = Macrospin(applied_h=(0, 0, weak_field), anisotropy_j_m3=K, demag_factors=(0.20, 0.20, 0.60))
                sphere_curve, oblate_curve = reverse_curvature(sphere), reverse_curvature(oblate)
                assert abs(sphere_curve - reverse_curvature(axial_system(0.05))) < 1e-7
                assert sphere_curve > 0 and oblate_curve < 0
                print(f"Transfer curvature: sphere {sphere_curve:+.3f}, oblate ellipsoid {oblate_curve:+.3f}")
                print("All lab checks passed.")
            """),
            cell("markdown", "shape-feedback", r"""
                **Check your reasoning.** The sphere adds the same energy in every direction. With $N_x=N_y$ the shape contribution shifts $K$ by $\tfrac12\mu_0M_s^2(N_x-N_z)$. The oblate example lowers the effective axial anisotropy enough to destabilize the reverse state. A prolate ellipsoid increases the effective axial anisotropy when its long axis lies along the field.
            """),
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail when the notebook needs regeneration.")
    args = parser.parse_args()
    module_text = (LAB / "macrospin_model.py").read_text(encoding="utf-8")
    model, cli, _ = module_text.partition("\ndef main() -> int:")
    if not cli:
        raise ValueError("The canonical model no longer has the expected command-line entry point.")
    payload = json.dumps(notebook(model), ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not NOTEBOOK.is_file() or NOTEBOOK.read_text(encoding="utf-8") != payload:
            raise SystemExit("Notebook is stale. Run generate_lab.py.")
    else:
        NOTEBOOK.write_text(payload, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
