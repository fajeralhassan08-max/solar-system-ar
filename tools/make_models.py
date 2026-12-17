import math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from gltf_writer import *
from config import *

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

NAVY = (0.04, 0.06, 0.18, 1)
VIOLET = (0.30, 0.16, 0.55, 1)
CYAN_E = (0.10, 0.75, 0.95)
GOLD = (0.95, 0.72, 0.20, 1)
GOLD_E = (0.75, 0.50, 0.08)


def noise(n, f=3.0, seed=0.0):
    x, y, z = n
    return (math.sin(f * x * 2.1 + seed) * math.sin(f * y * 1.7 + 1.3 * seed) +
            math.sin(f * z * 2.6 + 0.7 * seed) * math.cos(f * x * 1.3 - seed) +
            0.5 * math.sin(2 * f * (x + z) + seed * 2.0)) / 2.5


def lerp(a, b, t):
    t = max(0, min(1, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ---------- planet surface colour functions ----------
def c_mercury(n):
    return lerp((0.55, 0.53, 0.52), (0.33, 0.31, 0.30), 0.5 + noise(n, 5, 1))
def c_venus(n):
    return lerp((0.96, 0.84, 0.55), (0.85, 0.66, 0.35), 0.5 + 0.8 * math.sin(6 * n[1] + 2 * noise(n, 3, 2)))
def c_earth(n):
    if abs(n[1]) > 0.88:
        return (0.95, 0.97, 1.0)
    land = noise(n, 3.2, 4) > 0.12
    return (0.20, 0.62, 0.26) if land else (0.10, 0.38, 0.85)
def c_mars(n):
    if n[1] > 0.92:
        return (0.95, 0.92, 0.9)
    return lerp((0.85, 0.36, 0.18), (0.55, 0.20, 0.10), 0.5 + noise(n, 4, 3))
def c_jupiter(n):
    t = 0.5 + 0.5 * math.sin(14 * n[1] + 0.8 * noise(n, 2, 5))
    base = lerp((0.93, 0.80, 0.62), (0.72, 0.45, 0.28), t)
    # great red spot
    if (n[1] + 0.32) ** 2 * 6 + (n[0] - 0.85) ** 2 + (n[2]) ** 2 * 3 < 0.09:
        base = (0.80, 0.30, 0.18)
    return base
def c_saturn(n):
    t = 0.5 + 0.5 * math.sin(10 * n[1])
    return lerp((0.96, 0.87, 0.62), (0.82, 0.68, 0.42), t)
def c_uranus(n):
    return lerp((0.62, 0.90, 0.93), (0.48, 0.80, 0.86), 0.5 + 0.5 * math.sin(5 * n[1]))
def c_neptune(n):
    t = 0.5 + 0.5 * math.sin(7 * n[1] + noise(n, 3, 7))
    return lerp((0.20, 0.36, 0.90), (0.12, 0.22, 0.70), t)

CFN = dict(mercury=c_mercury, venus=c_venus, earth=c_earth, mars=c_mars,
           jupiter=c_jupiter, saturn=c_saturn, uranus=c_uranus, neptune=c_neptune)


def save(g, name):
    g.save(os.path.join(OUT, name + ".glb"))


# ---------- floor ----------
g = GLB()
m_floor = g.material(NAVY, (0.01, 0.02, 0.06), rough=0.4)
m_cy = g.material((0.2, 0.9, 1, 1), CYAN_E, double=True)
m_vi = g.material((0.6, 0.4, 1, 1), (0.40, 0.22, 0.85), double=True)
m_gd = g.material(GOLD, GOLD_E, metal=0.6, rough=0.3)
parts = [(cylinder(3.0, 0.03, seg=96), m_floor),
         (merge(annulus(2.92, 2.97, 128, 0.032), annulus(1.80, 1.83, 128, 0.032),
                annulus(1.55, 1.57, 128, 0.032)), m_cy),
         (merge(annulus(2.50, 2.53, 128, 0.032), annulus(2.05, 2.07, 128, 0.032)), m_vi),
         (cylinder(3.05, 0.045, seg=96, y0=-0.02, r_top=3.02), m_gd)]
# radial light strips
strips = []
for k in range(12):
    a = 2 * math.pi * k / 12
    c, s = math.cos(a), math.sin(a); w = 0.012
    p = np.array([[1.85 * c - w * s, 0.033, 1.85 * s + w * c], [1.85 * c + w * s, 0.033, 1.85 * s - w * c],
                  [2.9 * c + w * s, 0.033, 2.9 * s - w * c], [2.9 * c - w * s, 0.033, 2.9 * s + w * c]])
    strips.append((p, np.tile([0, 1, 0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]]), None))
parts.append((merge(*strips), m_cy))
g.node("lab_floor", g.multi_mesh(parts), root=True)
save(g, "lab_floor")

# ---------- central solar platform ----------
g = GLB()
m_body = g.material(VIOLET, (0.05, 0.03, 0.12), metal=0.3, rough=0.35)
m_top = g.material((0.06, 0.08, 0.22, 1), (0.02, 0.03, 0.09), rough=0.3)
m_cy = g.material((0.2, 0.9, 1, 1), CYAN_E, double=True)
m_gd = g.material(GOLD, GOLD_E, metal=0.6, rough=0.3)
parts = [(cylinder(1.50, 0.10, 96, y0=0.0, r_top=1.45), m_body),
         (cylinder(1.43, 0.012, 96, y0=0.10), m_top),
         (merge(annulus(1.40, 1.44, 128, 0.113), annulus(0.95 * 0.2, 0.2, 64, 0.113)), m_cy),
         (cylinder(0.12, 0.11, 32, y0=0.10, r_top=0.06), m_gd)]
g.node("solar_platform", g.multi_mesh(parts), root=True)
save(g, "solar_platform")

# ---------- sun (pivot at sun centre) ----------
g = GLB()
def c_sun(n):
    return lerp((1.0, 0.95, 0.35), (1.0, 0.62, 0.10), 0.5 + 0.9 * noise(n, 4, 9))
m_core = g.material((1, 1, 1, 1), (1.0, 0.80, 0.25), rough=1)
m_g1 = g.material((1.0, 0.65, 0.10, 0.35), (1.0, 0.55, 0.05), blend=True, rough=1)
m_g2 = g.material((1.0, 0.85, 0.20, 0.14), (1.0, 0.70, 0.10), blend=True, rough=1)
core = g.node("sun_core", g.mesh(sphere(SUN_R, 40, 20, c_sun), m_core))
glow1 = g.node("sun_glow_inner", g.mesh(sphere(SUN_R * 1.18, 32, 16), m_g1))
glow2 = g.node("sun_glow_outer", g.mesh(sphere(SUN_R * 1.45, 32, 16), m_g2))
g.node("sun", children=[core, glow1, glow2], root=True)
t, v = spin_y_keys(24.0)
g.animation("sun_glow", [(core, "rotation", t, v),
                         (glow1, "scale", [0, 1, 2], [(1, 1, 1), (1.06, 1.06, 1.06), (1, 1, 1)]),
                         (glow2, "scale", [0, 1.5, 3], [(1, 1, 1), (1.12, 1.12, 1.12), (1, 1, 1)])])
save(g, "sun")

# ---------- orbits (one file per planet, centred on the sun) ----------
for i, (pid, ar, R, pr, dur, a0) in enumerate(PLANETS):
    g = GLB()
    col = (0.25, 0.85, 1.0) if i % 2 == 0 else (0.62, 0.45, 1.0)
    m = g.material((*col, 1), tuple(c * 0.85 for c in col))
    g.node(f"orbit_{pid}", g.mesh(torus(R, 0.0045, seg=max(64, int(R * 120)), tseg=6), m), root=True)
    save(g, f"orbit_{pid}")

# ---------- planets (pivot at sun centre, animated orbit) ----------
for i, (pid, ar, R, pr, dur, a0) in enumerate(PLANETS):
    g = GLB()
    m = g.material((1, 1, 1, 1), (0.06, 0.06, 0.06), rough=0.75)
    body_children = [g.node(f"{pid}_globe", g.mesh(sphere(pr, 32, 16, CFN[pid]), m))]
    if pid == "saturn":
        mr = g.material((1, 1, 1, 0.85), (0.15, 0.12, 0.06), blend=True, double=True)
        ring = annulus(pr * 1.3, pr * 2.1, 72, color_fn=lambda t: lerp((0.92, 0.82, 0.60), (0.65, 0.55, 0.40),
                                                                         0.5 + 0.5 * math.sin(t * 18)))
        body_children.append(g.node("saturn_ring", g.mesh(ring, mr)))
    if pid == "uranus":
        mr = g.material((0.7, 0.95, 1, 0.35), (0.1, 0.2, 0.2), blend=True, double=True)
        body_children.append(g.node("uranus_ring", g.mesh(annulus(pr * 1.5, pr * 1.7, 48), mr), r=quat_x(80)))
    tilt = {"earth": 23, "saturn": 27, "mars": 25, "neptune": 28}.get(pid, 5)
    body = g.node(f"{pid}_body", t=(R, 0, 0), r=quat_x(tilt), children=body_children)
    orbit = g.node(f"{pid}_orbit_pivot", children=[body])
    g.node(pid, r=quat_y(a0), children=[orbit], root=True)
    t, v = spin_y_keys(dur)
    g.animation(f"{pid}_orbit", [(orbit, "rotation", t, v)])
    save(g, f"planet_{pid}")

# ---------- Planet X (hero) ----------
g = GLB()
def c_x(n):
    return lerp((0.70, 0.30, 1.0), (0.40, 0.10, 0.75), 0.5 + 0.8 * math.sin(8 * n[1] + 1.5 * noise(n, 3, 11)))
m_x = g.material((1, 1, 1, 1), (0.30, 0.08, 0.55), rough=0.5)
m_xg = g.material((0.75, 0.40, 1.0, 0.22), (0.55, 0.25, 0.95), blend=True, rough=1)
m_xr = g.material((0.85, 0.70, 1.0, 0.7), (0.5, 0.3, 0.9), blend=True, double=True)
globe = g.node("x_globe", g.mesh(sphere(0.16, 40, 20, c_x), m_x))
glow = g.node("x_glow", g.mesh(sphere(0.2, 32, 16), m_xg))
ring = g.node("x_ring", g.mesh(annulus(0.24, 0.31, 72), m_xr), r=quat_x(-20))
spin = g.node("x_spin", children=[globe, ring])
float_n = g.node("x_float", t=(0, 0, 0), children=[spin, glow])
g.node("planet_x", children=[float_n], root=True)
t, v = spin_y_keys(10.0)
g.animation("x_idle", [(spin, "rotation", t, v),
                       (float_n, "translation", [0, 1.5, 3], [(0, 0, 0), (0, 0.04, 0), (0, 0, 0)]),
                       (glow, "scale", [0, 1, 2], [(1, 1, 1), (1.12, 1.12, 1.12), (1, 1, 1)])])
save(g, "planet_x")

# ---------- Planet X station: pad + schematic hologram rings ----------
g = GLB()
m_pad = g.material(NAVY, (0.02, 0.02, 0.07), rough=0.35)
m_rim = g.material((0.8, 0.55, 1, 1), (0.55, 0.28, 0.95), double=True)
m_ring = g.material((0.3, 0.9, 1.0, 1), (0.2, 0.75, 0.95))
m_sun = g.material((1, 1, 1, 1), (1.0, 0.75, 0.2))
m_dot = g.material((1, 1, 1, 1), (0.08, 0.08, 0.08), rough=0.7)
m_beam = g.material((0.6, 0.4, 1, 0.18), (0.4, 0.2, 0.8), blend=True, double=True)
y = XST_DIAG_Y
rings = merge(*[torus(xst_ring(i), 0.003, 72, 5) for i in range(8)])
rings = (rings[0] + [0, y, 0], rings[1], rings[2], None)
dots = []
for i, (pid, *_r) in enumerate(PLANETS):
    ang = math.radians(-70 + 20 * i)   # far side (+x), away from the markers
    c = (xst_ring(i) * math.cos(ang), y, xst_ring(i) * math.sin(ang))
    s = sphere(0.014 + 0.0025 * (i >= 4), 12, 8, CFN[pid])
    dots.append((s[0] + c, s[1], s[2], s[3]))
sun_s = sphere(0.045, 20, 10, lambda n: (1, 0.85, 0.3))
parts = [(cylinder(0.80, 0.06, 72, r_top=0.76), m_pad),
         (merge(annulus(0.70, 0.75, 96, 0.062), annulus(0.06, 0.08, 32, 0.062)), m_rim),
         (rings, m_ring),
         ((sun_s[0] + [0, y, 0], sun_s[1], sun_s[2], sun_s[3]), m_sun),
         (merge(*dots), m_dot),
         (cylinder(0.72, y - 0.08, 72, y0=0.065, r_top=0.70), m_beam)]
g.node("x_station", g.multi_mesh(parts), root=True)
save(g, "x_station")

# ---------- Planet X position marker (one per mission) ----------
g = GLB()
m_x = g.material((1, 1, 1, 1), (0.35, 0.10, 0.65), rough=0.5)
m_xg = g.material((0.75, 0.40, 1.0, 0.28), (0.55, 0.25, 0.95), blend=True, rough=1)
ball = g.node("marker_ball", g.mesh(sphere(0.028, 20, 10, c_x), m_x))
glow = g.node("marker_glow", g.mesh(sphere(0.042, 16, 8), m_xg))
bob = g.node("marker_bob", children=[ball, glow])
g.node("x_marker", children=[bob], root=True)
g.animation("marker_pulse", [(glow, "scale", [0, 0.8, 1.6], [(1, 1, 1), (1.35, 1.35, 1.35), (1, 1, 1)]),
                             (bob, "translation", [0, 0.8, 1.6], [(0, 0, 0), (0, 0.015, 0), (0, 0, 0)])])
save(g, "x_marker")

# ---------- buttons (pedestal + glowing push cap) ----------
for name, cap, cap_e in (("button_gold", GOLD, GOLD_E), ("button_cyan", (0.25, 0.85, 1, 1), CYAN_E)):
    g = GLB()
    m_b = g.material(NAVY, (0.02, 0.02, 0.07), metal=0.4, rough=0.35)
    m_c = g.material(cap, cap_e, rough=0.3)
    m_r = g.material((1, 1, 1, 1), (0.6, 0.6, 0.6), double=True)
    base = g.node("btn_base", g.multi_mesh([(cylinder(0.14, 0.07, 40, r_top=0.12), m_b),
                                            (annulus(0.118, 0.13, 40, 0.0705), m_r)]))
    capn = g.node("btn_cap", g.mesh(cylinder(0.09, 0.035, 40, y0=0.0, r_top=0.08), m_c), t=(0, 0.07, 0))
    g.node(name, children=[base, capn], root=True)
    g.animation("btn_pulse", [(capn, "scale", [0, 0.9, 1.8], [(1, 1, 1), (1.08, 1.5, 1.08), (1, 1, 1)])])
    save(g, name)

# ---------- board stand (low holo pad placed under each board) ----------
g = GLB()
m_b = g.material(NAVY, (0.02, 0.02, 0.07), metal=0.4, rough=0.35)
m_r = g.material((0.3, 0.9, 1, 1), CYAN_E, double=True)
m_gd = g.material(GOLD, GOLD_E, metal=0.6, rough=0.3)
parts = [(cylinder(0.42, 0.05, 48, r_top=0.40), m_b),
         (annulus(0.34, 0.38, 48, 0.051), m_r),
         (cylinder(0.025, 0.85, 16, y0=0.05), m_gd)]
g.node("holo_pad", g.multi_mesh(parts), root=True)
save(g, "holo_pad")

# ---------- stars dome ----------
rng = np.random.default_rng(7)
g = GLB()
groups = {k: [] for k in ("w", "g", "c")}
for k in range(140):
    th = rng.uniform(0, 2 * math.pi); el = rng.uniform(0.15, 1.2)
    rad = rng.uniform(3.4, 4.6)
    c = np.array([rad * math.cos(el) * math.cos(th), 0.6 + rad * math.sin(el), rad * math.cos(el) * math.sin(th)])
    groups["wgc"[k % 3]].append(octa(c, rng.uniform(0.012, 0.035)))
# a few big 4-point sparkle stars
for k in range(10):
    th = 2 * math.pi * k / 10 + 0.3
    c = np.array([2.6 * math.cos(th), 2.2 + 0.4 * math.sin(3 * th), 2.6 * math.sin(th)])
    groups["g"].append(octa(c, 0.06))
mats = {"w": g.material((1, 1, 1, 1), (0.95, 0.95, 1.0)),
        "g": g.material(GOLD, (1.0, 0.8, 0.3)),
        "c": g.material((0.4, 0.9, 1, 1), (0.35, 0.85, 1.0))}
stars = g.node("stars_rot", g.multi_mesh([(merge(*v), mats[k]) for k, v in groups.items()]))
g.node("stars", children=[stars], root=True)
t, v = spin_y_keys(180.0)
g.animation("stars_drift", [(stars, "rotation", t, v)])
save(g, "stars")

# ---------- decorative: floating crystals / mini satellite ring ----------
g = GLB()
m_c = g.material((0.65, 0.45, 1, 0.85), (0.45, 0.25, 0.9), blend=True)
m_g = g.material(GOLD, GOLD_E, metal=0.6, rough=0.3)
crys, gold = [], []
for k in range(8):
    a = 2 * math.pi * k / 8 + 0.2
    c = np.array([3.35 * math.cos(a), 0.9 + 0.25 * (k % 3), 3.35 * math.sin(a)])
    o = octa(c, 0.07)
    o = (o[0] * [1, 1.8, 1] - c * [0, 0.8, 0], o[1], o[2], None)
    crys.append(o)
    gold.append(torus(0.06, 0.006, 24, 6))
    gold[-1] = (gold[-1][0] + c - [0, 0.12, 0], gold[-1][1], gold[-1][2], None)
deco = g.node("deco_rot", g.multi_mesh([(merge(*crys), m_c), (merge(*gold), m_g)]))
g.node("space_deco", children=[deco], root=True)
t, v = spin_y_keys(90.0, reverse=True)
g.animation("deco_drift", [(deco, "rotation", t, v)])
save(g, "space_deco")

print("models:", sorted(os.listdir(OUT)))
