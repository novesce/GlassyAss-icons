# Optional themes and icons

Open **Themes → Optional themes & icons** in GlassyAss. Choose a pack to download and preview it, then apply the item you want. You can also import one ZIP from the [optional release](https://github.com/novesce/GlassyAss-icons/releases/tag/optional-v1). The launcher checks its entire contents against a pinned digest before opening it.

| Pack | What you can use |
| --- | --- |
| wallpapers | Eight starter wallpapers, the default wallpaper and a background |
| backgrounds | Three additional introductory wallpapers |
| gold-glass | Four original glass tiles for Camera, Messages, Music and Weather (sun) from the welcome artwork |
| flat, round, classic, classic-round | 27, 26, 27 and 22 icons respectively for matching app roles |
| intro-0 through intro-9 | A wallpaper with a sample strip of icons and a widget preview. Only the wallpaper is applied. The samples are flattened pictures and have no individual app bindings. |
| presets | 60 visual styles for rendering icons. Some original effects are approximated. |

The default adaptive layers and live clock are in [v1](https://github.com/novesce/GlassyAss-icons/releases/tag/v1). That release remains the target of the original automatic download. Preview names are descriptive. Artwork and visual styles from Super Launcher OS 1.0.1 (9) belong to AppsGenz and their respective owners. Artwork is separate from the GPL-licensed code. No APK, executable, account data, remote wallpaper URLs or update timestamps are included in these optional packs.

## Reproducibility

[Mapping](mapping.tsv) lists the source paths and roles. With matching local input files, Python 3.11+, GCC with GNU23 and the GlassyAss launcher source, run these commands from this repository's root. Both output directories must be new.

```sh
python3 optional/tools/create.py /path/to/inputs optional/packs --launcher ../GlassyAss
python3 optional/tools/stage.py
cmp optional/catalog.tsv optional/local/optional-v1/catalog.tsv
cmp optional/mapping.tsv optional/packs/mapping.tsv
cmp ../GlassyAss/native/theme_pack_pins.inc optional/packs/theme_pack_pins.inc
```

The builder checks the base and xxhdpi split digests. The staging script verifies each archive and writes only the 18 listed ZIPs and catalog. Other comparison files remain local.
