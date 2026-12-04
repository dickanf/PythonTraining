# Python Programming 123

A static training hub with nine PDF guides, a starter worksheet, and the interactive Python Dry Run Lab.

Open `index.html` to browse the training materials. The lab is available at `dry-run/index.html`.

The GitHub Pages site publishes from the root of `main`.

## Weekly lesson preparation

The guessing-game leaderboard lesson uses `operator.itemgetter`. Find it
under **Data Formats and Encoding** on the homepage. New automated lessons
appear under **Python Fundamentals**.

Run the lesson automation from a local scheduler, once daily with overlapping
runs disabled. Choose the date of the first class to automate. The runner
prepares one lesson for the current 7-day interval starting on that date.
It skips intervals already linked from the homepage.

```powershell
python lesson_automation.py --first-class YYYY-MM-DD -- path-to-local-agent
```

Supply an offline agent executable that reads one JSON request from standard
input and writes its response to standard output. Each request contains a
`role`, an `instruction`, and a `context`. The planner returns text, the
writer returns a JSON draft, and the reviewer returns `APPROVED` or feedback.
A successful run adds the worksheet and links it from the local homepage.

Run the checks with `python -B -m unittest -v`.

## Training videos

Each topic under **Training materials** has a **Watch training** player with
English narration and optional captions. These are short companions to the
original guides and worksheets. Open the linked lesson for the full material.

To rebuild the videos on Windows, use the neighbouring OpenMontage checkout
with its Python virtual environment, FFmpeg, and the Piper `en_US-lessac-medium`
voice installed. From the PythonTraining checkout:

```powershell
$montage = (Resolve-Path ../openmontage).Path
$env:Path = "$montage\.venv\Scripts;$env:Path"
& "$montage\.venv\Scripts\python.exe" video_lessons/render_lessons.py --skip-existing
```

The first run of voice setup uses OpenMontage's virtual environment.
Run `python -m piper.download_voices --download-dir .venv/models en_US-lessac-medium`
from the OpenMontage folder with that environment active. Videos render locally.
`video_lessons/lessons.json` contains the lesson scripts and source references.

### Animated whiteboard lessons

Use **Watch whiteboard** to play an animated worked example from the class
material, with English narration, marker sounds, and
burned-in captions. A separate WebVTT caption file is available for each video.

On Windows, use the neighbouring Lemo-Opuscar checkout with its core Chromium
renderer set up. Put Node, FFmpeg (with libass), and FFprobe on PATH. Install
NumPy in the Python environment and enable the Microsoft Hazel Desktop voice.

```powershell
python video_lessons/render_whiteboard.py --lesson guessing-game-lesson-plan
```

The command adds a separate `*-whiteboard.mp4` and `*-whiteboard.vtt` under
`training_material/videos`. Use `--revision v2` to generate another version
alongside an existing export. The renderer checks the uncaptioned picture for
blank frames and static holds of six seconds or more before publishing.

For another topic, add a folder under `video_lessons/whiteboard/<lesson-id>`.
Start from the class PDF and write and review the shot plan in `TREATMENT.md`.
Use `board.json` for a three-panel sequence or `film.js` for a custom timed
board and camera. Each lesson also has narration windows and caption text in
`script.json` and music cues in `score.json`. Add the new video to the corresponding homepage card
after reviewing the export.
