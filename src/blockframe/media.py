"""Subtitle parsing and FFmpeg export for rendered RGB frames."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class Caption:
    start: float
    end: float
    text: str


TIME = re.compile(r"(?P<h>\d+):(?P<m>\d{2}):(?P<s>\d{2})[,.](?P<ms>\d{3})")


def parse_time(token):
    match = TIME.fullmatch(token.strip())
    if match is None:
        raise ValueError(f"Invalid SRT time {token!r}")
    hour, minute, second, millis = map(int, match.groups())
    return hour * 3600 + minute * 60 + second + millis / 1000


def read_srt(path):
    srt = Path(path).read_text(encoding="utf-8-sig").strip()
    captions = []
    for block in re.split(r"\n\s*\n", srt) if srt else []:
        lines = block.splitlines()
        if lines[0].strip().isdigit():
            lines = lines[1:]
        if len(lines) < 2 or " --> " not in lines[0]:
            raise ValueError(f"Invalid SRT cue: {block[:70]!r}")
        start, end = (parse_time(x) for x in lines[0].split(" --> ", 1))
        if end <= start:
            raise ValueError("An SRT cue ends before it begins.")
        text = " ".join(line.strip() for line in lines[1:]).strip()
        if text:
            captions.append(Caption(start, end, text))
    return sorted(captions, key=lambda x: x.start)


def _wrap(text, font, max_width):
    rows, row = [], ""
    for word in text.split():
        candidate = f"{row} {word}".strip()
        if row and font.getlength(candidate) > max_width:
            rows.append(row)
            row = word
        else:
            row = candidate
    if row:
        rows.append(row)
    return rows


@lru_cache(maxsize=100)
def _overlay(text, width, height):
    size = max(12, round(width * .066))
    for _ in range(8):
        font = ImageFont.load_default(size=size)
        rows = _wrap(text, font, width * .84)
        if len(rows) <= 3:
            break
        size = max(10, int(size * .86))
    text = "\n".join(rows)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    stroke = max(1, int(size * .084))
    left, top, right, bottom = probe.multiline_textbbox(
        (0, 0), text, font=font, spacing=stroke * 2, stroke_width=stroke
    )
    margin = max(stroke, round(width * .008))
    shape = right - left + 2 * margin, bottom - top + 2 * margin
    image = Image.new("RGBA", shape)
    ImageDraw.Draw(image).multiline_text(
        (margin - left, margin - top), text, font=font, align="center",
        fill="white", spacing=stroke * 2, stroke_width=stroke, stroke_fill="#11172e"
    )
    data = np.asarray(image)
    alpha = data[:, :, 3:4].astype(np.float32) / 255
    y = max(0, int(height * .725 - shape[1] / 2))
    x = max(0, int((width - shape[0]) / 2))
    return x, y, data[:, :, :3] * alpha, 1 - alpha


def add_caption(frame, text):
    x, y, color, inverse = _overlay(text, frame.shape[1], frame.shape[0])
    height = min(inverse.shape[0], frame.shape[0] - y)
    width = min(inverse.shape[1], frame.shape[1] - x)
    region = frame[y:y + height, x:x + width]
    region[:] = region * inverse[:height, :width] + color[:height, :width]
    return frame


def require_ffmpeg():
    path = shutil.which("ffmpeg")
    if not path:
        raise RuntimeError("FFmpeg is missing from PATH. Install it and reopen your terminal.")
    return path


def write_video(output, count, fps, width, height, frames, audio, progress):
    ffmpeg = require_ffmpeg()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".blockframe-", dir=output.parent) as scratch:
        temp_video = Path(scratch) / "render.mp4"
        stderr = Path(scratch) / "ffmpeg.log"
        args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
                "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-"]
        if audio:
            args.extend(["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                         "-af", "apad", "-c:a", "aac", "-b:a", "192k"])
        args.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                     "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
                     "-colorspace", "bt709", "-color_trc", "bt709",
                     "-color_primaries", "bt709", "-t", f"{count / fps:.9f}",
                     "-movflags", "+faststart", str(temp_video)])
        with stderr.open("wb") as log:
            with sp.Popen(args, stdin=sp.PIPE, stderr=log) as process:
                try:
                    for index, image in enumerate(frames):
                        process.stdin.write(memoryview(np.ascontiguousarray(image)))
                        if progress and (index + 1 == count or (index + 1) % (fps * 3) == 0):
                            print(f"Rendered {index + 1}/{count} frames", flush=True)
                except BrokenPipeError:
                    process.wait()
                    raise RuntimeError(stderr.read_text(errors="replace").strip() or "FFmpeg stopped early.")
                except BaseException:
                    process.kill()
                    raise
                process.stdin.close()
                if process.wait():
                    raise RuntimeError(stderr.read_text(errors="replace").strip() or "FFmpeg failed.")
        temp_video.replace(output)
