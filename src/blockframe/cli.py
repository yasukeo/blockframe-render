"""Command line interface for rendering Python scenes and checking setup."""
from argparse import ArgumentParser
from bisect import bisect_right
from pathlib import Path
import importlib
import importlib.util
import math
import sys

from . import Camera, Renderer, V, __version__
from .media import add_caption, read_srt, require_ffmpeg, write_video
from .renderer import objs


def load_scene(path):
    name = "_blockframe_project"
    spec = importlib.util.spec_from_file_location(name, path)
    if not spec or not spec.loader:
        raise ValueError("Select a Python scene ending in .py.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    if not callable(getattr(module, "draw", None)):
        raise ValueError("The scene must define draw(time) and return a Camera.")
    return module


def checked_settings(args, scene):
    width = args.width if args.width is not None else getattr(scene, "WIDTH", 1080)
    height = args.height if args.height is not None else getattr(scene, "HEIGHT", 1920)
    fps = args.fps if args.fps is not None else getattr(scene, "FPS", 30)
    seconds = args.seconds if args.seconds is not None else getattr(scene, "DURATION", 6)
    if not all(isinstance(n, int) and 64 <= n <= 4096 and n % 2 == 0 for n in (width, height)):
        raise ValueError("Width and height must be even integers between 64 and 4096.")
    if not isinstance(fps, int) or not 1 <= fps <= 120:
        raise ValueError("Specify a frame rate between 1 and 120.")
    if not math.isfinite(seconds) or not 0 < seconds <= 3600:
        raise ValueError("Duration must be between 0 and 3600 seconds.")
    return width, height, fps, max(1, round(seconds * fps))


def draw_frame(renderer, scene, seconds):
    for group in objs:
        group.clear()
    camera = scene.draw(seconds)
    if not isinstance(camera, Camera):
        raise ValueError("draw(time) must return a blockframe.Camera.")
    return renderer.render(seconds, V(*camera.eye), V(*camera.target),
                           camera.fov, camera.roll, camera.night, camera.light, camera.portal)


def render(args):
    scene = importlib.import_module(".demo", __package__) if args.command == "demo" else load_scene(args.scene)
    width, height, fps, count = checked_settings(args, scene)
    output = args.output
    if output.exists() and not args.overwrite:
        raise ValueError(f"{output} exists. Use --overwrite or choose a different output.")
    renderer = Renderer(width, height, args.backend)
    try:
        if args.still is not None:
            from PIL import Image
            if not 0 <= args.still < count / fps:
                raise ValueError("Still time is outside the scene.")
            if output.suffix.lower() != ".png":
                raise ValueError("Use a .png output for --still.")
            output.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(draw_frame(renderer, scene, args.still)).save(output)
        else:
            if output.suffix.lower() != ".mp4":
                raise ValueError("Use an .mp4 output for video.")
            require_ffmpeg()
            captions = read_srt(args.captions) if args.captions else []
            starts = [caption.start for caption in captions]

            def frames():
                for index in range(count):
                    time = index / fps
                    frame = draw_frame(renderer, scene, time)
                    selected = bisect_right(starts, time) - 1
                    if selected >= 0 and time < captions[selected].end:
                        add_caption(frame, captions[selected].text)
                    yield frame

            write_video(output, count, fps, width, height, frames(), args.audio, not args.quiet)
    finally:
        renderer.close()
    print(output.resolve())


def doctor(args):
    ffmpeg = require_ffmpeg()
    renderer = Renderer(64, 64, args.backend)
    try:
        print(f"Python {sys.version.split()[0]}")
        print(f"OpenGL {renderer.ctx.info['GL_VERSION']}")
        print(f"Renderer {renderer.ctx.info['GL_RENDERER']}")
        print(f"FFmpeg {ffmpeg}")
    finally:
        renderer.close()


def parser():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--version", action="version", version=f"Blockframe {__version__}")
    commands = cli.add_subparsers(dest="command", required=True)
    check = commands.add_parser("doctor", help="Verify Python, OpenGL, and FFmpeg")
    check.add_argument("--backend", help="ModernGL backend. Use egl where supported.")
    for command, help_text in (("demo", "Render the included scene"), ("render", "Render your Python scene")):
        renderer = commands.add_parser(command, help=help_text)
        if command == "render":
            renderer.add_argument("scene", type=Path, help="Trusted Python scene file")
        renderer.add_argument("--output", type=Path, required=True)
        renderer.add_argument("--width", type=int)
        renderer.add_argument("--height", type=int)
        renderer.add_argument("--fps", type=int)
        renderer.add_argument("--seconds", type=float)
        renderer.add_argument("--still", type=float, metavar="TIME", help="Render a PNG at this time in seconds")
        renderer.add_argument("--audio", type=Path, help="Voice or music file to add with FFmpeg")
        renderer.add_argument("--captions", type=Path, help="SRT to burn into the picture")
        renderer.add_argument("--backend", help="ModernGL backend. Use egl where supported.")
        renderer.add_argument("--overwrite", action="store_true")
        renderer.add_argument("--quiet", action="store_true")
    return cli


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    try:
        if args.command == "doctor":
            doctor(args)
        else:
            render(args)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Blockframe: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
