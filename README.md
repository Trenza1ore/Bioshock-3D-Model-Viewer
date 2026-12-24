# BioShock 3D Model Viewer

Unofficial offline WebGL research viewer for the BREW feature-phone port. Compare BMP and OpenGL ES models, textures and experimentally decoded skeletal animations.

## Build locally

Download the [original release builds](https://archive.org/details/bioshock3d_mobile). Requires Python 3, Pillow and a WebGL browser. The ZIP must contain the U350 and VX10000 folders with bio1.dat and bio2.dat.

```sh
python -m pip install Pillow
python build.py "release builds.zip" -o viewer.local.html
```

Open viewer.local.html. Drag to orbit, pinch or scroll to zoom. Animation autoplay and camera follow are enabled by default. See [technical report](TECHNICAL_REPORT.md).

Research preview; browser rendering not independently verified. No original game assets are distributed here. Keep generated HTML local. BioShock belongs to its respective rights holders. No affiliation or endorsement is implied. Source-code licence not yet selected.
