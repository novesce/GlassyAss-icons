#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Archive I/O for the GNU23 mapping. No network, APK code or app storage."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

BASE = "4277bc59ea16beb9d4e24d94223907b3acc14aa5fb1b3410ccd722a940cbff8d"
DENSITY = "c3c9588e85fc12dbdfdafc2424dcce79502a2bfbb945347ee71d2232bc8350ce"
ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_zip(path, entries):
    # A fixed timestamp, platform, mode and stored bytes give stable archive pins.
    with zipfile.ZipFile(path, "x") as archive:
        for name, data in entries:
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)


def make(base, density, rows, out):
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    (out / "LICENSE.txt").write_bytes(base.read("assets/LICENSE.txt"))
    packs = {}
    for line in rows.splitlines():
        pack, title, kind, key, split, path = line.split("\t")
        data = (density if int(split) else base).read(path)
        if kind == "model":
            models = json.loads(data)
            if len(models) != 60 or len({i["id"] for i in models}) != 60:
                raise ValueError("Unexpected preset list")
            for model in models:
                del model["wallpaper"], model["updatedTime"]
            data = json.dumps(models, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":")).encode()
            if b"://" in data:
                raise ValueError("External resource in model")
        packs.setdefault((pack, title, kind), []).append((Path(path).name, data))

    catalog = ["id\ttitle\tkind\tfiles\tbytes\tsha256"]
    pins = ["// Generated from verified input archives by tools/create.py",
            "// SPDX-License-Identifier: GPL-3.0-only"]
    for (pack, title, kind), entries in packs.items():
        path = out / (pack + ".zip")
        write_zip(path, entries)
        digest = sha(path)
        size = path.stat().st_size
        catalog.append(f"{pack}\t{title}\t{kind}\t{len(entries)}\t{size}\t{digest}")
        pins.append(f'{{"{pack}", "{digest}", {size}}},')
    (out / "catalog.tsv").write_text("\n".join(catalog) + "\n")
    (out / "mapping.tsv").write_text("id\ttitle\tkind\tkey\tdensity_split\tpath\n" + rows)
    (out / "theme_pack_pins.inc").write_text("\n".join(pins) + "\n")

    # Baked screens and demo cards lack usable app layers. Preserve separately
    # for local comparison, never list them as installable themes.
    refs = ["assets/obd6/theme_" + n + ".webp" for n in
            ("default", "dreamy", "lamplight", "midnight", "noir", "pastel")]
    refs += ["res/drawable-nodpi-v4/home_tour_theme_" + n + ".webp" for n in
             ("gold", "noir", "pink", "snow", "space")]
    refs += ["res/drawable-nodpi-v4/" + n + ".webp" for n in
             ("super_intro_themes_screen", "super_intro_theme_icons", "super_intro_home_icons",
              "start_heads_up_default_wall")]
    refs += ["res/drawable-xxhdpi-v4/" + n for n in
             ("theme_obd_1.webp", "theme_obd_2.webp", "theme_obd_3.webp",
              "default_theme_widget_large.webp", "default_theme_widget_medium.jpg",
              "default_theme_widget_small.jpg", "theme_default_thumb.png",
              "icon_pack_default_thumb.png")]
    write_zip(out / "reference.zip", [(n, base.read(n)) for n in refs])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apks", type=Path, help="Folder containing base.apk and split_config.xxhdpi.apk")
    parser.add_argument("output", type=Path, help="New local directory, never an existing one")
    parser.add_argument("--launcher", type=Path, default=ROOT.parent.parent / "GlassyAss")
    args = parser.parse_args()
    os.umask(0o077)
    base = args.apks / "base.apk"
    density = args.apks / "split_config.xxhdpi.apk"
    if sha(base) != BASE or sha(density) != DENSITY:
        parser.error("Expected the matching 1.0.1 (9) base and xxhdpi split")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "manifest"
        native = args.launcher.resolve() / "native"
        subprocess.run([os.environ.get("CC", "gcc"), "-std=gnu23", "-Wall", "-Wextra", "-Werror",
                        "-I", native, "-include", native / "gnu23.h",
                        native / "theme_pack.c", ROOT / "tools/manifest.c", "-o", exe], check=True)
        rows = subprocess.check_output([exe], text=True)
    with zipfile.ZipFile(base) as a, zipfile.ZipFile(density) as b:
        make(a, b, rows, args.output)


if __name__ == "__main__":
    main()
