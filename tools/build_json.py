"""Builds planets_webar.json using ONLY the object / behaviour types present in the
reference MyWebAR export (mywebar_magic_lab.json):
  object_list_id 12 (v533)  light       vars: Color, Intensity
  object_list_id 2  (v524)  3D model    vars: url
  object_list_id 1  (v521)  image       vars: url, Alpha_Transparency
  behaviour_list_id 7       play model animation  vars: Index, Loop, Stop_animation_on_last_frame, Delay
  behaviour_list_id 1       open link on tap       vars: url, target
"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from config import *

OUT = sys.argv[1]
TS = "2026-12-17T12:00:00.000000Z"
objects = []
_oid = [-700000000]
_bid = [9200000]


def nid():
    v = _oid[0]; _oid[0] -= 100; return v


def bid():
    _bid[0] += 1; return _bid[0]


def face_center(x, z):
    return round(math.atan2(-x, -z), 4)


def obj(list_id, ver, caption, vars_, pos=(0, 0, 0), rot_y=0.0, scale=1.0, visible=True, behaviours=()):
    oid = nid()
    o = {"id": oid, "object_list_id": list_id, "caption_tooltip": caption,
         "transform_pos_x": round(pos[0], 4), "transform_pos_y": round(pos[1], 4), "transform_pos_z": round(pos[2], 4),
         "transform_rot_x": 0, "transform_rot_y": rot_y, "transform_rot_z": 0, "transform_rot_w": 0,
         "transform_scale": 1, "scene_template_transform": "", "vars": vars_,
         "created_at": TS, "updated_at": TS,
         "transform_scale_x": scale, "transform_scale_y": scale, "transform_scale_z": scale,
         "visible": visible, "object_list_version_id": ver, "behaviours": []}
    for kind, arg in behaviours:
        if kind == "anim":
            bv = {"Index": "0", "Loop": "1", "Stop_animation_on_last_frame": "1", "Delay": "0"}; bl = 7
        else:
            bv = {"url": f"{PAGE_BASE}#{arg}", "target": "_blank"}; bl = 1
        o["behaviours"].append({"id": bid(), "behaviour_list_id": bl, "page_object_id": oid,
                                "source_page_object_id": oid, "vars": bv,
                                "created_at": TS, "updated_at": TS})
    objects.append(o)
    return o


def light(color, intensity):
    return obj(12, 533, f"Color {color}, Intensity {intensity.rstrip('0').rstrip('.') if '.' in intensity else intensity}",
               {"Color": color, "Intensity": intensity})


def model(name, pos=(0, 0, 0), rot_y=0.0, scale=1.0, behaviours=(), caption=None):
    return obj(2, 524, caption or f"{name}.glb", {"url": f"{ASSET_BASE}/models/{name}.glb"}, pos, rot_y, scale,
               behaviours=behaviours)


def image(name, pos, rot_y=0.0, scale=1.0, behaviours=(), caption=None):
    return obj(1, 521, caption or f"{name}.png",
               {"url": f"{ASSET_BASE}/img/{name}.png", "Alpha_Transparency": "1"}, pos, rot_y, scale,
               behaviours=behaviours)


A = [("anim", None)]
def link(h): return [("link", h)]

# ---------------- lights ----------------
light("0xffffff", "1.0")
light("0xb9a4ff", "0.6")

# ---------------- environment ----------------
model("lab_floor")
model("stars", behaviours=A)
model("space_deco", behaviours=A)
model("solar_platform")

# ---------------- welcome ----------------
image("title_main", (0, 2.62, -2.3), 0.0, 2.2)
image("welcome_panel", (0, 1.62, -2.26), 0.0, 1.5)
model("button_gold", (0, 0, -1.82), 0.0, 1.0, A + link("start"), caption="btn_start.glb")
image("label_start", (0, 0.32, -1.82), 0.0, 0.45, link("start"))

# ---------------- solar system station ----------------
SUNP = (0, SUN_Y, 0)
model("sun", SUNP, behaviours=A)
image("label_sun", (0, SUN_Y + 0.33, 0), 0.0, 0.3)
for pid, ar, *_ in PLANETS:
    model(f"orbit_{pid}", SUNP, caption=f"orbit_{pid}.glb ({ar})")
for pid, ar, *_ in PLANETS:
    model(f"planet_{pid}", SUNP, behaviours=A + link(f"planet-{pid}"), caption=f"planet_{pid}.glb ({ar})")
ib = (-1.6, -1.72)
model("holo_pad", (ib[0], 0, ib[1]), face_center(*ib), caption="pad_info.glb")
image("info_board", (ib[0], 1.32, ib[1]), face_center(*ib), 0.9)
image("label_scale_note", (0, 0.24, 1.58), 0.0, 0.95)
model("button_cyan", (-1.3, 0, 1.9), 0.0, 1.0, A + link("orbits"), caption="btn_orbits.glb")
image("label_orbits", (-1.3, 0.32, 1.9), 0.0, 0.5, link("orbits"))

# ---------------- pattern station (left) ----------------
pc = (-2.25, 0.2)
ry = face_center(*pc)
model("holo_pad", (pc[0], 0, pc[1]), ry, caption="pad_pattern.glb")
image("pattern_board", (pc[0], 1.36, pc[1]), ry, 0.9)
toward = (math.sin(ry), math.cos(ry))
for k, y in zip((1, 2, 3), (0.74, 0.59, 0.44)):
    p = (pc[0] + 0.16 * toward[0], y, pc[1] + 0.16 * toward[1])
    image(f"pattern_opt_{k}", p, ry, 0.6, link(f"pattern-{k}"))

# ---------------- Planet X station (right) ----------------
sx, _, sz = XST_POS
model("x_station", (sx, 0, sz))
model("planet_x", (sx, 1.0, sz), 0.0, 0.8, A + link("missions"))
image("label_planet_x", (sx, 1.42, sz), round(-math.pi / 2, 4), 0.36, link("missions"))
for k in range(5):
    lx, lz = mission_marker_local(k)
    p = (sx + lx, XST_DIAG_Y, sz + lz)
    model("x_marker", p, behaviours=A + link(f"mission-{k + 1}"), caption=f"x_marker_mission{k + 1}.glb")
    image(f"x_num_{k + 1}", (p[0], XST_DIAG_Y + 0.11, p[2]), round(-math.pi / 2, 4), 0.17, link(f"mission-{k + 1}"))
xb = (2.35, -0.95)
model("holo_pad", (xb[0], 0, xb[1]), face_center(*xb), caption="pad_xstation.glb")
image("xstation_board", (xb[0], 1.25, xb[1]), face_center(*xb), 0.9)

# ---------------- final assessment ----------------
model("button_gold", (1.3, 0, 1.9), 0.0, 1.0, A + link("result"), caption="btn_result.glb")
image("label_result", (1.3, 0.32, 1.9), 0.0, 0.45, link("result"))

proj = {"objects": objects, "isMywebarProject": True}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(proj, f, ensure_ascii=False, indent=2)
print(len(objects), "objects,", sum(len(o["behaviours"]) for o in objects), "behaviours")
