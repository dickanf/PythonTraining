"""Render a reviewed PythonTraining whiteboard lesson through Lemo-Opuscar."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from render_lessons import OUTPUT, ROOT

HERE = Path(__file__).resolve().parent / "whiteboard"
FPS = 24


def run(*args, **kwargs):
    return subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def check_video(path, duration):
    probe = run(
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path,
        capture_output=True, text=True,
    )
    report = json.loads(probe.stdout)
    streams = {stream["codec_type"]: stream for stream in report["streams"]}
    video = streams.get("video", {})
    if ((video.get("width"), video.get("height")) != (1920, 1080)
            or video.get("avg_frame_rate") != f"{FPS}/1"
            or "audio" not in streams
            or abs(float(report["format"]["duration"]) - duration) > 2 / FPS):
        raise ValueError("Export must have 1080p picture, narration, and match the storyboard duration.")
    check_motion(path, detect_freeze=False)


def check_motion(path, detect_freeze=True):
    filters = "blackdetect=d=0.25"
    if detect_freeze:
        filters += ",freezedetect=n=-50dB:d=6"
    scan = run("ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an",
               "-vf", filters, "-f", "null", "-", capture_output=True, text=True)
    if "black_start:" in scan.stderr or "freeze_start:" in scan.stderr:
        raise ValueError(f"Blank frames or a static hold of six seconds or more in {path.name}.")


def stage_lesson(lesson, work, library):
    artwork = library / "styles" / "whiteboard" / "demo"
    shutil.copytree(artwork / "engine", work / "engine")
    fonts = work / "fonts"
    fonts.mkdir()
    shutil.copyfile(artwork / "fonts" / "EMSTech.json", fonts / "EMSTech.json")
    for name in ("script.json", "score.json"):
        shutil.copyfile(lesson / name, work / name)
    if (lesson / "film.js").is_file():
        shutil.copyfile(lesson / "film.js", work / "film.js")
    else:
        shutil.copyfile(HERE / "panels.js", work / "film.js")
        shutil.copyfile(lesson / "board.json", work / "board.json")
    shutil.copyfile(HERE / "index.html", work / "index.html")


def publish(final, captions, output, subtitle):
    # Hard links publish complete files on the same volume and fail if the name exists.
    os.link(captions, subtitle)
    try:
        os.link(final, output)
    except OSError:
        subtitle.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson", required=True, help="Reviewed storyboard folder name")
    parser.add_argument("--lemo", type=Path, default=ROOT.parent / "lemo-opuscar")
    parser.add_argument("--revision", help="New output suffix, e.g. v2")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.lesson):
        parser.error("Use a lesson ID containing lowercase letters, digits, and hyphens.")
    if args.revision and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.revision):
        parser.error("Use a revision containing lowercase letters, digits, and hyphens.")
    lesson = HERE / args.lesson
    required = ("TREATMENT.md", "script.json", "score.json")
    if (not all((lesson / name).is_file() for name in required)
            or not any((lesson / name).is_file() for name in ("film.js", "board.json"))):
        parser.error(f"No complete whiteboard storyboard for {args.lesson!r} in {HERE}.")
    suffix = f"-{args.revision}" if args.revision else ""
    stem = f"{args.lesson}-whiteboard{suffix}"
    output, subtitle = (OUTPUT / f"{stem}{ext}" for ext in (".mp4", ".vtt"))
    if output.exists() or subtitle.exists():
        parser.error(f"{stem} already exists. Use --revision to add a separate export.")
    library = args.lemo.resolve()
    render = library / "core" / "render"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".whiteboard-", dir=OUTPUT) as folder:
        work = Path(folder)
        stage_lesson(lesson, work, library)
        run("node", render / "events.mjs", work, "--out", work / "events.json", cwd=library)
        duration = json.loads((work / "events.json").read_text(encoding="utf-8"))["dur"]
        cues = json.loads((work / "script.json").read_text(encoding="utf-8-sig"))
        if not cues or any(not 0 <= start < stop <= duration for start, stop, *_ in cues):
            raise ValueError("Narration cues must fit the storyboard duration.")
        run("powershell.exe", "-NoProfile", "-File", HERE / "voice.ps1", "-Work", work)
        run(sys.executable, HERE / "mix.py", work)

        picture = work / "picture.mp4"
        run("node", render / "video.mjs", work, "--fps", FPS, "--out", picture, cwd=library)
        # Check before burning captions so caption changes cannot hide static slides.
        check_motion(picture)
        caption_fonts = work / "caption-fonts"
        caption_fonts.mkdir()
        shutil.copyfile(HERE / "ArchitectsDaughter-Regular.ttf",
                        caption_fonts / "ArchitectsDaughter-Regular.ttf")
        final = work / "final.mp4"
        run("ffmpeg", "-v", "error", "-n", "-i", picture, "-i", "mix.wav",
            "-vf", "ass=captions.ass:fontsdir=caption-fonts",
            "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-c:v", "libx264", "-preset", "fast",
            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-movflags", "+faststart", final, cwd=work)
        check_video(final, duration)
        publish(final, work / "captions.vtt", output, subtitle)
    print(f"Added {output.relative_to(ROOT)} and {subtitle.name}")


if __name__ == "__main__":
    main()
