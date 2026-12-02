"""Synthetic, deterministic single-domain Landau–Lifshitz model.

Use a unit magnetization m = M/M_s and a positive reference field B0 in T.
The units are tau = gamma_B B0 t, h = mu0 H_eff/B0 and e = f/(M_s B0).
Here gamma_B is the positive *Landau–Lifshitz* precession coefficient in
rad/(s T).  The dimensionless damping argument is the ratio of the LL damping
and precession coefficients. In the equivalent Gilbert equation this ratio is
alpha_G, but the LL precession coefficient is gamma_G/(1 + alpha_G**2).

The energy contains applied-field, uniaxial and optional uniform-ellipsoid
magnetostatic terms. Exchange vanishes for uniform m. Strain, temperature,
spatially nonuniform states and applied fields that vary in time are outside
this model. The inputs and plots are synthetic rather than material data.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from math import atan2, atanh, ceil, cos, hypot, isclose, isfinite, pi, sin, sqrt, tanh
from pathlib import Path
from typing import NamedTuple, Sequence, TypedDict
import argparse
import json
import platform


Vector = tuple[float, float, float]
MU0 = 4.0 * pi * 1e-7  # Nominal classroom value, N/A².
INITIAL: Vector = (sqrt(3.0) / 2.0, 0.0, 0.5)


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _cross(a: Sequence[float], b: Sequence[float]) -> Vector:
    ax, ay, az = a
    bx, by, bz = b
    return ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx


def _shift(a: Sequence[float], b: Sequence[float], scale: float) -> Vector:
    ax, ay, az = a
    bx, by, bz = b
    return ax + scale * bx, ay + scale * by, az + scale * bz


def _check_vector(vector: Sequence[float]) -> None:
    if len(vector) != 3 or not all(map(isfinite, vector)):
        raise ValueError("Expected a finite three-component vector.")


def _check_unit_vector(vector: Sequence[float]) -> None:
    _check_vector(vector)
    if not isclose(hypot(*vector), 1.0, rel_tol=0.0, abs_tol=1e-11):
        raise ValueError("Expected a unit vector.")


@dataclass(frozen=True)
class Macrospin:
    """Static parameters. The demagnetization factors are along x, y and z."""

    applied_h: Vector = (0.0, 0.0, 1.0)
    anisotropy_j_m3: float = 0.0
    easy_axis: Vector = (0.0, 0.0, 1.0)
    demag_factors: Vector | None = None
    saturation_a_m: float = 8e5
    reference_t: float = 0.1
    gamma_b_rad_s_t: float = 1.76085963e11

    def __post_init__(self) -> None:
        _check_vector(self.applied_h)
        _check_unit_vector(self.easy_axis)
        scales = (self.saturation_a_m, self.reference_t, self.gamma_b_rad_s_t)
        if any(not isfinite(value) or value <= 0.0 for value in scales):
            raise ValueError("M_s, B0 and gamma_B must be finite and positive.")
        if not isfinite(self.anisotropy_j_m3):
            raise ValueError("The anisotropy constant must be finite.")
        if self.demag_factors is not None:
            _check_vector(self.demag_factors)
            if min(self.demag_factors) < 0.0 or not isclose(sum(self.demag_factors), 1.0):
                raise ValueError("Ellipsoid demagnetization factors must be nonnegative and sum to 1.")

    @property
    def energy_scale_j_m3(self) -> float:
        return self.saturation_a_m * self.reference_t

    @property
    def anisotropy_k(self) -> float:
        return self.anisotropy_j_m3 / self.energy_scale_j_m3

    @property
    def demag_coefficients(self) -> Vector:
        nx, ny, nz = self.demag_factors or (0.0, 0.0, 0.0)
        scale = MU0 * self.saturation_a_m / self.reference_t
        return scale * nx, scale * ny, scale * nz

    @property
    def ns_per_tau(self) -> float:
        return 1e9 / (self.gamma_b_rad_s_t * self.reference_t)


FIELD_ONLY = Macrospin()
UNIAXIAL = Macrospin(applied_h=(0.0, 0.0, 0.0), anisotropy_j_m3=4e4)
SUBCRITICAL = Macrospin(applied_h=(0.0, 0.0, 0.5), anisotropy_j_m3=4e4)
SUPERCRITICAL = Macrospin(applied_h=(0.0, 0.0, 1.25), anisotropy_j_m3=4e4)


def energy_density(m: Sequence[float], system: Macrospin = FIELD_ONLY) -> float:
    """Dimensionless e = f/(M_s B0), with a smooth extension off the sphere."""
    mx, my, mz = m
    dx, dy, dz = system.demag_coefficients
    return (
        -_dot(system.applied_h, m)
        + system.anisotropy_k * (1.0 - _dot(system.easy_axis, m)**2)
        + 0.5 * (dx * mx**2 + dy * my**2 + dz * mz**2)
    )


def effective_field(m: Sequence[float], system: Macrospin = FIELD_ONLY) -> Vector:
    """Dimensionless h = mu0 H_eff/B0 = -∇_m e."""
    mx, my, mz = m
    dx, dy, dz = system.demag_coefficients
    hx, hy, hz = _shift(system.applied_h, system.easy_axis,
                        2.0 * system.anisotropy_k * _dot(system.easy_axis, m))
    return hx - dx * mx, hy - dy * my, hz - dz * mz


def _rate(m: Vector, system: Macrospin, damping: float) -> Vector:
    h = effective_field(m, system)
    torque = _cross(h, m)
    return _shift(torque, _cross(m, torque), damping)


def _rk4(m: Vector, step: float, system: Macrospin, damping: float) -> Vector:
    k1 = _rate(m, system, damping)
    k2 = _rate(_shift(m, k1, step / 2.0), system, damping)
    k3 = _rate(_shift(m, k2, step / 2.0), system, damping)
    k4 = _rate(_shift(m, k3, step), system, damping)
    averaged = tuple((a + 2.0 * b + 2.0 * c + d) / 6.0 for a, b, c, d in zip(k1, k2, k3, k4))
    return _shift(m, averaged, step)


class Sample(TypedDict):
    tau: float
    time_ns: float
    m: Vector
    h: Vector
    energy: float
    energy_j_m3: float


def trajectory(
    system: Macrospin = FIELD_ONLY,
    damping: float = 0.0,
    duration: float = 12.0,
    samples: int = 601,
    initial: Vector = INITIAL,
    *,
    max_step: float = 0.025,
) -> list[Sample]:
    """Integrate the LL equation by RK4, with no projection of |m| after steps."""
    _check_unit_vector(initial)
    if min(damping, duration) < 0.0 or not all(map(isfinite, (damping, duration))):
        raise ValueError("Damping and duration must be finite and nonnegative.")
    if type(samples) is not int or samples < 2 or max_step <= 0.0 or not isfinite(max_step):
        raise ValueError("At least two samples and a finite positive maximum step are required.")

    sample_interval = duration / (samples - 1)
    field_bound = hypot(*system.applied_h) + 2.0 * abs(system.anisotropy_k) + max(system.demag_coefficients)
    if field_bound > 0.0:
        max_step = min(max_step, 0.25 / (field_bound * (1.0 + damping)))
    subdivisions = max(ceil(sample_interval / max_step), 1)
    step = sample_interval / subdivisions

    result: list[Sample] = []
    m = initial
    for index in range(samples):
        tau = index * sample_interval
        energy = energy_density(m, system)
        result.append({
            "tau": tau,
            "time_ns": tau * system.ns_per_tau,
            "m": m,
            "h": effective_field(m, system),
            "energy": energy,
            "energy_j_m3": energy * system.energy_scale_j_m3,
        })
        if index < samples - 1:
            for _ in range(subdivisions):
                m = _rk4(m, step, system, damping)
    return result


def exact_axial_field(tau: float, damping: float, initial: Vector = INITIAL, h_z: float = 1.0) -> Vector:
    """Closed form for a constant h = h_z zhat and no other energy terms."""
    _check_unit_vector(initial)
    mx, my, mz = initial
    if abs(mz) == 1.0:
        return initial
    phase = atan2(my, mx) + h_z * tau
    z = tanh(atanh(mz) + damping * h_z * tau)
    radius = sqrt((1.0 - z) * (1.0 + z))
    return radius * cos(phase), radius * sin(phase), z


class Check(NamedTuple):
    name: str
    value: float
    limit: float


def validate() -> dict:
    """Evaluate differential, analytic and step-refinement checks."""
    checks: list[Check] = []
    cases = (0.0, 0.18, 1.0)
    for damping in cases:
        states = trajectory(damping=damping)
        vector_error = max(
            hypot(*_shift(row["m"], exact_axial_field(row["tau"], damping), -1.0))
            for row in states
        )
        norm_error = max(abs(hypot(*row["m"]) - 1.0) for row in states)
        checks.append(Check(f"axial-field exact trajectory vector error (LL ratio {damping})", vector_error, 2e-7))
        checks.append(Check(f"unprojected spin norm error (LL ratio {damping})", norm_error, 2e-8))

    undamped = trajectory()
    checks.append(Check("undamped energy drift", max(abs(row["energy"] + 0.5) for row in undamped), 1e-12))
    zero_torque = trajectory(initial=(0.0, 0.0, -1.0), damping=0.18)
    checks.append(Check("exact antiparallel fixed point", hypot(*_shift(zero_torque[-1]["m"], (0, 0, -1), -1)), 0.0))

    mixed = Macrospin(applied_h=(0.3, -0.8, 0.4), anisotropy_j_m3=2.7e4,
                      easy_axis=(0.6, 0.0, 0.8), demag_factors=(0.13, 0.32, 0.55))
    m = (0.48, 0.64, 0.6)
    basis = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    eps = 1e-5
    finite_gradient = tuple(
        (energy_density(_shift(m, axis, eps), mixed) - energy_density(_shift(m, axis, -eps), mixed)) / (2.0 * eps)
        for axis in basis
    )
    h = effective_field(m, mixed)
    checks.append(Check("central-difference energy gradient versus negative effective field", hypot(*_shift(h, finite_gradient, 1)), 1e-8))
    damping = 0.18
    torque = _cross(m, h)
    short = trajectory(mixed, damping, 2.0 * eps, 3, m)
    numerical_power = (-3.0 * short[0]["energy"] + 4.0 * short[1]["energy"] - short[2]["energy"]) / (2.0 * eps)
    checks.append(Check("short-time numerical energy derivative versus damping law", abs(numerical_power + damping * _dot(torque, torque)), 1e-7))

    mixed_undamped = trajectory(mixed, 0.0, duration=6.0, initial=m)
    initial_energy = mixed_undamped[0]["energy"]
    drift = max(abs(row["energy"] - initial_energy) for row in mixed_undamped)
    checks.append(Check("undamped mixed-energy drift", drift, 2e-7))
    mixed_damped = trajectory(mixed, 0.18, duration=6.0, initial=m)
    increments = [next_state["energy"] - state["energy"] for state, next_state in zip(mixed_damped, mixed_damped[1:])]
    checks.append(Check("damped mixed-energy largest positive increment", max(0.0, *increments), 1e-12))

    exact = exact_axial_field(12.0, 0.18)
    coarse = trajectory(damping=0.18, samples=25, max_step=0.125)[-1]["m"]
    fine = trajectory(damping=0.18, samples=25, max_step=0.0625)[-1]["m"]
    step_ratio = hypot(*_shift(fine, exact, -1.0)) / hypot(*_shift(coarse, exact, -1.0))
    checks.append(Check("RK4 refined/coarse final-time vector error", step_ratio, 0.18))

    # Finite angle displacements test the candidate minima and maxima independently
    # of the torque implementation, including the change in reverse-state stability.
    def landscape(theta: float, system: Macrospin) -> float:
        return energy_density((sin(theta), 0.0, cos(theta)), system)

    curvature_step = 1e-3
    for theta0, system, expected in [(pi, SUBCRITICAL, 0.5), (pi, SUPERCRITICAL, -0.25),
                                     (2 * pi / 3, SUBCRITICAL, -0.75)]:
        finite_curvature = (
            landscape(theta0 - curvature_step, system) - 2.0 * landscape(theta0, system)
            + landscape(theta0 + curvature_step, system)
        ) / curvature_step**2
        checks.append(Check(f"energy curvature at theta={theta0:.4f}, h_z={system.applied_h[2]}",
                            abs(finite_curvature - expected), 1e-6))

    return {
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "synthetic_model": True,
        "presets": {name: asdict(system) for name, system in {
            "field_only": FIELD_ONLY, "uniaxial": UNIAXIAL,
            "subcritical": SUBCRITICAL, "supercritical": SUPERCRITICAL,
        }.items()},
        "field_only_example": {
            "period_ns": 2.0 * pi * FIELD_ONLY.ns_per_tau,
            "end_time_ns": 12.0 * FIELD_ONLY.ns_per_tau,
            "damped_final_m_z": exact[2],
            "damped_energy_change_j_m3": (-exact[2] + 0.5) * FIELD_ONLY.energy_scale_j_m3,
        },
        "checks": [{**check._asdict(), "passed": check.value <= check.limit} for check in checks],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, metavar="REPORT_JSON",
                        help="Write verification results to a JSON file as well as stdout.")
    args = parser.parse_args()
    report = validate()
    content = json.dumps(report, indent=2)
    if args.verify is not None:
        args.verify.write_text(content + "\n", encoding="utf-8")
    print(content)
    return 0 if all(check["passed"] for check in report["checks"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
