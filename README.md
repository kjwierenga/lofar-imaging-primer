# How LOFAR makes an image

This repository has two teaching tools. They explain how LOFAR changes visibilities into a radio image. Use them to prepare an audience for a talk.

**[Open the live simulator](https://kjwierenga.github.io/lofar-imaging-primer/)**

## The pipeline in short

1. The sky sends radio waves to the LOFAR stations.
2. Each station adds the signals of its antennas. The result is one signal per station.
3. The correlator multiplies the signals of each pair of stations. The result is a visibility. A visibility is one Fourier component of the sky.
4. AOFlagger marks bad data (RFI).
5. Calibration removes errors from the instrument and the ionosphere.
6. Gridding puts the visibilities on a regular (u,v) grid.
7. An inverse Fourier transform gives the dirty image and the dirty beam.
8. CLEAN removes the effect of the dirty beam. The result is the clean image.
9. Self-calibration uses the CLEAN model to calibrate again. Steps 5 to 8 repeat.

## Watch the animation

https://github.com/user-attachments/assets/588c86ad-a7e3-4e6c-8aaf-65ccc76e287c

The video is 2 min 36 s long and has no sound. The text on the screen is in simple English. The presenter can add the speech. The file is `animation/lofar_imaging.mp4`.

The animation has seven short parts:

| Part | Time | Idea |
| --- | --- | --- |
| Title | 0:00 | |
| 1. Many small telescopes | 0:05 | A 1 arcsecond image needs a 400 km dish. Many stations replace it. |
| 2. Two stations make one number | 0:25 | A pair of stations gives one visibility. A long baseline sees small details. |
| 3. The (u,v) plane | 1:00 | The Earth turns. Each baseline draws an arc. |
| 4. Flag and calibrate | 1:25 | RFI is removed. Phase errors are corrected. |
| 5. Grid and Fourier transform | 1:45 | The dirty image is the sky convolved with the dirty beam. |
| 6. CLEAN | 2:05 | The side lobes go. The model grows. |
| 7. Self-calibration | 2:25 | The model goes back into calibration. |

The times are approximate.

## Try the interactive page

![The simulator: settings on the left and six screens on the right, from the station map to the clean image](docs/simulator.png)

Open the [live page](https://kjwierenga.github.io/lofar-imaging-primer/), or open `index.html` in a browser. It needs an internet connection only for the fonts. It works without them.

- Click a step to read what it does.
- Change the settings in the simulator. You can change the sky, the stations, the observing time, the weighting, the noise, the phase errors and the CLEAN iterations.
- Press Play to see the Earth turn and fill the (u,v) plane.

## What the tools simplify

- The station layout is made up. It is similar to LOFAR, but it is not the real map.
- The sky is flat. The model has no w-term and no station beam.
- Gridding uses the nearest cell. Real imagers use convolution kernels or Image Domain Gridding (IDG).
- CLEAN is the Högbom version. The clean beam is circular.
- The animation does not simulate flagging and calibration. It only shows the idea.

## Files

| File | What it is |
| --- | --- |
| `index.html` | An interactive page. It shows the pipeline and has a simulator. |
| `animation/lofar_imaging.mp4` | The animation (2 min 36 s, 1080p, 30 fps). It has no sound. |
| `animation/lofar_imaging.py` | The Manim scene that makes the animation. |
| `animation/sim.py` | A small numerical model. The animation uses it to draw real data. |
| `animation/requirements.txt` | The Python packages for the animation. |
| `docs/simulator.png` | A screenshot of the simulator. |
| `MAKING_OF.md` | How Claude helped to make the page and the video. |
| `aidecl.yaml` | The declaration of how AI was used in this project. |
| `CITATION.cff` | How to cite this work. GitHub shows a "Cite this repository" button. |
| `CLAUDE.md` | Rules for future Claude Code sessions in this project. |
| `LICENSE.md` | Which licence covers which file. |

## Render the animation again

You need Python 3.10 or newer and `ffmpeg`. You do not need LaTeX.

```bash
python3 -m venv .venv
.venv/bin/pip install -r animation/requirements.txt
cd animation
../.venv/bin/manim -r 1920,1080 --fps 30 lofar_imaging.py LofarImaging
```

The video appears in `animation/media/videos/lofar_imaging/1080p30/`. Add `-ql` for a fast low-quality preview.

## Read more

- [LOFAR School 2021: wide-field imaging (archived copy)](https://web.archive.org/web/20240330053126/https://www.astron.nl/lofarschool2021/Documents/T3_Wide_fielf_imaging.pdf)
- [LOFAR School 2016: Offringa on WSClean (archived copy)](https://web.archive.org/web/20171206004407/http://www.astron.nl/lofarschool2016/Documents/Wednesday/Offringa.pdf)
- [LoLSS I: survey description](https://arxiv.org/abs/2102.09238)
- [A graphical tool for demonstrating radio interferometry](https://arxiv.org/abs/1211.0228)

## Licence

The code uses the MIT licence. The text and the video use CC BY 4.0. See [LICENSE.md](LICENSE.md) for details.
