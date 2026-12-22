# Making of

This file explains how Claude Code (Claude) helped to make the demo page and the video. It is honest about what Claude did, what the human did, and what nobody checked.

## Models used

Claude Code ran with Claude Sonnet 5.5 (`claude-sonnet-5-5`) for almost all turns. Claude Opus 5.5 (`claude-opus-5-5`) answered a few turns. This comes from the saved session logs of the later work on the repository. The logs of the first sessions are not available, so the model for the first page and the video is not recorded.

## Who did what

The human set the goal and made the decisions:

- The goal: help the audience of a LOFAR talk to understand quickly how LOFAR makes an image.
- The choices: a diagram and an interactive demo, then a 3Blue1Brown-style video, then these documents.
- The style rules: simplified technical English (ASD-STE100, about 80%) for text that goes into documents.
- The review: the human looks at the results and takes responsibility for them.

Claude did the research, the design, the code, the tests and the first draft of every text.

## Step 1: Explain, then look for existing material

The first question was a plain explanation of how LOFAR visibilities become an image. Claude answered from its own knowledge. Then the human asked for an existing visualisation.

Claude searched the web twice. It found lecture slides (LOFAR School), a pipeline paper, and teaching tools such as APSYNSIM. It did not find one clear picture that fits a short talk. So Claude said this, listed the sources, and offered to build one.

## Step 2: The demo page

Claude built the page in three parts: the HTML and CSS, the imaging engine and the user interface code. It joined them into one file.

1. **The imaging engine first.** Claude wrote the physics code before the page. It makes visibilities from a model sky, grids them, does an inverse FFT, and runs CLEAN.
2. **A test in Node.** Claude put a single point source in the sky and checked the result. The peak must be at the right pixel and have the right flux. It was. The run time was also short enough for sliders (tens of milliseconds).
3. **The page around it.** The diagram, the controls and the six screens.
4. **A look at the result.** Claude made a screenshot with headless Chromium and looked at it. It found three problems: a label that said "NaN", a purple background in the images, and sky lobes that were too faint. It fixed them and looked once more.
5. **Publishing.** Claude published the page as a private artifact. The human can share it.

Some design choices came from the physics. The visibility is computed at the centre of each grid cell. Then the dirty beam and the dirty image match exactly, and CLEAN behaves well. This is a simplification of real gridding.

## Step 3: The video

The human asked for a 3Blue1Brown-style animation. That style is made with the Manim library, so Claude used Manim.

1. **Check the tools.** Manim was not installed, and LaTeX was missing. Claude installed Manim in a virtual environment inside the project folder. It wrote all text with `Text()` so LaTeX is not needed.
2. **A numerical model.** Claude wrote `sim.py` with NumPy. The video draws real (u,v) tracks, a real dirty beam and a real CLEAN run, not hand-made pictures. Claude tested the model before it wrote the scenes.
3. **The scenes.** Claude wrote one Manim scene with seven short parts. Each part has a heading and one or two captions.
4. **Render and check.** Claude rendered a fast low-quality version and made a contact sheet of frames. It saw four problems: the wrong default font, a caption on top of the dish, signal graphs over the complex plane, and a label on top of the heading. It fixed them, rendered at 720p, checked again, and then rendered the final 1080p file.

## What Claude did not do

- Claude did not watch the whole video. It looked at still frames only. Timing problems can remain. One example: in part 5, a caption appears a little before the picture that it describes.
- Claude wrote the facts from memory. Examples are the number of stations and the name of the correlator (COBALT). The human must check them before the talk.
- Claude did not test the page on many browsers or phones. It used one headless browser and one screen size.
- The tools simplify the physics. The station map is made up. The sky is flat. There is no w-term and no station beam. The README and the page list these limits.

## What worked well

- **Test the numbers before the picture.** A wrong sign in a Fourier transform gives a picture that looks fine and is wrong. A point-source test finds it in seconds.
- **Keep the physics apart from the interface.** The same idea (grid, transform, CLEAN) is in `core.js` for the page and in `sim.py` for the video. Each can be tested alone.
- **Look at what you made.** Screenshots and contact sheets found problems that the code did not report.
- **Give the style rules once.** The human put the writing rules in a standing instruction file. Claude then applied them to every text without a new request.

## How to repeat this

Start with the audience and the one idea they must take away. Ask Claude to look for existing material first. Ask for a test of the numbers, and then for the visuals. Read the result as a reviewer. Check every fact that you will say aloud.
