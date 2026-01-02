## rgn_watermarker

Script used to simply add an image overlay to the corner of an image. Useful for batch image production for artists or other such needs.

This is effectively a toy script, but should be safe to use as overwriting won't happen unless explicitly requested with `--overwrite`. Also allows an SVG for either base or overlay layers. However, please use caution as all contigencies haven't been tested.

### Dependencies

- cairosvg (SVG Parsing)
- pillow  (Image Compositing)
- pyyaml (For stdout > stdin chained workflows)
- pipx (For installation)


### How to use

Install this package by navigating to this repository and running the following command:

```bash
pipx install .
```

This should install the CLI application `rgn_watermarker`, which can be used like so:

```bash
rgn_watermarker -i /home/eoin/Projects/3D/artworks/2025-testproj/mediakit00.png -w /home/eoin/Projects/2D/2025-signature-stamp-light-left.png --position downleft --preview
```

This will preview the output without saving it permenantly. When you're happy with the results, you can save it to a file like so:

```bash
rgn_watermarker -i /home/eoin/Projects/3D/artworks/2025-testproj/mediakit00.png -w /home/eoin/Projects/2D/2025-signature-stamp-light-left.png --position downleft -o ~/Downloads/somefile.png
```

You can additionally chain multiple of these commands together to combine watermarks (for multiple corners of the screen). For example:

```bash
rgn_watermarker -i /home/eoin/Projects/3D/artworks/2025-testproj/mediakit00.png -w /home/eoin/Projects/2D/2025-signature-stamp-light-left.png --stdout | rgn_watermarker --stdin -w ~/Projects/2D/2025-signature-stamp-light-right.png --position downright --preview
```

This combines a lower-left and lower-right watermark together, for multiple graphics overlayed.


### Roadmap
- [ ] Add a simple padding option to move images away from the borders of the base image.
- [ ] Would like to integrate Krita or the creation of Krita related files for more complex file needs (effectively would remove the dependency on Pillow)
  - [ ] With the above handled, would love to also allow using a krita file as a template for more complex operations. 
