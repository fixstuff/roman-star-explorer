# Development and reproduction

The viewer has no build step or JavaScript package installation. Serve
`treasure-map/dist` as described in the main README. Data-source definitions
are in `images.json`; landmark coordinates are in `finds.json` and `fields/`.

## Optional Python tools

Use Python 3.12 or newer for all optional tools. The spectroscopy downloader
uses POSIX file locking (Linux, macOS, or WSL).

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-tools.txt
```

To recreate the additional five overviews and their landmark thumbnails:

```bash
python treasure-map/scripts/build_field_overviews.py
python treasure-map/scripts/build_field_finds.py
```

This fetches only low-resolution public image tiles, not the giant TIFFs. The
landmark coordinates are editorial viewing selections, not catalog matches.

To regenerate LMC derivatives, obtain the exact TIFF specified in
[DATA.md](DATA.md), put it in the repository root, and run:

```bash
python treasure-map/scripts/extract_regions.py
python treasure-map/scripts/build_observing_assets.py
```

These scripts read the source's compressed strips and validate its expected
TIFF layout. They write JPEG viewing derivatives and leave the source unchanged.
They are specific to this TIFF layout, not universal TIFF readers.

## Optional spectroscopy download

This command downloads about **69.26 GB**, so it is separate from starting or
building the app:

```bash
python spectroscopy/abell_3128/download_full_grism.py
```

The downloader uses the bundled public archive inventory and visit selection,
resumes partial transfers, verifies product sizes/signatures and ASDF checksums,
and writes a new manifest with SHA-256 hashes. Completed data, progress files,
and logs are ignored by Git. Check that the final state is `complete` with
972 verified files and no errors. Archive interfaces and the saved inventory
may evolve; consult the linked STScI documentation if a transfer fails.

The checked-in `data/abell-3128-files.csv` records hashes from the project's
verified original download and can be used for independent comparison.

## Browser checks

The release is checked in Chrome for all six maps, tile dimensions and formats,
landmark navigation, per-image bookmark isolation, save/delete/export, and
mobile width. The observing comparison is checked for its image-detail ceiling,
mode changes, local assets, and all three targets. The sky and treasure-map
screenshots in `docs/images/` are real browser captures.

The original LMC storage key is intentionally preserved. Exported positions
refer to the displayed tile pyramid; they are not celestial coordinates.
The Milky Way pyramid is larger than the earlier local TIFF, so do not reuse
those pixel coordinates on that TIFF without a transform.

## Hosting

The repository provides a local application. It contains no deployment
workflow or GitHub Pages setup. Scientific source downloads and STScI zoom
tiles are external resources. The observing page's images, scripts, and styles
are bundled and work without an external asset request.
