"""Execute the original and changed notebook in desktop IPython kernels."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import nbformat
from nbclient import NotebookClient


LAB = Path(__file__).resolve().parent
NOTEBOOK = LAB / "magnetic-free-energy-lab.ipynb"
SVG = {"svg": "http://www.w3.org/2000/svg"}
CASES = [
    (0.18, 0.05, "0.991173", "+0.500"),
    (0.40, 0.125, "0.999955", "-0.250"),
    (0.0, 0.10, "0.500000", "+0.000"),
]


def verify(case, kernel):
    damping, field, magnetization, curvature = case
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(notebook)
    parameter_cell = next(cell for cell in notebook.cells if cell.id == "learner-parameters")
    parameter_cell.source = re.sub(r"^DAMPING = .*$", f"DAMPING = {damping:g}", parameter_cell.source, flags=re.M)
    parameter_cell.source = re.sub(r"^FIELD_T = .*$", f"FIELD_T = {field:g}", parameter_cell.source, flags=re.M)
    executed = NotebookClient(notebook, timeout=30, kernel_name=kernel).execute()
    code_cells = [cell for cell in executed.cells if cell.cell_type == "code"]
    assert [cell.execution_count for cell in code_cells] == list(range(1, 8))
    outputs = [output for cell in code_cells for output in cell.outputs]
    streams = "\n".join(output.text for output in outputs if output.output_type == "stream")
    assert f"Damping {damping:.2f} · m_z at τ = 12: {magnetization}" in streams, streams
    assert f"Field {field:.3f} T · reverse curvature: {curvature} · threshold: 0.100 T" in streams, streams
    assert "All lab checks passed." in streams
    plots = [ET.fromstring(output.data["image/svg+xml"]) for output in outputs
             if "image/svg+xml" in output.get("data", {})]
    assert len(plots) == 2
    for plot, expected in zip(plots, (601, 91)):
        curves = plot.findall(".//svg:polyline", SVG)
        assert len(curves) == 2
        assert all(len(curve.attrib["points"].split()) == expected for curve in curves)
    return {"damping": damping, "appliedFieldT": field, "mZ": float(magnetization),
            "reverseCurvature": float(curvature), "executedCodeCells": len(code_cells),
            "svgCurves": [601, 91], "outputs": streams.strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel", default="python3")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = {"status": "passed", "kernel": args.kernel, "notebookSha256": sha256(NOTEBOOK.read_bytes()).hexdigest(),
              "cases": [verify(case, args.kernel) for case in CASES]}
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
