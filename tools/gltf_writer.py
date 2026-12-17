"""Minimal, dependency-light glTF 2.0 binary (GLB) writer with meshes,
vertex colours, PBR materials, node hierarchy and keyframe animations."""
import json, struct, math
import numpy as np


class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.g = {"asset": {"version": "2.0", "generator": "planets-explorer-lab"},
                  "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [],
                  "materials": [], "accessors": [], "bufferViews": [], "buffers": []}
        self.anims = []

    # ---------- low level ----------
    def _view(self, data: bytes, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        bv = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if target:
            bv["target"] = target
        self.bin += data
        self.g["bufferViews"].append(bv)
        return len(self.g["bufferViews"]) - 1

    def _acc(self, arr, typ, target=None, minmax=False, ctype=5126):
        arr = np.ascontiguousarray(arr)
        bv = self._view(arr.tobytes(), target)
        a = {"bufferView": bv, "componentType": ctype, "count": int(arr.shape[0]), "type": typ}
        if minmax:
            if arr.ndim == 1:
                a["min"], a["max"] = [float(arr.min())], [float(arr.max())]
            else:
                a["min"], a["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        self.g["accessors"].append(a)
        return len(self.g["accessors"]) - 1

    # ---------- public ----------
    def material(self, color=(1, 1, 1, 1), emissive=(0, 0, 0), metal=0.0, rough=0.6,
                 blend=False, double=False, name=None):
        m = {"pbrMetallicRoughness": {"baseColorFactor": [float(c) for c in color],
                                      "metallicFactor": metal, "roughnessFactor": rough},
             "emissiveFactor": [float(c) for c in emissive]}
        if blend:
            m["alphaMode"] = "BLEND"
        if double:
            m["doubleSided"] = True
        if name:
            m["name"] = name
        self.g["materials"].append(m)
        return len(self.g["materials"]) - 1

    def mesh(self, geo, mat, name=None):
        pos, nrm, idx, col = geo
        attrs = {"POSITION": self._acc(pos.astype(np.float32), "VEC3", 34962, True),
                 "NORMAL": self._acc(nrm.astype(np.float32), "VEC3", 34962)}
        if col is not None:
            attrs["COLOR_0"] = self._acc(col.astype(np.float32), "VEC4", 34962)
        ind = self._acc(idx.astype(np.uint16).ravel(), "SCALAR", 34963, True, ctype=5123)
        self.g["meshes"].append({"primitives": [{"attributes": attrs, "indices": ind, "material": mat}],
                                 **({"name": name} if name else {})})
        return len(self.g["meshes"]) - 1

    def multi_mesh(self, parts, name=None):
        """parts: list of (geo, mat) -> one mesh with several primitives"""
        prims = []
        for geo, mat in parts:
            pos, nrm, idx, col = geo
            attrs = {"POSITION": self._acc(pos.astype(np.float32), "VEC3", 34962, True),
                     "NORMAL": self._acc(nrm.astype(np.float32), "VEC3", 34962)}
            if col is not None:
                attrs["COLOR_0"] = self._acc(col.astype(np.float32), "VEC4", 34962)
            ind = self._acc(idx.astype(np.uint16).ravel(), "SCALAR", 34963, True, ctype=5123)
            prims.append({"attributes": attrs, "indices": ind, "material": mat})
        self.g["meshes"].append({"primitives": prims, **({"name": name} if name else {})})
        return len(self.g["meshes"]) - 1

    def node(self, name, mesh=None, t=None, r=None, s=None, children=None, root=False):
        n = {"name": name}
        if mesh is not None:
            n["mesh"] = mesh
        if t is not None:
            n["translation"] = [float(v) for v in t]
        if r is not None:
            n["rotation"] = [float(v) for v in r]
        if s is not None:
            n["scale"] = [float(v) for v in s]
        if children:
            n["children"] = children
        self.g["nodes"].append(n)
        i = len(self.g["nodes"]) - 1
        if root:
            self.g["scenes"][0]["nodes"].append(i)
        return i

    def animation(self, name, channels):
        """channels: list of (node, path, times, values) path in translation/rotation/scale"""
        samplers, chans = [], []
        for node, path, times, values in channels:
            ti = self._acc(np.asarray(times, np.float32), "SCALAR", None, True)
            vi = self._acc(np.asarray(values, np.float32), "VEC4" if path == "rotation" else "VEC3")
            samplers.append({"input": ti, "output": vi, "interpolation": "LINEAR"})
            chans.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
        self.anims.append({"name": name, "samplers": samplers, "channels": chans})

    def save(self, path):
        if self.anims:
            self.g["animations"] = self.anims
        while len(self.bin) % 4:
            self.bin.append(0)
        self.g["buffers"] = [{"byteLength": len(self.bin)}]
        js = json.dumps(self.g, separators=(",", ":")).encode()
        js += b" " * ((4 - len(js) % 4) % 4)
        total = 12 + 8 + len(js) + 8 + len(self.bin)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total))
            f.write(struct.pack("<I4s", len(js), b"JSON")); f.write(js)
            f.write(struct.pack("<I4s", len(self.bin), b"BIN\x00")); f.write(bytes(self.bin))


# ---------------- geometry helpers ----------------
def _rgba(col, n):
    c = np.array(col if len(col) == 4 else (*col, 1.0), np.float32)
    return np.tile(c, (n, 1))


def sphere(r, seg=32, rings=16, color_fn=None):
    pos, nrm = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg + 1):
            ph = 2 * math.pi * j / seg
            n = (math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            nrm.append(n); pos.append([r * v for v in n])
    idx = []
    for i in range(rings):
        for j in range(seg):
            a = i * (seg + 1) + j; b = a + seg + 1
            idx += [[a, a + 1, b], [b, a + 1, b + 1]]
    pos, nrm = np.array(pos), np.array(nrm)
    col = None
    if color_fn is not None:
        col = np.array([(*color_fn(n), 1.0) for n in nrm])
    return pos, nrm, np.array(idx), col


def torus(R, r, seg=96, tseg=8):
    pos, nrm = [], []
    for i in range(seg + 1):
        u = 2 * math.pi * i / seg
        cu, su = math.cos(u), math.sin(u)
        for j in range(tseg + 1):
            v = 2 * math.pi * j / tseg
            cv, sv = math.cos(v), math.sin(v)
            pos.append(((R + r * cv) * cu, r * sv, (R + r * cv) * su))
            nrm.append((cv * cu, sv, cv * su))
    idx = []
    for i in range(seg):
        for j in range(tseg):
            a = i * (tseg + 1) + j; b = a + tseg + 1
            idx += [[a, b, a + 1], [b, b + 1, a + 1]]
    return np.array(pos), np.array(nrm), np.array(idx), None


def annulus(r0, r1, seg=96, y=0.0, color_fn=None):
    """flat ring facing +Y (use double-sided material)"""
    pos, nrm, col = [], [], []
    for i in range(seg + 1):
        u = 2 * math.pi * i / seg
        for rr in (r0, r1):
            pos.append((rr * math.cos(u), y, rr * math.sin(u))); nrm.append((0, 1, 0))
            if color_fn:
                col.append((*color_fn((rr - r0) / (r1 - r0 + 1e-9)), 1.0))
    idx = []
    for i in range(seg):
        a = 2 * i
        idx += [[a, a + 2, a + 1], [a + 1, a + 2, a + 3]]
    return np.array(pos), np.array(nrm), np.array(idx), (np.array(col) if col else None)


def cylinder(r, h, seg=48, y0=0.0, r_top=None):
    """closed cylinder from y0 to y0+h (optionally a cone frustum)"""
    rt = r if r_top is None else r_top
    pos, nrm, idx = [], [], []
    slope = (r - rt) / h if h else 0
    for i in range(seg + 1):
        u = 2 * math.pi * i / seg; c, s = math.cos(u), math.sin(u)
        L = math.hypot(1, slope)
        pos += [(r * c, y0, r * s), (rt * c, y0 + h, rt * s)]
        nrm += [(c / L, slope / L, s / L)] * 2
    for i in range(seg):
        a = 2 * i
        idx += [[a, a + 1, a + 2], [a + 1, a + 3, a + 2]]
    for yy, rr, ny in ((y0 + h, rt, 1), (y0, r, -1)):
        c0 = len(pos); pos.append((0, yy, 0)); nrm.append((0, ny, 0))
        for i in range(seg + 1):
            u = 2 * math.pi * i / seg
            pos.append((rr * math.cos(u), yy, rr * math.sin(u))); nrm.append((0, ny, 0))
        for i in range(seg):
            if ny > 0:
                idx.append([c0, c0 + 2 + i, c0 + 1 + i])
            else:
                idx.append([c0, c0 + 1 + i, c0 + 2 + i])
    return np.array(pos), np.array(nrm), np.array(idx), None


def octa(center, s):
    cx, cy, cz = center
    v = [(s, 0, 0), (-s, 0, 0), (0, s, 0), (0, -s, 0), (0, 0, s), (0, 0, -s)]
    faces = [(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]
    pos, nrm, idx = [], [], []
    for f in faces:
        p = [np.array(v[k]) for k in f]
        n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n)
        b = len(pos)
        for q in p:
            pos.append(q + center); nrm.append(n)
        idx.append([b, b + 1, b + 2])
    return np.array(pos), np.array(nrm), np.array(idx), None


def merge(*geos):
    P, N, I, C = [], [], [], []
    off = 0; any_col = any(g[3] is not None for g in geos)
    for p, n, i, c in geos:
        P.append(p); N.append(n); I.append(i + off)
        if any_col:
            C.append(c if c is not None else _rgba((1, 1, 1), len(p)))
        off += len(p)
    return np.vstack(P), np.vstack(N), np.vstack(I), (np.vstack(C) if any_col else None)


def quat_y(deg):
    a = math.radians(deg) / 2
    return (0.0, math.sin(a), 0.0, math.cos(a))


def quat_x(deg):
    a = math.radians(deg) / 2
    return (math.sin(a), 0.0, 0.0, math.cos(a))


def spin_y_keys(duration, reverse=False):
    """4 x 90deg keys -> continuous seamless loop around Y"""
    times = [duration * k / 4 for k in range(5)]
    sign = -1 if reverse else 1
    vals = [quat_y(sign * 90 * k) for k in range(5)]
    return times, vals
