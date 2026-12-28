"""Original sample scene included with the renderer."""
from math import cos, pi, sin

from . import Camera, I, ball, cube, obj, trs

DURATION = 6
WIDTH = 1080
HEIGHT = 1920
FPS = 30


def step(t, a, b):
    x = min(1., max(0., (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def traveler(matrix, time, stride=0.):
    blue = "445a95"
    brass = "f2bb74"
    cloth = "b67aff"
    for sign in (-1, 1):
        swing = sign * stride * sin(9 * time)
        leg = matrix @ trs(sign * .448, 1.43, 0, rx=swing, rz=.025 * sign)
        obj(leg, (0, -.59, 0), (.805, 1.24, .844), "283251", .084, mat=5)
        obj(leg, (0, -1.265, .093), (.818, .372, 1.039), "202b47", .105, mat=2)
    torso = matrix @ trs(0, 1.408, 0, rx=.11 * stride)
    obj(torso, (0, .772, 0), (1.7, 1.59, .905), blue, .096, mat=5)
    obj(torso, (0, .26, .483), (1.59, .189, .137), "262745", .048)
    for sign in (-1, 1):
        arm = torso @ trs(sign * 1.147, 1.233, .049,
                          rx=-.22 + sign * stride * sin(9 * time), rz=.083 * sign)
        obj(arm, (0, -.368, 0), (.59, 1.04, .683), blue, .083, mat=5)
        obj(arm, (0, -.90, .024), (.49, .438, .57), "c8876b", .088)
        obj(torso, (sign * .51, .991, .448), (.373, .409, .126), "97a0c3", .065, mat=5)
    obj(torso, (0, 1.486, 0), (1.46, .227, 1.02), cloth, .099, mat=5)
    for index in range(4):
        motion = .11 * sin(time * 5 - index)
        obj(torso, (-.48 + motion, 1.38 - .24 * index, -.46 - .234 * index),
            (.276, .22, .41), cloth, .064, rot=(.47 + motion, 0, -.16), mat=5)
    head = torso @ trs(0, 2.135 + .022 * sin(time * 3.2), .014, ry=.09 * sin(time * 1.87))
    obj(head, (0, 0, 0), (1.415, 1.286, 1.18), "c8876b", .225)
    obj(head, (0, .43, -.14), (1.545, .572, 1.139), "2b2947", .179, mat=5)
    for index in range(6):
        obj(head, (-.56 + index * .215, .505 + .039 * sin(index), .31),
            (.363, .372, .585), ["382a4e", "463455", "2f2947"][index % 3], .14,
            rot=(.21, .125, -.25 + index * .045), mat=5)
    obj(head, (0, .003, .594), (1.493, .524, .15), "32284a", .147, mat=3)
    obj(head, (0, .003, .679), (1.337, .386, .057), "6a48a6", .108, mat=4)
    for sign in (-1, 1):
        ball(head, (sign * .36, .041, .715), (.194, .164, .051), "ffe9d8", mat=4)
        obj(head, (sign * .71, .053, -.052), (.213, .752, .557), brass, .089, mat=3)
    obj(head, (0, -.338, .578), (.187, .038, .051), "572f3a", .012)


def draw(time):
    """Draw the sample's railway roof, traveler, and shimmering aperture."""
    approach = step(time, 0.4, 3.5)
    open_gate = .18 + .82 * step(time, .75, 3.3)
    cube(I, (0, -.194, -.949), (28, .39, 42), "2a2c55", mat=8)
    for index in range(12):
        z = 14 - index * 2.25
        for sign in (-1, 1):
            cube(I, (sign * 3.2, .126, z), (.164, .097, 1.28), "d4a5f6", mat=4)
            obj(I, (sign * 5.31, .51, z), (.27, 1.04, .263), "6875b5", .038, mat=3)
            if index % 3 == 0:
                obj(I, (sign * 5.27, 3.07, z - .21), (.44, 6.21, .458), "505885", .086, mat=3)
                ball(I, (sign * 5.27, 6.08, z), (.92, .381, .763), "f4bd79", mat=4)
    for index in range(24):
        row, col = divmod(index, 8)
        x = (col - 3.5) * 5.73
        z = -11.2 - row * 6.77
        h = 4.69 + (index * 3.37) % 13.88
        house = trs(x, -6.34, z, ry=.07 * sin(index * 2.2))
        obj(house, (0, h * .502, 0), (3.41, h, 3.04),
            ["41487a", "5d507a", "34385d"][index % 3], .083, mat=9)
        for level in range(int(h // 2.4)):
            for sign in (-1, 1):
                glow = (index + level + sign) % 4 != 1
                cube(house, (sign * .765, 1.15 + level * 2.40, 1.509),
                     (.716, 1.054, .081), "f0c198" if glow else "8784ad", mat=4 if glow else 0)
    root = trs(-.86 + .28 * approach, .11 * abs(sin(time * 9)) * (1 - approach),
               3.55 - 2.62 * approach, ry=.16 - .49 * approach)
    traveler(root, time, .668 * (1 - step(time, 2.25, 3.7)))
    x, y, z = .96, 2.78, -2.99
    for index in range(70):
        phase = index * 2.39996 + time * .94
        radius = 1.74 + (index % 14) * .068 + .23 * sin(time + index)
        ball(I, (x + radius * cos(phase), y + radius * sin(phase), z + .28 * sin(index)),
             (.073, .067, .091), ["e6a9ff", "f6be9a", "bcacfb"][index % 3], mat=4)
    for index in range(61):
        px = (index * 2.93 + time * .48) % 20 - 10
        py = (index * .93 - time * 1.41) % 7
        pz = (index * 1.33) % 20 - 11
        cube(I, (px, py, pz), (.011, .156 + .038 * (index % 3), .028), "8296cf",
             rot=(.14, 0, -.124))
    lift = step(time, 2.18, 5.41)
    return Camera(
        (3.61 - 3.02 * lift, 4.27 + .61 * lift, 11.1 - 1.36 * lift),
        (.08 + .15 * lift, 3.14 + .122 * lift, .182 - .65 * lift),
        fov=47, roll=.077 - .138 * lift, night=.91,
        light=(.85, 4.81, 2.62, 2.57 + 1.26 * open_gate),
        portal=(x, y, z, 1.57 * open_gate),
    )
