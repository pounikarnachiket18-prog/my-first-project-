"""Dimensions shared by the livery textures and the 3D models (metres, vehicle-local).

Vehicle local frame: x along the train (front = +x), z = 0 at rail top, y lateral.
"""
RAIL_TOP = 0.65          # world z of rail top
GAUGE = 1.676            # Indian broad gauge

COACH = dict(L=22.0, W=3.2, zb=0.95, ze=3.55, zr=3.95, tex_w=4096, tex_h=484)
LOCO = dict(L=20.0, W=3.1, zb=1.25, ze=3.75, zr=4.05, tex_w=4096, tex_h=512)

# windows: list of (x_center, width); band z range
AC_WIN = dict(z0=1.95, z1=2.80, items=[(x, 1.45) for x in (-7.6, -5.4, -3.2, -1.0, 1.2, 3.4, 5.6, 7.8)])
GEN_WIN = dict(z0=1.95, z1=2.80, items=[(-8.4 + i * 1.4, 0.95) for i in range(13)])
DOOR = dict(xs=(-10.15, 10.15), w=0.82, z0=1.0, z1=3.05)

# loco cab side windows & grille
LOCO_WIN = dict(z0=2.55, z1=3.30, items=[(8.2, 0.9), (-8.2, 0.9)])
LOCO_DOOR = dict(xs=(7.0, -7.0), w=0.7, z0=1.4, z1=3.35)

# palette (sRGB 0-255)
SAFFRON = (232, 112, 34)
CHARCOAL = (40, 43, 48)
CREAM = (236, 228, 210)
GEN_GREEN = (24, 98, 74)
GOLD = (246, 190, 60)
