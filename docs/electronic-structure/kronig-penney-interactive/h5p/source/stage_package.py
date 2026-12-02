"""Stage the checked native package in Lumi's filesystem layout."""

from argparse import ArgumentParser
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def stage(package, output):
    with ZipFile(package) as source:
        for entry in source.infolist():
            name = PurePosixPath(entry.filename)
            if entry.is_dir():
                continue
            if name.is_absolute() or ".." in name.parts or "\\" in entry.filename:
                raise ValueError(f"Unexpected H5P path: {entry.filename}")
            if name.parts[0] == "content":
                target = output / "content-storage" / "1" / Path(*name.parts[1:])
            elif name == PurePosixPath("h5p.json"):
                target = output / "content-storage" / "1" / name
            else:
                target = output / "libraries" / Path(*name.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read(entry))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    stage(args.package, args.output)
