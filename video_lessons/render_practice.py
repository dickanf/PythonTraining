"""Render lesson follow-ups using Lemo-Opuscar's page renderer, Piper and FFmpeg."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from textwrap import wrap
from urllib.parse import quote

from render_lessons import OUTPUT, ROOT, timestamp


HERE = Path(__file__).resolve().parent
SITE = "https://dickanf.github.io/PythonTraining/"


def run(*args, **kwargs):
    return subprocess.check_output(
        [str(arg) for arg in args], text=True, encoding="utf-8", **kwargs
    ).strip()


def render_video(index, lesson, work, python, voice):
    slug = lesson["id"] + "-practice"
    steps = [
        (lesson["question"], 8),
        (lesson["explanation"], 9),
        ("Scan the code or open the lesson link to keep practicing.", 10),
    ]
    captions = ["WEBVTT", ""]
    position = 0
    clips = []
    for step, (narration, minimum) in enumerate(steps):
        image = work / f"{index * 3 + step}.png"
        audio = work / f"{slug}-{step}.wav"
        clip = work / f"{slug}-{step}.mp4"
        run(python, "-m", "piper", "-m", voice, "-f", audio,
            "--length-scale", "1.08", input=narration + "\n")
        length = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                           "-of", "default=noprint_wrappers=1:nokey=1", audio))
        duration = max(minimum, length + (3 if step == 0 else 1))
        frames = round(duration * 24)
        run("ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "24",
            "-i", image, "-i", audio, "-af", "apad", "-t", frames / 24,
            "-c:v", "libx264", "-preset", "fast", "-threads", "2", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "1", clip)
        clips.append(f"file '{clip.name}'\n")
        captions.extend([f"{timestamp(position)} --> {timestamp(position + length + 0.5)}",
                         *wrap(narration, 48), ""])
        position += frames / 24

    concat = work / f"{slug}.txt"
    concat.write_text("".join(clips), encoding="utf-8")
    output = work / f"{slug}.mp4"
    run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", concat,
        "-c", "copy", "-movflags", "+faststart", output)
    shutil.copyfile(output, OUTPUT / output.name)
    (OUTPUT / f"{slug}.vtt").write_text("\n".join(captions), encoding="utf-8")
    print(f"Rendered {slug} ({position:.0f}s)", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lemo", type=Path, default=ROOT.parent / "lemo-opuscar")
    parser.add_argument("--piper", type=Path, default=ROOT.parent / "openmontage" / ".venv")
    parser.add_argument("--lesson", help="Render only this lesson ID")
    args = parser.parse_args()
    practice = json.loads((HERE / "practice.json").read_text(encoding="utf-8"))
    lessons = [
        {"id": item["id"], "lesson": item["title"], "url": SITE + quote(item["source"]),
         **practice[item["id"]]}
        for item in json.loads((HERE / "lessons.json").read_text(encoding="utf-8-sig"))
        if not args.lesson or item["id"] == args.lesson
    ]
    if not lessons:
        parser.error("Unknown lesson ID.")
    python = args.piper.resolve() / "Scripts" / "python.exe"
    voice = args.piper.resolve() / "models" / "en_US-lessac-medium.onnx"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="python-practice-") as folder:
        work = Path(folder)
        shutil.copyfile(HERE / "practice.html", work / "index.html")
        (work / "film.json").write_text(json.dumps(lessons), encoding="utf-8")
        for lesson in lessons:
            (work / "link.txt").write_text(lesson["url"], encoding="utf-8")
            run("ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                "qrencodesrc=textfile=link.txt:expansion=none:q=198:Q=246:level=M",
                "-frames:v", "1", f"{lesson['id']}.png", cwd=work)
            if not (work / f"{lesson['id']}.png").is_file():
                raise RuntimeError(f"QR generation failed for {lesson['id']}")
        run("node", HERE / "render_practice_stills.mjs", args.lemo.resolve(), work, len(lessons) * 3)
        with ThreadPoolExecutor(max_workers=3) as workers:
            list(workers.map(
                lambda pair: render_video(*pair, work, python, voice), enumerate(lessons)
            ))


if __name__ == "__main__":
    main()
