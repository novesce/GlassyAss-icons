#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Prepare a clean directory of images and offline icon styles. Never call GitHub or push a branch."""
import csv
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "packs"
RELEASE = ROOT / "local/optional-v1"
PUBLIC = {"presets", "wallpapers", "backgrounds", "flat", "round", "classic", "classic-round", "gold-glass",
          *(f"intro-{i}" for i in range(10))}


def stage(packs, destination):
    if destination.exists():
        raise FileExistsError(f"Use an empty target. Already staged in {destination}")
    with (packs / "catalog.tsv").open() as f:
        reader = csv.DictReader(f, delimiter="\t")
        entries = [row for row in reader if row["id"] in PUBLIC]
    if {row["id"] for row in entries} != PUBLIC or len(entries) != len(PUBLIC):
        raise ValueError("Unexpected release catalog")
    with (packs / "mapping.tsv").open() as f:
        mapping = list(csv.DictReader(f, delimiter="\t"))
    destination.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        out = Path(tmp)
        for row in entries:
            name = row["id"] + ".zip"
            data = (packs / name).read_bytes()
            if sha256(data).hexdigest() != row["sha256"] or len(data) != int(row["bytes"]):
                raise ValueError(f"Archive changed: {name}")
            path = out / name
            path.write_bytes(data)
            names = [Path(m["path"]).name for m in mapping if m["id"] == row["id"]]
            with zipfile.ZipFile(path) as z:
                if z.namelist() != names or len(set(names)) != int(row["files"]):
                    raise ValueError(f"Unexpected members: {name}")
                for key in names:
                    b = z.read(key)
                    if row["id"] == "presets":
                        models = json.loads(b)
                        fields = {"id", "name", "style", "background", "foreground", "overlay",
                                  "ambient", "glossyLight", "rotateHorizontally", "rotateVertically"}
                        if (names != ["model.json"] or len(models) != 60 or b"://" in b
                                or len({m["id"] for m in models}) != 60
                                or any(set(m) != fields for m in models)):
                            raise ValueError("Invalid visual presets")
                        continue
                    if not ((key.endswith(".png") and b.startswith(b"\x89PNG\r\n\x1a\n"))
                            or (key.endswith(".webp") and b[:4] == b"RIFF" and b[8:12] == b"WEBP")
                            or (key.endswith(".jpg") and b.startswith(b"\xff\xd8\xff"))):
                        raise ValueError(f"Unexpected image: {name}/{key}")
        with (out / "catalog.tsv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=reader.fieldnames, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(entries)
        out.rename(destination)


if __name__ == "__main__":
    stage(PACKS, RELEASE)
    print(f"Packs and release catalog staged in {RELEASE}")
