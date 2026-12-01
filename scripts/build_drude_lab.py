"""Build the Drude notebook as a JupyterLite app at its GitHub Pages subpath."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
LESSON = Path("docs/electronic-structure/drude-interactive")
NOTEBOOK = "drude-lab.ipynb"
DEFAULT_BASE_URL = f"/SIF3008/{LESSON.as_posix()}/python/"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "_site" / LESSON / "python")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args()
    if not args.base_url.startswith("/") or not args.base_url.endswith("/"):
        parser.error("--base-url must begin and end with '/'.")

    source = ROOT / LESSON / "lab" / NOTEBOOK
    output = args.output_dir.resolve()
    with TemporaryDirectory(prefix="drude-jupyterlite-") as temp:
        staging = Path(temp)
        contents = staging / "files"
        contents.mkdir()
        shutil.copyfile(source, contents / NOTEBOOK)
        subprocess.run(
            [sys.executable, "-m", "jupyterlite_core", "build", "--lite-dir", str(staging),
             "--contents", str(contents), "--output-dir", str(output), "--base-url", args.base_url],
            cwd=staging,
            check=True,
        )

    if not (output / "lab" / "index.html").is_file() or (output / "files" / NOTEBOOK).read_bytes() != source.read_bytes():
        raise RuntimeError("The JupyterLite build did not publish the source notebook and launch page.")
    index = json.loads((output / "api" / "contents" / "all.json").read_text(encoding="utf-8"))
    if not any(item["path"] == NOTEBOOK for item in index["content"]):
        raise RuntimeError("The notebook is missing from the JupyterLite content index.")
    print(f"JupyterLite launch path {args.base_url}lab/index.html?path={NOTEBOOK}")


if __name__ == "__main__":
    main()
