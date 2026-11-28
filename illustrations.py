"""Original editorial illustrations drawn in a common 200 by 60 view box."""
from math import cos, pi, sin

NAVY = (19, 46, 56)
SEA = (25, 91, 102)
TEAL = (29, 127, 121)
MINT = (143, 197, 164)
DARK = (31, 52, 55)
NIGHT = (26, 42, 63)
SKY = (128, 171, 181)
LIGHT = (237, 230, 196)
WHITE = (252, 244, 218)
SAND = (212, 180, 127)
GOLD = (236, 175, 76)
RUST = (173, 82, 54)
BRICK = (121, 59, 53)
ICE = (205, 226, 216)


class Pen:
    def __init__(self, canvas):
        self.canvas = canvas
        self.sx, self.sy = canvas.width / 200, canvas.height / 60

    def box(self, x, y, w, h, c):
        self.canvas.rect(x * self.sx, y * self.sy, w * self.sx, h * self.sy, c)

    def shape(self, c, *points):
        self.canvas.poly([(x * self.sx, y * self.sy) for x, y in points], c)

    def disk(self, x, y, rx, ry, c):
        self.canvas.ellipse(x * self.sx, y * self.sy, rx * self.sx, ry * self.sy, c)

    def stroke(self, c, width, *points):
        points = [(x * self.sx, y * self.sy) for x, y in points]
        for a, b in zip(points, points[1:]):
            self.canvas.line(a, b, c, width * self.sy)

    def rays(self, c, x, y, low, high, count):
        for n in range(count):
            theta = n * (pi * 2 / count)
            cx, cy = cos(theta), sin(theta)
            self.stroke(c, 0.55, (x + low * cx, y + low * cy), (x + high * cx, y + high * cy))

    def skyline(self, heights, step, x, ground, c):
        for h in heights:
            self.box(x, ground - h, step - 1, h, c)
            x += step


def summit(p):
    p.box(0, 0, 200, 60, NAVY)
    p.shape((21, 61, 73), (0, 0), (116, 0), (40, 60), (0, 60))
    p.shape((26, 78, 86), (0, 45), (103, 0), (160, 0), (21, 60), (0, 60))
    for i in range(-50, 175, 5):
        p.stroke((38, 81, 87), 0.22, (i, 60), (i + 99, 0))
    p.disk(33, 26, 19, 19, (22, 60, 81))
    p.rays((66, 117, 133), 33, 26, 19, 22, 24)
    for i in range(12):
        theta = i * pi / 6
        x, y = 33 + 13.9 * sin(theta), 26 - 13.9 * cos(theta)
        star = []
        for n in range(10):
            angle = n * pi / 5 - pi / 2
            radius = 1.9 if n % 2 == 0 else 0.76
            star.append((x + radius * cos(angle), y + radius * sin(angle)))
        p.shape(GOLD, *star)
    p.shape((11, 31, 44), (83, 15), (174, 15), (186, 22), (179, 54), (88, 54), (74, 47))
    p.shape(SAND, (81, 10), (166, 10), (182, 21), (176, 50), (86, 50), (71, 41))
    p.shape(LIGHT, (81, 10), (166, 10), (175, 17), (166, 19), (82, 19), (71, 41))
    p.shape((186, 148, 98), (82, 43), (176, 43), (176, 50), (86, 50), (71, 41))
    for x, w in [(83, 12), (111, 11), (142, 11), (156, 8)]:
        p.stroke(NAVY, 0.4, (x, 25), (x + w, 25))
        p.stroke(SEA, 0.4, (x, 27), (x + w, 27))
        p.stroke(SAND, 1.0, (x, 29), (x + w - 2, 29))
    p.shape(NAVY, (120, 8), (131, 8), (135, 42), (124, 54), (115, 49), (122, 41))
    p.stroke(RUST, 1.1, (119, 8), (124, 23), (125, 39))
    for x, y in [(75, 14), (74, 32), (87, 52), (145, 54), (165, 49), (180, 32)]:
        p.disk(x, y, 1.9, 1.3, (12, 37, 46))
    p.box(158, 32, 21, 7, (46, 110, 166))
    p.box(158, 39, 21, 7, GOLD)
    p.stroke((23, 53, 66), 0.6, (158, 32), (158, 46), (179, 46))
    p.stroke(WHITE, 1.0, (92, 37), (101, 38), (112, 33))
    p.stroke(BRICK, 0.6, (92, 40), (107, 40))
    p.stroke(MINT, 0.5, (9, 51), (54, 51), (64, 43))
    p.stroke(MINT, 0.5, (9, 54), (39, 54))


def ship(p):
    p.box(0, 0, 200, 60, NAVY)
    p.disk(149, 19, 12, 12, GOLD)
    p.shape((54, 104, 107), (0, 35), (200, 32), (200, 60), (0, 60))
    p.shape(SEA, (0, 47), (93, 44), (200, 31), (200, 60), (0, 60))
    p.shape(DARK, (0, 51), (32, 47), (70, 49), (63, 60), (0, 60))
    for i in range(3):
        for j in range(4):
            x, y = 10 + j * 52 + 6 * (i % 2), 36 + i * 7
            p.stroke(SKY, 0.6, (x, y), (x + 26, y))
    p.shape(WHITE, (21, 32), (149, 30), (184, 32), (169, 43), (49, 47), (31, 42))
    p.shape(RUST, (30, 39), (173, 36), (168, 43), (49, 47), (36, 44))
    for x, y, col in [(47, 26, MINT), (67, 26, RUST), (88, 24, TEAL), (109, 23, SAND), (129, 23, RUST)]:
        p.box(x, y, 19, 7, col)
        for off in [3, 6, 9, 12, 15]:
            p.stroke(DARK, 0.3, (x + off, y + 1), (x + off, y + 6))
    p.box(33, 20, 14, 12, LIGHT)
    p.box(34, 18, 9, 3, WHITE)
    p.box(35, 24, 11, 2, NAVY)
    p.stroke(GOLD, 0.8, (41, 20), (41, 13), (49, 13))
    p.stroke(ICE, 0.7, (183, 40), (195, 37))
    p.stroke(ICE, 0.45, (178, 46), (200, 42))


def grain(p):
    p.box(0, 0, 200, 60, BRICK)
    p.shape(RUST, (0, 0), (200, 0), (200, 37), (125, 42), (0, 23))
    p.disk(141, 26, 44, 26, SAND)
    p.disk(141, 25, 39, 23, (222, 158, 85))
    for j in range(9):
        y = 9 + j * 5
        p.stroke((230, 176, 105), 0.35, (101, y), (181, y))
    p.shape((111, 69, 52), (0, 45), (51, 36), (126, 49), (200, 38), (200, 60), (0, 60))
    for x, tilt in [(30, -8), (51, 2), (69, 12), (127, -4), (152, 5), (167, 13)]:
        p.stroke(WHITE, 1.1, (x, 60), (x + tilt, 15))
        for y in range(19, 42, 5):
            k = x + tilt * (60 - y) / 45
            p.shape(GOLD, (k, y + 4), (k - 7, y), (k - 10, y - 4), (k - 3, y - 2))
            p.shape(SAND, (k, y + 4), (k + 8, y), (k + 10, y - 4), (k + 4, y - 2))
    p.stroke(WHITE, 0.45, (2, 56), (49, 48), (88, 49), (107, 55))
    p.stroke(GOLD, 0.45, (95, 55), (144, 50), (190, 47))


def court(p):
    p.box(0, 0, 200, 60, (212, 204, 171))
    p.disk(157, 15, 22, 17, WHITE)
    p.shape(SKY, (0, 33), (49, 12), (158, 15), (200, 27), (200, 60), (0, 60))
    p.shape(NAVY, (44, 25), (101, 5), (153, 25))
    p.shape(SAND, (53, 23), (101, 9), (144, 23))
    p.box(49, 24, 99, 5, NAVY)
    for x in range(56, 142, 20):
        p.box(x, 28, 12, 23, LIGHT)
        p.box(x + 10, 29, 2, 22, SAND)
    p.box(46, 51, 107, 3, DARK)
    p.box(36, 56, 124, 4, SEA)
    p.box(158, 24, 27, 18, WHITE)
    p.box(158, 24, 8, 18, RUST)
    p.box(178, 24, 7, 18, RUST)
    p.shape(RUST, (172, 27), (174, 31), (177, 32), (174, 36), (174, 39), (170, 37), (168, 33), (170, 33))


def ballot(p):
    p.box(0, 0, 200, 60, (197, 203, 211))
    p.shape((152, 164, 190), (0, 36), (39, 11), (53, 27), (81, 15), (103, 37), (151, 23), (200, 39), (200, 60), (0, 60))
    p.shape(NAVY, (52, 28), (120, 24), (143, 30), (137, 55), (60, 58))
    p.shape(TEAL, (52, 28), (120, 24), (143, 30), (72, 37))
    p.shape(DARK, (77, 29), (119, 27), (128, 30), (87, 33))
    p.shape(WHITE, (81, 5), (107, 1), (121, 26), (93, 30))
    p.stroke(TEAL, 2, (93, 13), (98, 16), (104, 8))
    for x, y in [(151, 13), (165, 20), (178, 10), (185, 26)]:
        p.shape(RUST, (x - 4, y), (x, y + 4), (x + 4, y), (x, y - 4))


def forest(p):
    p.box(0, 0, 200, 60, (137, 159, 121))
    p.shape((99, 133, 103), (0, 43), (36, 28), (93, 34), (121, 24), (200, 39), (200, 60), (0, 60))
    for x, h, c in [(8, 35, DARK), (25, 25, TEAL), (47, 39, DARK), (156, 24, TEAL), (179, 32, DARK), (193, 20, NAVY)]:
        p.box(x - 1, 57 - h, 2, h, c)
        p.shape(c, (x, 55 - h), (x - 13, 52), (x + 13, 52))
    p.stroke(DARK, 1.9, (106, 13), (106, 52), (85, 54), (129, 54))
    p.stroke(GOLD, 1.9, (77, 27), (106, 19), (135, 27))
    for x in [79, 134]:
        p.stroke(WHITE, 0.9, (x, 26), (x - 10, 43), (x + 10, 43), (x, 26))
        p.shape(SAND, (x - 12, 43), (x + 12, 43), (x + 5, 48), (x - 5, 48))


def ice(p):
    p.box(0, 0, 200, 60, SEA)
    p.shape(SKY, (0, 33), (200, 21), (200, 60), (0, 60))
    p.shape(ICE, (0, 43), (20, 32), (44, 31), (66, 37), (89, 29), (114, 36), (139, 29), (171, 37), (200, 30), (200, 60), (0, 60))
    p.shape(WHITE, (12, 32), (52, 27), (64, 38), (45, 37), (31, 44), (0, 43))
    p.shape(WHITE, (137, 28), (148, 20), (172, 32), (188, 28), (200, 26), (200, 35), (174, 41))
    p.stroke((84, 142, 163), 1.2, (0, 51), (43, 50), (60, 44), (117, 49), (148, 39), (174, 48), (200, 47))
    for x, y in [(85, 34), (103, 39), (115, 33)]:
        p.disk(x, y, 4, 8.5, NAVY)
        p.disk(x + 1.25, y + 1.0, 2.6, 5.6, ICE)
        p.disk(x, y - 7.5, 2.8, 3.3, NAVY)
        p.shape(GOLD, (x + 1, y - 7), (x + 6, y - 5), (x + 1, y - 5))


def storm(p):
    p.box(0, 0, 200, 60, (58, 77, 100))
    p.shape((41, 65, 76), (0, 47), (64, 36), (106, 42), (156, 28), (200, 42), (200, 60), (0, 60))
    p.skyline([11, 17, 13, 7, 15, 18, 6, 13, 12, 14, 25, 17, 10, 7], 14, 4, 57, NIGHT)
    for x in range(5, 194, 13):
        p.stroke(SKY, 0.55, (x, 4 + x % 11), (x - 12, 34 + x % 11))
    for x, h in [(55, 29), (142, 37)]:
        p.stroke(LIGHT, 0.85, (x - 11, 53), (x, 53 - h), (x + 11, 53))
        for j in range(3):
            y = 53 - h + 7 + j * 6
            p.stroke(SAND, 0.9, (x - 9, y), (x + 9, y))
        p.stroke(SAND, 0.5, (x - 10, 51), (x + 6, 37), (x - 4, 33))
    p.stroke(ICE, 0.6, (0, 28), (36, 37), (55, 37), (109, 33), (142, 29), (175, 30), (200, 20))
    p.shape(GOLD, (95, 0), (78, 20), (89, 20), (72, 38), (105, 14), (94, 14), (108, 0))


def brazil(p):
    p.box(0, 0, 200, 60, (134, 175, 153))
    p.shape((102, 153, 133), (0, 50), (74, 30), (106, 32), (156, 12), (200, 6), (200, 60), (0, 60))
    for y in range(11, 56, 10):
        p.stroke((184, 202, 165), 0.5, (0, y), (200, y))
    p.stroke(NAVY, 3.0, (6, 51), (34, 52), (54, 41), (79, 44), (112, 25), (129, 28), (155, 12), (190, 8))
    p.shape(NAVY, (178, 4), (198, 7), (185, 16))
    p.disk(128, 40, 22, 15, SAND)
    p.disk(128, 40, 18, 12, GOLD)
    p.shape(TEAL, (102, 18), (128, 7), (153, 18), (128, 29))
    p.disk(128, 18, 10, 6, SEA)
    p.stroke(WHITE, 0.9, (118, 18), (129, 17), (138, 21))


def strait(p):
    p.box(0, 0, 200, 60, SEA)
    p.shape(SAND, (0, 0), (86, 0), (67, 15), (71, 26), (45, 40), (35, 60), (0, 60))
    p.shape(MINT, (146, 9), (152, 11), (150, 23), (141, 33), (139, 48), (129, 50), (129, 38), (135, 22))
    p.stroke(ICE, 0.65, (90, 0), (110, 14), (102, 34), (85, 60))
    for x, y in [(87, 14), (70, 27), (98, 31), (112, 17)]:
        p.shape(WHITE, (x - 13, y), (x - 3, y - 1), (x + 1, y - 7), (x + 4, y - 7),
                (x + 3, y - 1), (x + 12, y + 1), (x + 4, y + 2),
                (x + 4, y + 8), (x + 1, y + 8), (x - 2, y + 2))
    p.stroke(GOLD, 0.8, (160, 31), (183, 32), (197, 28))


def rescue(p):
    p.box(0, 0, 200, 60, SKY)
    p.shape(SEA, (0, 27), (200, 25), (200, 60), (0, 60))
    p.shape(NAVY, (137, 26), (160, 9), (181, 12), (200, 3), (200, 29))
    p.shape(TEAL, (0, 53), (75, 47), (200, 46), (200, 60), (0, 60))
    p.shape(BRICK, (35, 30), (109, 31), (121, 28), (107, 42), (54, 43))
    p.stroke(WHITE, 1.1, (37, 29), (110, 31), (122, 28))
    p.shape(GOLD, (100, 47), (147, 42), (179, 42), (168, 53), (117, 55))
    p.box(132, 36, 25, 8, CREAM_RESCUE)
    p.box(138, 38, 17, 3, NAVY)
    p.stroke(DARK, 1, (146, 37), (146, 31), (157, 31))
    for x, y in [(17, 41), (24, 51), (63, 47), (129, 40), (170, 58)]:
        p.stroke(ICE, 0.6, (x, y), (x + 21, y - 1))


CREAM_RESCUE = (244, 233, 203)


def river(p):
    p.box(0, 0, 200, 60, (158, 179, 130))
    p.shape(TEAL, (0, 27), (28, 9), (89, 12), (129, 5), (200, 8), (200, 0), (0, 0))
    p.shape((179, 159, 88), (0, 21), (33, 13), (93, 15), (127, 30), (167, 36), (200, 31), (200, 49), (164, 53), (122, 48), (81, 31), (39, 26), (0, 36))
    p.shape(SEA, (0, 30), (37, 18), (86, 23), (126, 39), (170, 46), (200, 39), (200, 45), (165, 51), (123, 45), (86, 30), (40, 23), (0, 35))
    p.stroke(LIGHT, 0.9, (2, 33), (37, 20), (81, 26), (125, 42), (168, 49), (200, 42))
    p.shape(SAND, (56, 13), (67, 4), (91, 8), (104, 13), (75, 18))
    for x in [129, 143, 155, 178]:
        p.stroke(DARK, 0.7, (x, 58), (x - 1, 47), (x - 4, 44))
        p.stroke(DARK, 0.7, (x, 55), (x + 5, 48))


def pact(p):
    p.box(0, 0, 200, 60, (184, 161, 119))
    p.shape((150, 134, 103), (0, 33), (200, 10), (200, 60), (0, 60))
    p.shape(WHITE, (67, 8), (124, 7), (144, 46), (83, 54))
    p.shape(SEA, (0, 14), (52, 20), (75, 32), (61, 47), (17, 34), (0, 32))
    p.shape(BRICK, (200, 12), (159, 20), (136, 31), (147, 47), (180, 38), (200, 34))
    p.shape(GOLD, (63, 26), (83, 26), (108, 36), (123, 33), (145, 39), (124, 48), (112, 46), (102, 51), (86, 45), (65, 41))
    p.shape(SAND, (72, 29), (86, 22), (109, 19), (136, 27), (146, 37), (124, 39), (101, 30), (86, 36))
    p.stroke(BRICK, 0.7, (82, 39), (94, 46), (101, 46), (109, 50))
    p.stroke(WHITE, 0.9, (56, 24), (52, 42))
    p.stroke(WHITE, 0.9, (154, 22), (160, 41))


DRAW = {draw.__name__: draw for draw in
        (summit, ship, grain, court, ballot, forest, ice, storm, brazil, strait, rescue, river, pact)}


def illustration(canvas, kind):
    DRAW[kind](Pen(canvas))
