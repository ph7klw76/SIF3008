"""Build the tight-binding notebook at its JupyterLite GitHub Pages subpath."""

import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LESSON = Path("docs/electronic-structure/tight-binding-interactive")
NOTEBOOK = "tight-binding-lab.ipynb"
KERNEL = "@jupyterlite/pyodide-kernel-extension"
DEFAULT_BASE_URL = f"/SIF3008/{LESSON.as_posix()}/python/"


def kernel_extension():
    spec = find_spec("jupyterlite_pyodide_kernel")
    prefixes = [Path(sys.prefix)]
    if spec and spec.origin:
        prefixes.append(Path(spec.origin).parent.parent)
    for prefix in prefixes:
        path = prefix / "share" / "jupyter" / "labextensions" / KERNEL
        if (path / "package.json").is_file():
            return path
    raise RuntimeError("Install the pinned JupyterLite Pyodide kernel before building the lab.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site" / LESSON / "python")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    if not args.base_url.startswith("/") or not args.base_url.endswith("/"):
        parser.error("--base-url must begin and end with '/'.")
    source = ROOT / LESSON / "lab" / NOTEBOOK
    output = args.output_dir.resolve()

    with TemporaryDirectory(prefix="tight-binding-jupyterlite-") as temp:
        staging = Path(temp)
        contents = staging / "files"
        contents.mkdir()
        shutil.copyfile(source, contents / NOTEBOOK)
        (staging / "jupyter_lite_config.json").write_text(json.dumps({
            "LiteBuildConfig": {"ignore_sys_prefix": True, "federated_extensions": [str(kernel_extension())]},
        }), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "jupyterlite_core", "build", "--no-sourcemaps",
             "--lite-dir", str(staging), "--contents", str(contents),
             "--output-dir", str(output), "--base-url", args.base_url],
            cwd=staging, check=True,
        )

    if not (output / "lab" / "index.html").is_file() or (output / "files" / NOTEBOOK).read_bytes() != source.read_bytes():
        raise RuntimeError("JupyterLite did not publish the source notebook and launch page.")
    index = json.loads((output / "api" / "contents" / "all.json").read_text(encoding="utf-8"))
    if not any(item["path"] == NOTEBOOK for item in index["content"]):
        raise RuntimeError("The notebook is missing from the JupyterLite content index.")
    config = json.loads((output / "jupyter-lite.json").read_text(encoding="utf-8"))
    extensions = config["jupyter-config-data"].get("federated_extensions", [])
    extension = next((item for item in extensions if item["name"] == KERNEL), None)
    if extension is None or not (output / "extensions" / KERNEL / extension["load"]).is_file():
        raise RuntimeError("JupyterLite did not publish the Pyodide kernel extension.")
    print(f"JupyterLite launch path {args.base_url}lab/index.html?path={NOTEBOOK}")


if __name__ == "__main__":
    main()
