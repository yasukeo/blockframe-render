"""Blockframe's scene primitives, camera, and renderer."""

from dataclasses import dataclass

from .renderer import I, Renderer, V, ball, cube, obj, trs

__version__ = "1.0.0"


@dataclass(frozen=True)
class Camera:
    """Return a camera from your scene's draw(time) function."""

    eye: tuple[float, float, float]
    target: tuple[float, float, float]
    fov: float = 47
    roll: float = 0
    night: float = 0
    light: tuple[float, float, float, float] = (0, 0, 0, 0)
    portal: tuple[float, float, float, float] | None = None


__all__ = ["Camera", "I", "Renderer", "V", "ball", "cube", "obj", "trs"]
