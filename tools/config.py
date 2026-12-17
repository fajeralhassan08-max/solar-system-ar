"""Shared layout config for the Planet Explorer Lab (MyWebAR)."""
import math

# ---- Hosting (change these two lines if your GitHub user/repo differ) ----
GH_USER = "fajeralhassan08-max"
GH_REPO = "planets-explorer-lab"
ASSET_BASE = f"https://cdn.jsdelivr.net/gh/{GH_USER}/{GH_REPO}@main/assets"
PAGE_BASE = f"https://{GH_USER}.github.io/{GH_REPO}/lab/index.html"

# ---- Solar system (representative, NOT to scale) ----
SUN_Y = 0.36          # height of sun centre / orbit plane above floor
SUN_R = 0.17
PLANETS = [
    # id, arabic, orbit radius, planet radius, seconds per orbit (representative), start angle deg
    ("mercury", "عطارد",  0.28, 0.030,  4.0,  20),
    ("venus",   "الزهرة", 0.38, 0.045,  6.0, 140),
    ("earth",   "الأرض",  0.48, 0.048,  8.0, 260),
    ("mars",    "المريخ", 0.58, 0.038, 11.0,  60),
    ("jupiter", "المشتري", 0.74, 0.090, 20.0, 200),
    ("saturn",  "زحل",    0.98, 0.078, 30.0, 320),
    ("uranus",  "أورانوس", 1.17, 0.060, 42.0, 100),
    ("neptune", "نبتون",  1.34, 0.058, 55.0, 230),
]

# ---- Planet X station (schematic, equal spacing) ----
XST_POS = (2.2, 0.0, 0.2)     # station centre on the floor
XST_DIAG_Y = 0.30             # hologram height
XST_R0, XST_DR = 0.12, 0.072  # ring i radius = R0 + i*DR
# mission -> (inner planet index, outer planet index)
MISSIONS = [(0, 1), (2, 3), (4, 5), (5, 6), (6, 7)]


def xst_ring(i):
    return XST_R0 + i * XST_DR


def mission_marker_local(k):
    """Local (x,z) of Planet X marker for mission k (0-based) on the station.
    Markers fan out toward -x (the side facing the lab centre / viewer)."""
    a, b = MISSIONS[k]
    r = (xst_ring(a) + xst_ring(b)) / 2
    ang = math.radians(180 + (-56 + 28 * k))
    return (r * math.cos(ang), r * math.sin(ang))
