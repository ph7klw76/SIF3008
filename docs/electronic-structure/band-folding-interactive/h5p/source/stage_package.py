"""Extract the checked native package into Lumi filesystem storage."""

from argparse import ArgumentParser
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def stage(package, root):
    with ZipFile(package) as source:
        for name in source.namelist():
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or "\\" in name:
                raise ValueError(f"Unexpected package path: {name}")
            if name.endswith("/"):
                continue
            if name in ("h5p.json", "content/content.json"):
                target = root / "content-storage" / "1" / path.name
            else:
                target = root / "libraries" / Path(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read(name))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    stage(args.package, args.staging)
