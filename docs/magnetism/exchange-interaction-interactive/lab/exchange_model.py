"""Isotropic exchange for a spin-½ dimer and a one-dimensional ferromagnet.

The Hamiltonian is H = -sum_bonds J s_i·s_j, with every bond counted once.
The spin operators are in units of ħ, energies and couplings are in meV,
and the angle and Bloch phase ka are in radians.
"""

from math import cos, hypot, isfinite, sin, sqrt


MAX_ENERGY_MEV = 1e6


def _energy_parameter(value, label):
    if not isfinite(value) or abs(value) > MAX_ENERGY_MEV:
        raise ValueError(f"Use finite {label} with magnitude at most {MAX_ENERGY_MEV:g} meV.")


def _phase(value):
    if not isfinite(value):
        raise ValueError("Use a finite angle in radians.")


def _spin(value):
    if not isfinite(value) or not 0.5 <= value <= 5 or 2 * value != int(2 * value):
        raise ValueError("Use an integer or half-integer spin from ½ to 5.")


def pair_levels(J_meV):
    """Return (singlet energy, triplet energy) for one spin-½ bond."""
    _energy_parameter(J_meV, "exchange J")
    return 0.75 * J_meV, -0.25 * J_meV


def classical_pair_energy(J_meV, spin, theta_rad):
    """Return E=-J S² cos θ for two classical vectors of length S."""
    _energy_parameter(J_meV, "exchange J")
    _spin(spin)
    _phase(theta_rad)
    return -J_meV * spin**2 * cos(theta_rad)


def magnon_energy(J_meV, spin, ka_rad):
    """Return the one-magnon excitation energy of the uniform FM chain."""
    _energy_parameter(J_meV, "exchange J")
    _spin(spin)
    _phase(ka_rad)
    if J_meV < 0:
        raise ValueError("The ferromagnetic one-magnon model requires J ≥ 0.")
    return 4 * J_meV * spin * sin(ka_rad / 2)**2


def hubbard_gap(t_meV, U_meV):
    """Return E_T-E_S for the half-filled two-site Hubbard model with U > 0."""
    _energy_parameter(t_meV, "hopping t")
    _energy_parameter(U_meV, "repulsion U")
    if U_meV <= 0:
        raise ValueError("Use positive on-site repulsion U.")
    # Rationalize (sqrt(U²+16t²)-U)/2 to avoid cancellation at small |t|/U.
    return (8 * t_meV) * (t_meV / (hypot(U_meV, 4 * t_meV) + U_meV))


def pauli_bond_hamiltonian(J_meV):
    """Construct the 4×4 Hamiltonian from s=σ/2 in the ↑↑, ↑↓, ↓↑, ↓↓ basis."""
    _energy_parameter(J_meV, "exchange J")
    pauli = (((0, 1), (1, 0)), ((0, -1j), (1j, 0)), ((1, 0), (0, -1)))
    return tuple(tuple(-J_meV / 4 * sum(sigma[row // 2][col // 2] * sigma[row % 2][col % 2]
                                          for sigma in pauli)
                       for col in range(4)) for row in range(4))


def one_magnon_ring(sites, J_meV, spin):
    """Construct the excitation Hamiltonian in a ring of localized spin deviations.

    Each bond touching the lowered site adds JS to its diagonal. The two
    spin-flip terms yield hopping -JS to each neighboring basis state.
    """
    _energy_parameter(J_meV, "exchange J")
    _spin(spin)
    if J_meV < 0:
        raise ValueError("The ferromagnetic one-magnon model requires J ≥ 0.")
    if type(sites) is not int or not 3 <= sites <= 128:
        raise ValueError("Use an integer ring size between 3 and 128.")
    matrix = [[0.0] * sites for _ in range(sites)]
    for i in range(sites):
        j = (i + 1) % sites
        matrix[i][i] += J_meV * spin
        matrix[j][j] += J_meV * spin
        matrix[i][j] -= J_meV * spin
        matrix[j][i] -= J_meV * spin
    return matrix
