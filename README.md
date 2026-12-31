# Kamnir Block

![Kamnir Block specimen](documentation/specimen.png)

Kamnir Block is an original geometric display typeface by **OSNOVANO Type**. The design combines architectural letterforms, five weights from Light to Black, and Latin and Cyrillic coverage. Development uses procedural vector construction with human art direction and AI-assisted engineering.

Visit [OSNOVANO](https://osnovano.com) for the studio portfolio.

## Build

The active design sources are the Python geometry and feature generator in sources/. Editable UFOs are generated directly from those sources, alongside the TTF and WOFF2 binaries. Each weight is a separate static font; do not interpolate the independently constructed outlines without checking master compatibility.

Install Python 3, GDAL with Python bindings and GEOS support (tested GDAL 3.10.3), then install requirements.txt. Run:

```sh
GITHUB_OWNER=osnovano PYTHON=python3 bash sources/build.sh
```

The script refreshes OFL.txt and binary copyright metadata with the configured repository URL. The default repository owner is osnovano. When building an independently renamed fork, review the family name and copyright metadata before distribution.

## Licensing

The font project is licensed under SIL Open Font License 1.1; see OFL.txt. No Reserved Font Names are specified. The OSNOVANO brand and trademarks are not granted for endorsement of derivative works.

## Status

Version 0.921 is a candidate for submission, not an accepted Google Fonts release. Full Fontspector googlefonts-profile QA and visual review remain necessary.
