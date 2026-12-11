import asyncio
import json
import os
import subprocess
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920
OUTPUT_DIR = Path("output")
SCENES_DIR = OUTPUT_DIR / "scenes"
FONT_PATH = "assets/font.ttf"


async def synthesize_speech(text: str, mp3_path: Path, voice: str = "az-AZ-BabekNeural") -> None:
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(mp3_path))


def get_audio_duration(mp3_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(mp3_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return float(result.stdout.strip())


def render_card(headline: str, stat_callout: str, png_path: Path) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), color=(18, 22, 30))
    draw = ImageDraw.Draw(img)

    font_big = ImageFont.truetype(FONT_PATH, 74) if os.path.exists(FONT_PATH) else ImageFont.load_default()
    font_stat = ImageFont.truetype(FONT_PATH, 54) if os.path.exists(FONT_PATH) else ImageFont.load_default()

    draw.rectangle([(80, 320), (WIDTH - 80, 1520)], outline=(212, 175, 55), width=4)
    draw.multiline_text((130, 440), headline, fill=(255, 255, 255), font=font_big, spacing=18)
    draw.multiline_text((130, 1020), stat_callout, fill=(212, 175, 55), font=font_stat, spacing=14)

    img.save(png_path)


def build_scene_video(png_path: Path, mp3_path: Path, duration: float, out_mp4: Path) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-i",
        str(png_path),
        "-i",
        str(mp3_path),
        "-t",
        f"{duration + 0.3:.2f}",
        "-vf",
        f"scale={WIDTH}:{HEIGHT},format=yuv420p",
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        "-shortest",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


async def main() -> None:
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    script_data = json.loads((OUTPUT_DIR / "script.json").read_text(encoding="utf-8"))
    concat_entries = []

    for idx, scene in enumerate(script_data["scenes"]):
        mp3_path = SCENES_DIR / f"scene_{idx}.mp3"
        png_path = SCENES_DIR / f"scene_{idx}.png"
        mp4_path = SCENES_DIR / f"scene_{idx}.mp4"

        await synthesize_speech(scene["narration"], mp3_path)
        duration = get_audio_duration(mp3_path)
        render_card(scene.get("headline", ""), scene.get("stat_callout", ""), png_path)
        build_scene_video(png_path, mp3_path, duration, mp4_path)
        concat_entries.append(f"file '{mp4_path.resolve()}'")

    concat_list = SCENES_DIR / "concat.txt"
    concat_list.write_text("\n".join(concat_entries), encoding="utf-8")

    final_video = OUTPUT_DIR / "final_short.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(final_video),
        ],
        check=True,
    )


if __name__ == "__main__":
    asyncio.run(main())
