"""Build the magnetic free energy notebook at its SIF3008 Pages subpath."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from build_exchange_interaction_lab import kernel_extension


ROOT = Path(__file__).resolve().parents[1]
LESSON = Path("docs/magnetism/magnetic-free-energy-interactive")
NOTEBOOK = "magnetic-free-energy-lab.ipynb"
DEFAULT_BASE_URL = f"/SIF3008/{LESSON.as_posix()}/python/"


def copy_destination(path):
    """Allow Windows to copy deep Pyodide extension paths into the build."""
    if os.name != "nt":
        return path
    absolute = str(path)
    return Path("\\\\?\\UNC\\" + absolute[2:] if absolute.startswith("\\\\") else "\\\\?\\" + absolute)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site" / LESSON / "python")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    if not args.base_url.startswith("/") or not args.base_url.endswith("/"):
        parser.error("--base-url must begin and end with '/'.")

    lab = ROOT / LESSON / "lab"
    subprocess.run([sys.executable, "-B", str(lab / "generate_lab.py"), "--check"], check=True)
    notebook = lab / NOTEBOOK
    output = args.output_dir.resolve()
    with TemporaryDirectory(prefix="magnetic-jupyterlite-") as temp:
        staging = Path(temp)
        contents = staging / "files"
        built = staging / "site"
        contents.mkdir()
        shutil.copyfile(notebook, contents / NOTEBOOK)
        (staging / "jupyter_lite_config.json").write_text(json.dumps({
            "LiteBuildConfig": {
                "ignore_sys_prefix": True,
                "federated_extensions": [str(kernel_extension())],
            },
        }), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "jupyterlite_core", "build", "--no-sourcemaps",
             "--lite-dir", str(staging), "--contents", str(contents), "--output-dir", str(built),
             "--base-url", args.base_url],
            cwd=staging, check=True,
        )
        shutil.copytree(built, copy_destination(output), dirs_exist_ok=True)

    if (copy_destination(output) / "files" / NOTEBOOK).read_bytes() != notebook.read_bytes():
        raise RuntimeError("The browser notebook differs from its source.")
    print(f"JupyterLite launch path {args.base_url}lab/index.html?path={NOTEBOOK}")


if __name__ == "__main__":
    main()
