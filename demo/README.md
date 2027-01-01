# Rendering the assembly guide

## README illustrations

Run `blender -b --factory-startup -P scripts/readme_studio.py` from the repository root after building the labeled assemblies. This creates the transparent stack and the three-height comparison in `renders/guide`. The cover uses the actual shelf meshes and simplified jewel cases with fictional album titles. Open [cover.html](cover.html) in a browser with the bundled fonts loaded. Capture the `main` element at 1600 × 740 as `cover.jpg` and the `section` element at 1600 × 198 as `labels.jpg`. The contact sheet brightens the three Blender details to make the recesses visible at small sizes.

## Assembly film

The animation uses the nine standard parts, three alternate ring STLs and the two narrower Blu-ray shelves at their actual scale. Blue highlights moving parts. The original base shot shows the assembled outer ring meeting the hub, with the six sectors already joined. Cases are dimensioned boxes with artwork from the project. The alternate 540 mm base appears from 8 to 12 seconds. The rest of the film shows the 400 mm base and 44 shelves (32 CD, six DVD and six dedicated Blu-ray shelves). It illustrates placement and does not simulate the force needed to seat a joint.

Use Node.js, uv, FFmpeg and the Chrome build supported by HyperFrames. Start in the repository root. The artwork script uses macOS fonts where available.

```sh
uv run --with pillow python scripts/generate_cd_artwork.py
cd demo
npm ci
node prepare.mjs
uv run --with numpy python score.py
ffmpeg -y -i build/score.wav -af loudnorm=I=-16:TP=-1.8:LRA=8 -ar 48000 build/audio.wav
npx hyperframes check --samples 24 --no-browser-gpu
npx hyperframes render --fps 60 --quality high --chroma-subsampling 444 --workers 4 --no-browser-gpu -o build/master.mp4
sh export.sh
```

The local bundle uses Three.js and the GSAP distribution included with HyperFrames. Instrument Serif and Archivo are bundled under the [Instrument Serif](fonts/OFL-InstrumentSerif.txt) and [Archivo](fonts/OFL-Archivo.txt) Open Font Licenses. The timeline and mastering workflow follows [Adam Nolle’s design skills](https://github.com/AdamNolle/my-skills) and [Aitor Argomaniz’s video studio](https://github.com/aaitor/skill-video-studio). The score is synthesized locally.

## Offline 3D viewer

Run `npm ci` and `node build-viewer.mjs` in this directory to regenerate [empty-rack.html](../renders/empty-rack.html). The viewer embeds the STL meshes, Three.js, Instrument Serif and their licenses. Download the HTML file and open it locally in a WebGL-capable browser. Drag to orbit, Shift-drag to pan and scroll to zoom. The two menus switch the base and shelves.
