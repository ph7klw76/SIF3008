"""Build the exchange-interaction notebook at its SIF3008 Pages subpath."""

import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LESSON = Path("docs/magnetism/exchange-interaction-interactive")
NOTEBOOK = "exchange-interaction-lab.ipynb"
KERNEL = "@jupyterlite/pyodide-kernel-extension"
DEFAULT_BASE_URL = f"/SIF3008/{LESSON.as_posix()}/python/"


def kernel_extension():
    spec = find_spec("jupyterlite_pyodide_kernel")
    prefixes = [Path(sys.prefix)]
    if spec and spec.origin:
        prefixes.append(Path(spec.origin).parent.parent)
    for prefix in prefixes:
        extension = prefix / "share" / "jupyter" / "labextensions" / KERNEL
        if (extension / "package.json").is_file():
            return extension
    raise RuntimeError("Install the Pyodide kernel pinned in requirements-pages-lab.txt.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site" / LESSON / "python")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    if not args.base_url.startswith("/") or not args.base_url.endswith("/"):
        parser.error("--base-url must begin and end with '/'.")

    source = ROOT / LESSON / "lab" / NOTEBOOK
    output = args.output_dir.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="exchange-jupyterlite-", dir=output.parent) as temp:
        staging = Path(temp)
        contents = staging / "files"
        contents.mkdir()
        shutil.copyfile(source, contents / NOTEBOOK)
        (staging / "jupyter_lite_config.json").write_text(json.dumps({
            "LiteBuildConfig": {
                "ignore_sys_prefix": True,
                "federated_extensions": [str(kernel_extension())],
            },
        }), encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "jupyterlite_core", "build", "--no-sourcemaps",
             "--lite-dir", str(staging), "--contents", str(contents),
             "--output-dir", str(output), "--base-url", args.base_url],
            cwd=staging, check=True,
        )

    if (output / "files" / NOTEBOOK).read_bytes() != source.read_bytes():
        raise RuntimeError("The browser notebook differs from its source.")
    print(f"JupyterLite launch path {args.base_url}lab/index.html?path={NOTEBOOK}")


if __name__ == "__main__":
    main()
