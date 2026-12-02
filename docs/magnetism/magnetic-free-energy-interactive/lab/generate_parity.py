"""Generate independent numerical references for the lesson's browser explorer."""

import argparse
import json
from math import cos, radians, sin
from pathlib import Path

from macrospin_model import Macrospin, energy_density, trajectory


def reference_values():
    traces = []
    for damping, theta_degrees in [(0, 60), (0.18, 60), (0.40, 125), (0.01, 10), (0.30, 170)]:
        theta = radians(theta_degrees)
        initial = (sin(theta), 0.0, cos(theta))
        states = trajectory(damping=damping, initial=initial, duration=12, samples=5, max_step=0.0025)
        traces.append({
            "damping": damping,
            "thetaDegrees": theta_degrees,
            "samples": [{"tau": state["tau"], "m": state["m"], "energy": state["energy"]} for state in states],
        })
    landscapes = []
    for field_ratio in (0, 0.5, 1, 1.25, 1.5):
        system = Macrospin(applied_h=(0.0, 0.0, field_ratio), anisotropy_j_m3=4e4)
        samples = []
        for theta_degrees in range(0, 181, 30):
            theta = radians(theta_degrees)
            samples.append({"thetaDegrees": theta_degrees, "energy": energy_density((sin(theta), 0.0, cos(theta)), system)})
        landscapes.append({"h": field_ratio, "k": system.anisotropy_k, "samples": samples})
    return {"trajectory": traces, "landscape": landscapes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail when the fixture needs regeneration.")
    args = parser.parse_args()
    output = Path(__file__).with_name("model-parity.json")
    # Quantize below the required parity tolerance so harmless platform rounding
    # in trigonometric functions does not alter the checked-in fixture.
    payload = reference_values()
    for trace in payload["trajectory"]:
        for sample in trace["samples"]:
            sample["m"] = [round(component, 11) for component in sample["m"]]
            sample["energy"] = round(sample["energy"], 11)
    for landscape in payload["landscape"]:
        for sample in landscape["samples"]:
            sample["energy"] = round(sample["energy"], 11)
    serialized = json.dumps(payload, indent=2) + "\n"
    if args.check:
        if not output.is_file() or output.read_text(encoding="utf-8") != serialized:
            raise SystemExit("model-parity.json is stale. Run generate_parity.py.")
    else:
        output.write_text(serialized, encoding="utf-8")


if __name__ == "__main__":
    main()
