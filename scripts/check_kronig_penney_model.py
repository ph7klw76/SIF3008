"""Compare the JavaScript band solver directly with the canonical Python solver."""

import json
import math
from pathlib import Path
import subprocess
import sys


MODULE = Path(__file__).resolve().parents[1] / "docs/electronic-structure/kronig-penney-interactive/lab"
sys.path.insert(0, str(MODULE))
from model import band_edges_x, dispersion_x, energy_scale_ev


def main():
    strengths = (0, 1e-10, 0.25, 2, 7.75, 10, 15.5, 20)
    periods = (0.30, 0.50, 0.73, 1.00)
    phases = (-math.pi, -2.0, -0.12, 0, 0.12, 2.0, math.pi)
    cases = [(p, a, phase, band) for p in strengths for a in periods for phase in phases for band in range(2)]
    expected = [[energy_scale_ev(a), *band_edges_x(p, band), dispersion_x(phase, p, band)] for p, a, phase, band in cases]

    node_script = f"""
    import {{ readFileSync }} from 'node:fs';
    import {{ bandEdgesX, dispersionX, energyScaleEV }} from {json.dumps((MODULE / 'model.mjs').as_uri())};
    const cases = JSON.parse(readFileSync(0, 'utf8'));
    console.log(JSON.stringify(cases.map(([p, a, phase, band]) => [energyScaleEV(a), ...bandEdgesX(p, band), dispersionX(phase, p, band)])));
    """
    actual = json.loads(subprocess.check_output(["node", "--input-type=module", "--eval", node_script], input=json.dumps(cases).encode()))
    differences = [abs(a - b) for wanted, received in zip(expected, actual, strict=True) for a, b in zip(wanted, received, strict=True)]
    maximum = max(differences)
    if not math.isfinite(maximum) or maximum > 1e-12:
        raise ValueError(f"Browser solver differs from canonical Python (max error {maximum}).")
    print(f"Verified {len(cases)} browser/Python cases. Maximum absolute difference {maximum:.3g}.")


if __name__ == "__main__":
    main()
