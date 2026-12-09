<div align="center">

# Roman Star Explorer

**Wander through six enormous images of the universe. Keep the details that make you stop.**

Local treasure maps · A journey from naked eye to space telescope · Real NASA imagery

[Run locally](#run-it-locally) · [The six fields](#six-fields-to-explore) · [Data downloads](docs/DATA.md) · [Image credits](CREDITS.md)

</div>

![The treasure finder exploring the Carina Nebula, with landmarks, zoom controls, and image selection](docs/images/treasure-finder.jpg)

## A treasure map for enormous images

Roman's images are far too large to explore comfortably in an ordinary photo viewer. This project turns them into places you can wander: pan across a nebula, zoom into a galaxy, follow a visual landmark, or save something curious for another look.

- **Six independent maps**, each with its own tour, landmarks, bookmarks, and export.
- **21 starting points** across the collection, with known objects distinguished from visual features and candidates.
- **Smooth deep zoom** using the matching public STScI image tiles.
- **Personal field notes** saved in your browser. Export a JSON file containing the image identity, tile-manifest URL, pixel coordinates, zoom, and notes.
- **Responsive controls** for a desktop, tablet, or phone.

No account, API key, build step, or hosted application is required. The app runs on your computer. The treasure maps stream public image tiles from STScI; the observing comparison's assets are included and served locally.

## From your eyes to orbit

Start with a faint patch over a synthetic night sky. Move the slider through **naked eye → binoculars → backyard telescope → big ground telescope → Roman → Hubble reference**. Watch a soft concentration of light separate into stars.

| A small patch in a big sky | The same region, much closer |
| --- | --- |
| ![Naked-eye resolution illustration over a synthetic night sky and horizon](docs/images/night-sky.jpg) | ![The Roman image milestone reveals the crowded NGC 1916 star cluster](docs/images/night-sky-zoom.jpg) |

Choose the star cluster NGC 1916, a background galaxy pair, or the S-shaped nebula. **Sky journey** changes framing as you progress; **Fixed close-up** holds the same patch in place so the resolution difference is easier to compare. A Moon-size reference helps give the sky view a sense of scale.

This is an **illustrative resolution comparison**, not a calibrated prediction of what someone would see through an eyepiece. The horizon and surrounding stars are decorative. Brightness, exposure, atmospheric conditions, and spectral response are not simulated. Roman's assigned infrared colors are retained at camera milestones when enabled.

The Hubble step explains the source-image limit and displays no invented extra detail. The comparison currently covers the **Large Magellanic Cloud only**. Full assumptions and sources are available in its **How this works** dialog.

## Run it locally

You need Git, Python 3, and a modern browser. The viewer itself is plain HTML, CSS, and JavaScript; Python only serves the files.

```bash
git clone https://github.com/fixstuff/roman-star-explorer.git
cd roman-star-explorer
python3 -m http.server 8765 --bind 127.0.0.1 --directory treasure-map/dist
```

Open:

- **Treasure finder:** <http://localhost:8765/>
- **Night-sky journey:** <http://localhost:8765/observe.html>

On Windows, use `py -m http.server ...` if `python3` is unavailable. Open the HTTP address rather than double-clicking the HTML file, because the map loads JSON files with `fetch`.

The bundled viewing images are enough to run the comparison. **You do not need to download the giant TIFFs or spectroscopy data to try the project.** Bookmarks belong to the browser and origin where you create them; export them before clearing browser storage or changing hosts.

## Six fields to explore

| Field | Some things to look for | Open after starting the local server |
| --- | --- | --- |
| Large Magellanic Cloud | NGC 1916, the violet S, background galaxies | [LMC](http://localhost:8765/?image=lmc) |
| Carina / Gum 31 | Bright rims, dark branching shapes, a blue hollow | [Carina](http://localhost:8765/?image=carina) |
| Fornax A / NGC 1316 | The central glow and faint outer structure | [Fornax A](http://localhost:8765/?image=fornax) |
| Abell 3128 | Extended galaxies among sharp foreground points | [Abell 3128](http://localhost:8765/?image=abell) |
| Milky Way center | Crowded stellar fields and dark lanes | [Galactic center](http://localhost:8765/?image=milky-way) |
| Orion Nebula / M42 | Bright central structure and warm-colored knots | [Orion](http://localhost:8765/?image=orion) |

The additional five maps start with **three visually selected landmarks each**. These descriptions are viewing prompts, not catalog identifications, redshift measurements, or discovery claims. The original LMC map has six starting points. Black edges in the mosaics mark image coverage.

![Abell 3128 in the treasure finder, showing galaxies throughout the field](docs/images/galaxy-treasure-map.jpg)

## Data and artifacts

The repository includes the app, small overview images, viewing cutouts, screenshots, landmark coordinates, and reproducibility scripts. Large science files are **linked, not uploaded**.

**[Data download guide →](docs/DATA.md)** links all six NASA image releases, their original image downloads, and the Roman spectroscopy archive. The Abell 3128 file index provides individual archive URLs, byte sizes, and recorded SHA-256 hashes for 972 products.

The spectroscopy work is a separate part of the project: dispersed detector data are not extracted one-dimensional spectra or a distance catalog. A distance-based 3D viewer is an idea for future work, not an implemented feature.

## Project layout

```text
treasure-map/
  dist/                  Ready-to-run static app and viewing assets
    index.html           Six-field treasure finder
    observe.html         LMC observing comparison
    images.json          Tile sources and dimensions for each field
    fields/              Starting points for the five additional fields
  scripts/               Rebuild overviews and viewing cutouts
data/                    Image links and spectroscopy URL/checksum index
spectroscopy/abell_3128/  Optional full-data downloader and archive selection metadata
docs/                    Download guide, development notes, screenshots
```

See [development and reproduction notes](docs/DEVELOPMENT.md) to regenerate viewing assets or run the optional spectroscopy download. No large downloads run when you start the viewer.

## Credits and licensing

Image credit: **NASA, STScI, Caltech/IPAC**. Full processing credits, provenance, and source links are in [CREDITS.md](CREDITS.md). This is an independent educational project; it is not an official NASA application or an endorsed service.

Original application code is available under the [MIT license](LICENSE). Astronomical imagery retains its source terms; the MIT license does not relicense those images. The vendored OpenSeadragon viewer retains its [BSD license](treasure-map/dist/assets/OpenSeadragon-LICENSE.txt).
