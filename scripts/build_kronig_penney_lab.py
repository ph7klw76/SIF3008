"""Build the Kronig–Penney JupyterLite app at the SIF3008 Pages subpath."""

import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LESSON = Path("docs/electronic-structure/kronig-penney-interactive")
NOTEBOOK = "kronig-penney-interactive.ipynb"
KERNEL = "@jupyterlite/pyodide-kernel-extension"
DEFAULT_BASE_URL = f"/SIF3008/{LESSON.as_posix()}/python/"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / LESSON / "lab" / NOTEBOOK)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site" / LESSON / "python")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    if not args.base_url.startswith("/") or not args.base_url.endswith("/"):
        parser.error("--base-url must begin and end with '/'.")
    source = args.source.resolve()
    output = args.output_dir.resolve()
    if not source.is_file():
        parser.error(f"Notebook source does not exist: {source}")

    spec = find_spec("jupyterlite_pyodide_kernel")
    prefixes = [Path(sys.prefix)]
    if spec and spec.origin:
        prefixes.append(Path(spec.origin).parent.parent)
    extensions = [prefix / "share" / "jupyter" / "labextensions" / KERNEL for prefix in prefixes]
    kernel = next((path for path in extensions if (path / "package.json").is_file()), None)
    if kernel is None:
        raise RuntimeError("Install the pinned JupyterLite Pyodide kernel before building the lab.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="kronig-penney-jupyterlite-", dir=output.parent) as temp:
        staging = Path(temp)
        contents = staging / "files"
        contents.mkdir()
        shutil.copyfile(source, contents / NOTEBOOK)
        (staging / "jupyter_lite_config.json").write_text(json.dumps({
            "LiteBuildConfig": {"ignore_sys_prefix": True, "federated_extensions": [str(kernel)]},
        }), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "jupyterlite_core", "build", "--no-sourcemaps",
             "--lite-dir", str(staging), "--contents", str(contents),
             "--output-dir", str(output), "--base-url", args.base_url],
            cwd=staging, check=True,
        )

    if not (output / "lab" / "index.html").is_file() or (output / "files" / NOTEBOOK).read_bytes() != source.read_bytes():
        raise RuntimeError("The JupyterLite build did not publish the notebook and launch page.")
    index = json.loads((output / "api" / "contents" / "all.json").read_text(encoding="utf-8"))
    if not any(item["path"] == NOTEBOOK for item in index["content"]):
        raise RuntimeError("The notebook is missing from the content index.")
    config = json.loads((output / "jupyter-lite.json").read_text(encoding="utf-8"))
    extensions = config["jupyter-config-data"].get("federated_extensions", [])
    extension = next((item for item in extensions if item["name"] == KERNEL), None)
    if extension is None or not (output / "extensions" / KERNEL / extension["load"]).is_file():
        raise RuntimeError("The JupyterLite build did not publish the Pyodide kernel extension.")
    print(f"JupyterLite launch path {args.base_url}lab/index.html?path={NOTEBOOK}")


if __name__ == "__main__":
    main()
