"""A simple rotating prop and a camera move."""
from math import sin

from blockframe import Camera, I, ball, cube, obj, trs

WIDTH, HEIGHT, FPS, DURATION = 1080, 1920, 30, 5


def draw(time):
    cube(I, (0, -.08, 0), (20, .16, 20), "323849", mat=8)
    pedestal = trs(0, .9, 0, ry=time * .88)
    obj(pedestal, (0, 0, 0), (2, 1.8, 2), "466bbc", .18, mat=2)
    ball(pedestal, (0, 1.59 + .15 * sin(2 * time), 0), (1.3, 1.3, 1.3), "eda074", mat=4)
    return Camera((4 - time * .43, 3.4, 8), (0, 1.5, 0),
                  night=.78, light=(1.7, 3.8, 2.5, 3.1))
