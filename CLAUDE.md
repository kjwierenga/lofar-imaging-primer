# LOFAR imaging primer

This project teaches how LOFAR changes visibilities into a radio image. It has an interactive page and a short animation. See `README.md` for the overview.

## Layout

See the README for the file table. Two points that it does not make:

- `index.html` is the whole page in one file: CSS, imaging code (`Core`) and interface code. There is no build step. Edit this file directly.
- The page loads `animation/lofar_imaging.mp4` and `animation/poster.jpg` by relative path.

## Rules that keep the two tools consistent

- `Core` in the HTML and `sim.py` use the same model: 24 core and 14 remote stations (a made-up layout), 128 x 128 pixels, 5 arcsec per pixel. Change both if you change one.
- Visibilities are computed at the centre of each grid cell. Then the dirty image and the dirty beam match exactly. Do not change this without a reason.
- The page and the video must keep saying that the tools simplify the physics. Keep the list in `README.md` and on the page correct.

## Commands

The README has the commands to rebuild the venv and render the video. After a render, copy the result from `animation/media/` to `animation/lofar_imaging.mp4`. Do not commit `animation/media/` or `.venv/`.

Test the imaging code without a browser: put the `Core` block in a file and `require` it in Node. A single point source must give a peak at the right pixel with the right flux.

## Check your work

- Look at a rendered frame or a headless screenshot (`chromium --headless --screenshot`) before you say that a visual change is done.
- Do not trust a facts list from memory. The numbers of stations and the name of the correlator (COBALT) need a check by a human before the talk.

## Writing and licences

- Write README, MAKING_OF and page text in simple technical English (ASD-STE100). Use short sentences and active voice.
- Keep the licence split in `LICENSE.md`: MIT for code, CC BY 4.0 for text and video.
- Commit messages and the trailer follow the global instructions.

## Published copy

GitHub Pages serves the `main` branch from the repository root: https://kjwierenga.github.io/lofar-imaging-primer/. The page is `index.html`. Every file in the repository is also served at its path, so do not add secrets or private notes to this repository. A push to `main` updates the site in about a minute.

The old Claude artifact was removed. Do not publish the page there again.
