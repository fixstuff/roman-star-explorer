# Original data downloads

The full TIFFs and calibrated spectroscopy products are not stored in this
repository. The viewing assets already included are sufficient to run the app.

## Image releases

Use the NASA release pages to choose a resolution and download the original
image. The direct links below are the source URLs recorded with this project's
image catalog. A release can offer multiple crops and resolutions: the direct
source and a locally resized copy need not have identical dimensions.

| Image | Official release and download choices | Recorded TIFF source |
| --- | --- | --- |
| Large Magellanic Cloud | [NASA release](https://science.nasa.gov/asset/roman/large-magellanic-cloud/) | [TIFF source](https://mast.stsci.edu/api/latest/Download/file?uri=mast:OPO/product/STSCI_PR_2026-210/STSCI-R-p26210a-f-52205x31171.tif) |
| Carina · Gum 31 | [NASA release](https://science.nasa.gov/asset/roman/carina-nebula-complex/) | [TIFF source](https://mast.stsci.edu/api/latest/Download/file?uri=mast:OPO/product/STSCI_PR_2026-211/STSCI-R-p26211a-f-45680x28406.tif) |
| Fornax A · NGC 1316 | [NASA release](https://science.nasa.gov/asset/roman/fornax-a/) | [TIFF source](https://stsci-opo.org/STScI-01M8Y1V1EBPRWVPPYJY7SAEM2R.tif) |
| Abell 3128 | [NASA release](https://science.nasa.gov/asset/roman/abell-3128/) | [TIFF source](https://stsci-opo.org/STScI-01M8YCXYS2KYJ0CFV8WKFYFABD.tif) |
| Milky Way center | [NASA release](https://science.nasa.gov/asset/roman/galactic-center/) | [TIFF source](https://mast.stsci.edu/api/latest/Download/file?uri=mast:OPO/product/STSCI_PR_2026-209/STSCI-R-p26209a-f-112072x109679.tif) |
| Orion Nebula · M42 | [NASA release](https://science.nasa.gov/asset/roman/orion-nebula/) | [TIFF source](https://mast.stsci.edu/api/latest/Download/file?uri=mast:OPO/product/STSCI_PR_2026-208/STSCI-R-p26208a-f-55320x57844.tif) |

The [image catalog](../data/image_catalog.csv) records the original local image
sizes and provenance. Map coordinates instead use the exact public tile-pyramid
dimensions in [images.json](../treasure-map/dist/images.json). In particular,
the Milky Way map is 97,501 × 107,819 pixels; the earlier local TIFF is roughly
half that resolution. Do not transfer coordinates between differently sized or
cropped versions without an explicit transform.

For the LMC regeneration scripts, download the 52,205 × 31,171 TIFF and name it
`Roman_Large_Magellanic_Cloud_Bar.tif` in the repository root. The ignored TIFF
is about 2.84 GB. Original images are provided by NASA/STScI; availability and
archive URLs may change.

## Abell 3128 spectroscopy

- [MAST Roman archive](https://mast.stsci.edu/search/ui/#/roman)
- [Commissioning image-mosaic datasets and grism visit information](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets)
- [Roman data access FAQ](https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq)
- [Individual file download links and recorded SHA-256 hashes](../data/abell-3128-files.csv)

The selected program 1061 GRISM collection contains **324 calibrated L2 detector
images, 324 WCS products, and 324 previews**: 972 files totaling
**69,263,931,394 bytes (69.26 GB)**. The local collection was verified against file
sizes, SHA-256 digests, and ASDF internal checksums on 2026-12-09. The public file
index records that collection; it is not a claim that files were downloaded
or verified on a new user's machine.

These ASDF products contain dispersed detector observations and coordinate
information. They are **not extracted 1D spectra, redshifts, or distances**.
Source matching, spectral extraction, contamination treatment, and scientific
validation remain separate work.

The optional downloader and its saved public archive selection metadata live
in `spectroscopy/abell_3128/`. See [development notes](DEVELOPMENT.md) for the
explicit command that downloads the collection. Nothing downloads it on app
startup.
