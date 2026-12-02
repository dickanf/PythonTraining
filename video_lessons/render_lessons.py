"""Render the site's narrated Python lessons with OpenMontage and Piper."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "training_material" / "videos"
FONT_ROOT = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
WIDTH, HEIGHT = 1280, 720
INK, CARD, TEXT, MUTED, ACCENT = "#0c1824", "#172b39", "#f5fafb", "#b9d4dc", "#75e5bb"


def run(*args):
    return subprocess.check_output([str(arg) for arg in args], text=True, encoding="utf-8")


def font(name, size):
    return ImageFont.truetype(str(FONT_ROOT / name), size)


def slide(lesson, scene, index, target):
    picture = Image.new("RGB", (WIDTH, HEIGHT), INK)
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 0, WIDTH, 8), fill=ACCENT)
    draw.text((62, 38), "PYTHON PROGRAMMING 123", fill=ACCENT, font=font("segoeuib.ttf", 23))
    draw.text((62, 75), lesson["title"], fill=TEXT, font=font("segoeuib.ttf", 44))
    draw.text((62, 154), scene["heading"], fill=ACCENT, font=font("segoeuib.ttf", 32))
    draw.multiline_text((62, 210), "\n".join(wrap(scene["point"], 82)), fill=MUTED, font=font("segoeui.ttf", 28), spacing=6)
    draw.rounded_rectangle((62, 305, WIDTH - 62, 626), radius=18, fill=CARD)
    lines = scene["example"].splitlines()
    size = min(31, 1050 // max(1, max(len(line) for line in lines)) * 5 // 3)
    mono = font("consola.ttf", size)
    for i, line in enumerate(lines):
        if draw.textlength(line, font=mono) > 1070:
            raise ValueError(f"Code line too wide: {lesson['id']}: {line}")
        draw.text((94, 333 + i * 42), line, fill=TEXT, font=mono)
    draw.text((62, 656), f"STEP {index + 1} OF {len(lesson['scenes'])}", fill=MUTED, font=font("segoeuib.ttf", 20))
    picture.save(target)


def timestamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def render_lesson(lesson, voice):
    from tools.audio.piper_tts import PiperTTS
    from tools.video.video_compose import VideoCompose

    slug = lesson["id"]
    with TemporaryDirectory(prefix=f"python-video-{slug}-") as folder:
        work = Path(folder)
        cuts = []
        captions = ["WEBVTT", ""]
        position = 0.0
        for index, scene in enumerate(lesson["scenes"]):
            image, audio, clip = (work / f"{index}.{ext}" for ext in ("png", "wav", "mp4"))
            slide(lesson, scene, index, image)
            speech = PiperTTS().execute({
                "text": scene["narration"], "model": str(voice), "length_scale": 1.1, "output_path": str(audio),
            })
            if not speech.success:
                raise RuntimeError(speech.error)
            length = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                               "-of", "default=noprint_wrappers=1:nokey=1", audio).strip())
            seconds = round(length + 1.1, 3)
            run("ffmpeg", "-v", "error", "-loop", "1", "-framerate", "30", "-i", image, "-i", audio,
                "-af", "apad", "-t", seconds, "-c:v", "libx264", "-threads", "1", "-preset", "ultrafast",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", clip)
            cuts.append({"source": str(clip), "in_seconds": 0, "out_seconds": seconds})
            captions.extend([f"{timestamp(position)} --> {timestamp(position + length)}",
                             *wrap(scene["narration"], 50), ""])
            position += seconds

        result = VideoCompose().execute({
            "operation": "compose", "edit_decisions": {"cuts": cuts,
                "metadata": {"compose_target": {"width": WIDTH, "height": HEIGHT}}},
            "output_path": str(work / "render.mp4"), "preset": "ultrafast", "crf": 19,
        })
        if not result.success:
            raise RuntimeError(f"{slug}: {result.error}")
        run("ffmpeg", "-v", "error", "-y", "-i", work / "render.mp4", "-c", "copy",
            "-movflags", "+faststart", OUTPUT / f"{slug}.mp4")
        (OUTPUT / f"{slug}.vtt").write_text("\n".join(captions), encoding="utf-8", newline="\n")
    print(f"Rendered {slug} ({position:.0f}s)", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--openmontage", type=Path, default=ROOT.parent / "openmontage")
    parser.add_argument("--lesson", help="Render one lesson ID")
    parser.add_argument("--skip-existing", action="store_true", help="Keep existing video and caption pairs")
    args = parser.parse_args()
    openmontage = args.openmontage.resolve()
    voice = openmontage / ".venv/models/en_US-lessac-medium.onnx"
    if not voice.is_file() or not shutil.which("piper"):
        parser.error("Use the OpenMontage virtual environment and install its en_US-lessac-medium Piper voice.")
    sys.path.insert(0, str(openmontage))
    os.chdir(openmontage)
    manifest = json.loads((ROOT / "video_lessons/lessons.json").read_text(encoding="utf-8-sig"))
    lessons = [item for item in manifest if not args.lesson or item["id"] == args.lesson]
    if not lessons:
        parser.error("Unknown lesson ID.")
    if args.skip_existing:
        lessons = [item for item in lessons if not all(
            (OUTPUT / f"{item['id']}.{ext}").is_file() for ext in ("mp4", "vtt")
        )]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as workers:
        list(workers.map(lambda lesson: render_lesson(lesson, voice), lessons))


if __name__ == "__main__":
    main()
