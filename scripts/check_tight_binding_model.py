"""Compare the explorer with the Python model and sample the band extrema."""

import json
from math import isclose, pi
from pathlib import Path
import subprocess
import sys


LESSON = Path(__file__).resolve().parents[1] / "docs/electronic-structure/tight-binding-interactive"
sys.path.insert(0, str(LESSON / "lab"))
from tight_binding_model import dispersion, group_velocity


def main():
    cases = (
        (0.0, -0.75, 1.0, 0.0),
        (1.0, 0.0, 1.0, 0.0),
        (2.0, 0.5, 2.0, 0.0),
        (1.0, 0.5, 2.0, 0.4),
        (1.0, 0.0, 1.0, -0.4),
        (0.0, 0.25, 1.0, -0.7),
    )
    phases = [-pi, -1.28, 0.0, pi / 2, 2.2, pi]
    module = (LESSON / "assets/tight-binding.mjs").as_uri()
    js = f"""
import {{ bandEdges, dispersion, groupVelocity }} from {json.dumps(module)};
const phases = {json.dumps(phases)};
const results = {json.dumps(cases)}.map(([t, offset, a, t2]) => ({{
  energies: phases.map(q => dispersion(q, t, offset, t2)),
  velocities: phases.map(q => groupVelocity(q, t, a, t2)),
  edges: bandEdges(t, offset, t2)
}}));
process.stdout.write(JSON.stringify(results));
"""
    results = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", js]))
    for (t, offset, a, t2), values in zip(cases, results, strict=True):
        for q, energy, velocity in zip(phases, values["energies"], values["velocities"], strict=True):
            assert isclose(energy, dispersion(q, t, offset, t2), abs_tol=1e-12)
            assert isclose(velocity, group_velocity(q, t, a, t2), abs_tol=1e-7, rel_tol=1e-9)
        samples = [dispersion(i * pi / 10_000, t, offset, t2) for i in range(10_001)]
        low, high = values["edges"]
        assert isclose(low, min(samples), abs_tol=1e-6)
        assert isclose(high, max(samples), abs_tol=1e-6)
    print(f"Python and JavaScript agree for {len(cases)} cases at {len(phases)} phases, including sampled band edges")


if __name__ == "__main__":
    main()
