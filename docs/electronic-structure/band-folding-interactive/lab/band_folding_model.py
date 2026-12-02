"""Generate dimensionless plot samples and independent checks for the lecture.

All models have one orbital per primitive site, nearest-neighbour hopping,
periodic boundaries and no interactions. q = k*a; energies use a positive
reference hopping t. Spin is omitted and the DOS integrates to one state per
primitive site for one spin. The chain uses the onsite energy as zero. The
square energy is shifted by 4t so the bottom is at zero.
"""

import argparse
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
PI = np.pi
T1, T2 = 1.3, 0.7


def chain(q):
    return -2 * np.cos(q)


def square(qx, qy):
    return 4 - 2 * (np.cos(qx) + np.cos(qy))


def folded(q):
    return np.stack((chain(q), chain(q + PI)))


def dimerized(q, t1, t2):
    if not np.isfinite([t1, t2]).all() or min(t1, t2) < 0:
        raise ValueError("Hopping ratios must be finite and nonnegative.")
    # Absolute complex hopping is equivalent to the square-root formula and
    # remains well behaved at equal hopping and the reduced-zone boundary.
    level = np.abs(t1 + t2 * np.exp(2j * q))
    return np.stack((-level, level))


def periodic_grid(lower, upper, count):
    return lower + (np.arange(count) + 0.5) * (upper - lower) / count


def density(energies, edges):
    counts, _ = np.histogram(energies, bins=edges)
    if counts.sum() != energies.size:
        raise ValueError("Histogram does not cover the spectrum.")
    return counts / (energies.size * np.diff(edges))


def square_supercell_grid(n, points_per_axis):
    """Return the square-lattice energy multiset for an n×n cell choice."""
    if not isinstance(n, int) or n < 1 or points_per_axis % n != 0:
        raise ValueError("Use a positive integer cell factor dividing the grid size.")
    reduced_count = points_per_axis // n
    q = periodic_grid(-PI / n, PI / n, reduced_count)
    shifts = 2 * PI / n * np.arange(n)
    # Align with the primitive midpoint mesh when the reduced interval starts
    # half a primitive mesh step away from a primitive bin edge.
    if (n - 1) * reduced_count % 2:
        q -= PI / points_per_axis
    return np.concatenate([
        square(q[:, None] + x, q[None, :] + y).ravel()
        for x in shifts for y in shifts
    ])


def square_path(n, points_per_segment=121):
    if n < 1 or int(n) != n:
        raise ValueError("Square supercell factor must be a positive integer.")
    vertices = (np.array([0, 0]), np.array([PI, 0]), np.array([PI, PI]), np.array([0, 0]))
    k = np.concatenate([
        np.linspace(start, end, points_per_segment, endpoint=False) / n
        for start, end in zip(vertices[:-1], vertices[1:])
    ] + [np.array([vertices[-1]]) / n])
    distance = np.concatenate(([0.0], np.hypot(*np.diff(k, axis=0).T).cumsum()))
    shifts = 2 * PI / n * np.arange(n)
    branches = [square(k[:, 0] + x, k[:, 1] + y) for x in shifts for y in shifts]
    marks = distance[::points_per_segment]
    return distance / distance[-1], branches, marks / distance[-1], k


def rings(sites, intra, inter):
    """Build the finite real-space hopping matrix before any Bloch transform."""
    h = np.zeros((sites, sites))
    for i in range(sites):
        j = (i + 1) % sites
        h[i, j] = h[j, i] = -(intra if i % 2 == 0 else inter)
    return np.linalg.eigvalsh(h)


def square_torus(side):
    """Build the shifted real-space square-lattice Hamiltonian on a torus."""
    h = 4 * np.eye(side**2)
    for x in range(side):
        for y in range(side):
            i = x * side + y
            for j in (((x + 1) % side) * side + y, x * side + (y + 1) % side):
                h[i, j] = h[j, i] = -1
    return np.linalg.eigvalsh(h)


def validate(primitive_dos, folded_dos, triple_dos, edges, filling_fractions, contours):
    # These reference eigenvalues come from real-space hopping matrices, with
    # no dispersion formula or reciprocal branches used to construct them.
    chain_error = 0.0
    dimer_error = 0.0
    for site_count in (12, 32, 60):
        primitive_q = 2 * PI * np.fft.fftfreq(site_count)
        reduced_q = PI * np.fft.fftfreq(site_count // 2)
        exact_primitive = rings(site_count, 1, 1)
        chain_error = max(chain_error, *[
            float(np.max(np.abs(exact_primitive - np.sort(levels.ravel()))))
            for levels in (chain(primitive_q), folded(reduced_q))
        ])
        for t1, t2 in ((1, 1), (T1, T2), (0, 1), (1, 0), (0.2, 1.4)):
            expected = np.sort(dimerized(reduced_q, t1, t2).ravel())
            dimer_error = max(dimer_error, float(np.max(np.abs(rings(site_count, t1, t2) - expected))))

    square_error = 0.0
    for side in (8, 12):
        primitive_q = 2 * PI * np.fft.fftfreq(side)
        reduced_q = PI * np.fft.fftfreq(side // 2)
        exact_square = square_torus(side)
        expanded = np.concatenate([
            square(reduced_q[:, None] + x, reduced_q[None, :] + y).ravel()
            for x in (0, PI) for y in (0, PI)
        ])
        for levels in (square(primitive_q[:, None], primitive_q[None, :]), expanded):
            square_error = max(square_error, float(np.max(np.abs(exact_square - np.sort(levels.ravel())))))

    checks = {
        "chainRealSpaceEigenvalueMaxError": chain_error,
        "dimerizedRealSpaceEigenvalueMaxError": dimer_error,
        "squareRealSpaceEigenvalueMaxError": square_error,
        "dosNormalizationError": float(abs(np.dot(primitive_dos, np.diff(edges)) - 1)),
        "primitiveFoldedDosMaxError": float(np.max(np.abs(primitive_dos - folded_dos))),
        "primitiveTripleDosMaxError": float(np.max(np.abs(primitive_dos - triple_dos))),
        "squareParticleHoleFillingSumError": float(abs(filling_fractions[0] + filling_fractions[2] - 1)),
        "squareHalfFillingError": float(abs(filling_fractions[1] - 0.5)),
    }
    if any(value > 1e-10 for value in checks.values()):
        raise ValueError(f"Scientific validation failed: {checks}")
    contour_error = 0.0
    for level, quadrants in zip((2, 4, 6), contours):
        for quadrant in quadrants:
            x, y = PI * np.asarray(quadrant).T
            contour_error = max(contour_error, float(np.max(np.abs(square(x, y) - level))))
    if contour_error > 1e-7:
        raise ValueError(f"Error after rounding contour coordinates: {contour_error:g}")
    checks["squareContourLevelMaxError"] = contour_error
    return checks


def pairs(x, y):
    return np.column_stack((x, y)).round(8).tolist()


def square_fermi_contour(level):
    # The first-quadrant branch is reflected across both reciprocal axes.
    # Solving the cosine explicitly keeps the contour on its stated energy.
    c = (4 - level) / 2
    q_min = np.arccos(min(1, c + 1))
    q_max = np.arccos(max(-1, c - 1))
    qx = np.linspace(q_min, q_max, 181)
    qy = np.arccos(np.clip(c - np.cos(qx), -1, 1))
    return [pairs(sx * qx / PI, sy * qy / PI) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def build():
    original_q = np.linspace(-PI, PI, 321)
    reduced_q = np.linspace(-PI / 2, PI / 2, 241)
    dos_count = 804  # Multiple of 2 and 3 for the matched folding comparison.
    square_q = periodic_grid(-PI, PI, dos_count)
    energies = square(square_q[:, None], square_q[None, :])
    edges = np.linspace(0, 8, 130)  # Put the exact saddle energy at a bin center.
    # Symmetry points lie exactly on a few histogram bin edges. Round the
    # algebraically equivalent calculations before counting those samples.
    primitive_dos = density(energies.round(12), edges)
    folded_dos = density(square_supercell_grid(2, dos_count).round(12), edges)
    triple_dos = density(square_supercell_grid(3, dos_count).round(12), edges)
    x1, bands1, marks1, path1 = square_path(1)
    x2, bands2, marks2, path2 = square_path(2)
    dos_path = density(bands1[0], edges)
    filling_levels = (2, 4, 6)
    contours = [square_fermi_contour(level) for level in filling_levels]
    # On a finite symmetric grid assign half weight to states precisely at
    # E_F. In the continuum this boundary has zero area.
    energies = energies.round(12)
    fractions = [((energies < level).sum() + 0.5 * (energies == level).sum()) / energies.size
                 for level in filling_levels]
    center = (edges[1:] + edges[:-1]) / 2
    checks = validate(primitive_dos, folded_dos, triple_dos, edges, fractions, contours)
    return {
        "schemaVersion": 1,
        "units": {"waveVector": "ka/π", "energy": "E/t", "dos": "states per primitive site per spin per E/t"},
        "chain": {
            "primitive": pairs(original_q / PI, chain(original_q)),
            "folded": [pairs(reduced_q / PI, band) for band in folded(reduced_q)],
            "dimerized": [pairs(reduced_q / PI, band) for band in dimerized(reduced_q, T1, T2)],
            "unfoldedExample": [0.75, float(chain(0.75 * PI))],
            "foldedExample": [-0.25, float(chain(0.75 * PI))],
            "hopping": [T1, T2],
            "gap": round(2 * abs(T1 - T2), 12),
        },
        "square": {
            "primitive": {"path": pairs(*path1.T / PI), "vertexX": marks1.tolist(),
                          "bands": [pairs(x1, band) for band in bands1]},
            "folded": {"path": pairs(*path2.T / PI), "vertexX": marks2.tolist(),
                       "bands": [pairs(x2, band) for band in bands2]},
            "filling": [{"level": level, "fraction": float(fraction), "contours": contour}
                        for level, fraction, contour in zip(filling_levels, fractions, contours)],
            "dos": {
                "gridPointsPerAxis": dos_count, "binWidth": float(edges[1] - edges[0]),
                "edges": edges.tolist(), "primitive": pairs(center, primitive_dos),
                "folded": pairs(center, folded_dos), "triple": pairs(center, triple_dos),
                "pathOnly": pairs(center, dos_path),
            },
        },
        "checks": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "model-data.json")
    args = parser.parse_args()
    data = build()
    temporary = args.output.with_suffix(".pending")
    temporary.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(args.output)
    print(json.dumps(data["checks"], indent=2))


if __name__ == "__main__":
    main()
