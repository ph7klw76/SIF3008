"""Canonical one-dimensional repulsive Kronig–Penney delta-comb model.

The potential is V(z) = U Σ_n δ(z − n a), with U in energy × length.
Write x = a sqrt(2mE)/ℏ, θ = ka, and P = maU/ℏ². The state
(ψ, aψ′) propagates freely through one period and crosses a delta barrier
with aψ′(a+) − aψ′(a−) = 2Pψ(a). Half the trace of that map is
F(x) = cos(x) + P sin(x)/x. Bloch states obey F(x) = cos(θ).

The model uses an infinite comb, the electron mass, and finite P ≥ 0.
Energies are nonnegative and the chosen zero is the potential between spikes.
"""

import json
from math import cos, isfinite, pi, sin, sqrt
from pathlib import Path


# Reduced Planck constant follows exact h/(2π), and electron mass uses CODATA 2022.
PLANCK_J_S = 6.62607015e-34
HBAR_J_S = PLANCK_J_S / (2 * pi)
ELECTRON_MASS_KG = 9.1093837139e-31
JOULES_PER_EV = 1.602176634e-19
DEFAULT_A_NM = 0.5
DEFAULT_ENERGY_MAX_EV = 50.0
LECTURE_STRENGTHS = (0, 2, 10)


def energy_scale_ev(a_nm=DEFAULT_A_NM):
    """Return ℏ²/(2ma²) in eV for a period supplied in nanometres."""
    if not isfinite(a_nm) or a_nm <= 0:
        raise ValueError("The lattice period must be finite and positive.")
    try:
        scale = (HBAR_J_S / (a_nm * 1e-9)) ** 2 / (2 * ELECTRON_MASS_KG * JOULES_PER_EV)
    except (OverflowError, ZeroDivisionError) as exc:
        raise ValueError("The lattice period is outside the floating-point range.") from exc
    if not isfinite(scale) or scale <= 0:
        raise ValueError("The lattice period is outside the floating-point range.")
    return scale


def _check_strength(strength):
    if not isfinite(strength) or strength < 0:
        raise ValueError("P must be finite and nonnegative for the repulsive comb.")


def discriminant(x, strength):
    """Half the one-cell transfer-matrix trace at dimensionless momentum x."""
    _check_strength(strength)
    if not isfinite(x) or x < 0:
        raise ValueError("x must be finite and nonnegative.")
    sinc = 1 if x == 0 else sin(x) / x
    return cos(x) + strength * sinc


def _bisect(function, left, right, *, increasing):
    """Solve an already bracketed continuous crossing with known orientation."""
    for _ in range(96):
        midpoint = left + (right - left) / 2
        if midpoint == left or midpoint == right:
            break
        value = function(midpoint)
        if value == 0:
            return midpoint
        if (value < 0) == increasing:
            left = midpoint
        else:
            right = midpoint
    return left + (right - left) / 2


def _band_start_offset(strength, index):
    if strength == 0:
        return 0.0
    start = index * pi
    # Set F = (−1)^index and divide out the nodal solution at x = index π.
    # On 0 < t < π this is equivalent to (index π + t) tan(t/2) = P.
    def crossing(t):
        return (start + t) * sin(t / 2) - strength * cos(t / 2)

    # tan(t/2) ≥ t/2 gives a tight upper bound even for weak barriers.
    upper = sqrt(strength) * sqrt(2) if index == 0 else strength * (2 / start)
    return _bisect(crossing, 0.0, min(pi, upper), increasing=True)


def band_edges_x(strength, index):
    """Return the lower and upper x edges of a zero-indexed energy band."""
    _check_strength(strength)
    if not isinstance(index, int) or index < 0:
        raise ValueError("The band index must be a nonnegative integer.")
    return index * pi + _band_start_offset(strength, index), (index + 1) * pi


def dispersion_x(phase, strength, index):
    """Solve F(x) = cos(ka) on the indexed band for −π ≤ ka ≤ π."""
    if not isfinite(phase) or abs(phase) > pi:
        raise ValueError("The Bloch phase ka must lie in the first Brillouin zone.")
    lower, upper = band_edges_x(strength, index)
    local_phase = abs(phase) if index % 2 == 0 else pi - abs(phase)
    if local_phase == 0:
        return lower
    if local_phase == pi:
        return upper
    start = index * pi
    if strength == 0:
        return start + local_phase

    target = cos(local_phase)

    def residual(x):
        t = x - start
        return cos(t) + strength * sin(t) / x - target

    # The sign-adjusted F decreases through this allowed part of the interval.
    return _bisect(residual, lower, upper, increasing=False)


def lecture_data(a_nm=DEFAULT_A_NM, energy_max_ev=DEFAULT_ENERGY_MAX_EV):
    """Generate the teaching plots from the same equations that define the edges."""
    if not isfinite(energy_max_ev) or energy_max_ev <= 0:
        raise ValueError("The plot energy limit must be finite and positive.")
    scale = energy_scale_ev(a_nm)
    x_max = sqrt(energy_max_ev / scale)
    phases = [pi * index / 80 for index in range(-80, 81)]
    grid = [x_max * index / 720 for index in range(721)]
    cases = {}
    for strength in LECTURE_STRENGTHS:
        bands = []
        sample_x = set(grid)
        index = 0
        while index * pi <= x_max:
            lower, upper = band_edges_x(strength, index)
            if lower <= x_max:
                sample_x.add(lower)
                if upper <= x_max:
                    sample_x.add(upper)
                bands.append({
                    "min_eV": scale * lower**2,
                    "max_eV": scale * upper**2,
                    "min_x": lower,
                    "max_x": upper,
                    "dispersion": [
                        [phase, scale * dispersion_x(phase, strength, index)**2]
                        for phase in phases
                    ],
                })
            index += 1
        curve = [[x, discriminant(x, strength)] for x in sorted(sample_x)]
        first_band_top = band_edges_x(strength, 0)[1]
        second_band_bottom = band_edges_x(strength, 1)[0]
        cases[str(strength)] = {
            "P": strength,
            "discriminant": [[scale * x**2, value] for x, value in curve],
            "discriminant_x": curve,
            "bands": bands,
            "first_gap_eV": scale * (second_band_bottom**2 - first_band_top**2),
        }
    return {
        "parameters": {"a_nm": a_nm, "energy_scale_eV": scale, "energy_max_eV": energy_max_ev},
        "cases": cases,
    }


if __name__ == "__main__":
    output = Path(__file__).with_name("model-data.json")
    output.write_text(json.dumps(lecture_data(), indent=2, allow_nan=False) + "\n", encoding="utf-8")
