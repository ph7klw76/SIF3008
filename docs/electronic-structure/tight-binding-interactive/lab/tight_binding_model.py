"""One-orbital, one-dimensional tight binding in the orthonormal site basis.

The Bloch phase q = ka is in radians. Energies and hopping parameters are in
electronvolts, the lattice constant is in ångströms, and velocity is in m/s.
The real matrix elements at distance a and 2a are -t and -t2, respectively.
"""

from math import cos, isfinite, pi, sin, sqrt


# Exact SI definitions of e and h, expressed as ħ in eV s.
HBAR_EV_S = 6.62607015e-34 / (2 * pi * 1.602176634e-19)
ANGSTROM_M = 1e-10


def validate(t, epsilon=0.0, a=1.0, t2=0.0):
    """Keep the model in a finite, physically interpretable lesson domain."""
    if not all(isfinite(value) for value in (t, epsilon, a, t2)):
        raise ValueError("Set finite values for hopping, on-site energy and lattice spacing.")
    if not 0 <= t <= 100 or abs(t2) > 100 or abs(epsilon) > 100:
        raise ValueError("Use 0–100 eV for t and −100–100 eV for ε and t₂.")
    if not 0 < a <= 100:
        raise ValueError("Use a lattice constant greater than 0 and at most 100 Å.")


def dispersion(q, t=1.0, epsilon=0.0, t2=0.0):
    """Return the Bloch eigenenergy in eV at dimensionless phase q = ka."""
    validate(t, epsilon, t2=t2)
    if not isfinite(q):
        raise ValueError("Set a finite Bloch phase q = ka.")
    q = q % (2 * pi)
    return epsilon - 2 * t * cos(q) - 2 * t2 * cos(2 * q)


def group_velocity(q, t=1.0, a=1.0, t2=0.0):
    """Return (1/ħ)dE/dk in m/s at phase q = ka."""
    validate(t, a=a, t2=t2)
    if not isfinite(q):
        raise ValueError("Set a finite Bloch phase q = ka.")
    q = q % (2 * pi)
    derivative = 2 * t * sin(q) + 4 * t2 * sin(2 * q)
    return ANGSTROM_M * a * derivative / HBAR_EV_S


def bloch_coefficients(q, sites):
    """Return normalized Bloch coefficients on N equally spaced sites."""
    if not isinstance(sites, int) or isinstance(sites, bool) or sites < 1:
        raise ValueError("Use a positive integer number of sites.")
    if not isfinite(q):
        raise ValueError("Set a finite Bloch phase q = ka.")
    q = q % (2 * pi)
    norm = sqrt(sites)
    return tuple(complex(cos(q * i), sin(q * i)) / norm for i in range(sites))


def periodic_hamiltonian(sites, t=1.0, epsilon=0.0, t2=0.0):
    """Construct the real-space Hamiltonian of a periodic ring in eV.

    The minimum of five sites keeps every ±1 and ±2 neighbor distinct.
    """
    validate(t, epsilon, t2=t2)
    if not isinstance(sites, int) or isinstance(sites, bool) or sites < 5:
        raise ValueError("Use at least five sites for the periodic ring.")
    matrix = [[0.0] * sites for _ in range(sites)]
    for i, row in enumerate(matrix):
        row[i] = epsilon
        row[(i - 1) % sites] = -t
        row[(i + 1) % sites] = -t
        row[(i - 2) % sites] = -t2
        row[(i + 2) % sites] = -t2
    return matrix


def summary(t=1.0, epsilon=0.0, a=1.0):
    """Return nearest-neighbor band edges, width and peak speed."""
    validate(t, epsilon, a)
    return {
        "minimum_ev": epsilon - 2 * t,
        "maximum_ev": epsilon + 2 * t,
        "bandwidth_ev": 4 * t,
        "peak_speed_m_s": 2 * ANGSTROM_M * a * t / HBAR_EV_S,
    }
