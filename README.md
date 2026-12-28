# Blockframe Render

A local Python tool for rendering vertical 3D shorts. Blockframe comes from the custom renderer used for *The Time Watch*. Set up a camera, add block-shaped actors and props, and render a scene to MP4 with an optional audio track and on-screen subtitles.

## Install on Windows

1. Install [64-bit Python 3.11–3.14](https://www.python.org/downloads/windows/) and [FFmpeg](https://ffmpeg.org/download.html). Enable Python's launcher or add Python to PATH. Add FFmpeg's `bin` folder to PATH and reopen your terminal.
2. Extract the release ZIP. Run `setup.cmd` from the extracted folder. It creates a local `.venv` and installs the Python dependencies there.
3. Open a terminal in that folder and render the included six-second scene.

```powershell
.\blockframe.cmd doctor
.\blockframe.cmd demo --output demo.mp4
```

The renderer needs a GPU and driver that provide OpenGL 3.3 in a local session. If the check fails in Remote Desktop or a virtual machine, try it in a normal desktop session with a current graphics driver.

## Make a short

Edit [examples/first_scene.py](examples/first_scene.py). The `draw(time)` function sets up each frame in seconds and returns a camera. The CLI clears the scene before every frame.

```powershell
.\blockframe.cmd render examples\first_scene.py --output short.mp4
.\blockframe.cmd render examples\first_scene.py --audio narration.wav --captions captions.srt --output voiced.mp4
```

Supply an exported voice or music file and a timed UTF-8 SRT. The renderer burns the captions into the picture and keeps the video at the scene's duration. Short audio is padded with silence. Use `--width`, `--height`, `--fps`, or `--seconds` to override scene settings. Add `--still 2 --output preview.png` to render a PNG at two seconds. Use `--overwrite` when replacing an existing result.

## Python installation

You can also install the source in a virtual environment and run `blockframe` directly.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\blockframe.exe demo --output demo.mp4
```

## Scene API

- `obj(matrix, position, size, color, radius, ...)` draws a rounded block.
- `cube(matrix, position, size, color, ...)` draws a box. `ball(...)` draws an ellipsoid.
- `trs(x, y, z, rx, ry, rz, s)` creates a transform. Use radians for rotations and multiply transforms with `@`.
- `Camera(eye, target, fov, roll, night, light, portal)` positions the camera. See the [sample scene](examples/first_scene.py) and [built-in demo](src/blockframe/demo.py) for working examples.

Render Python scenes you trust. Scene files run as Python programs on your computer.
