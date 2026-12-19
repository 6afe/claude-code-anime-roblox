#!/usr/bin/env python3
"""hair_clumps.py — first-principles anime hair CLUMP mesh generator (v1.11).

WHY: v1.10 hair was 20-30 CornerWedge primitives: from R6 distance they
read as scattered thorns on a helmet. Anime hair is drawn as a few big
CLUMPS (locks): each one wide at the root, swelling slightly, tapering
to one point, flowing in an S, stacked in layers over a scalp shell.
This module builds exactly that from numbers (no kits, no ready-made
assets): every clump = a lens cross-section swept along a Catmull-Rom
spine with a width/thickness profile, every style = a table of clumps
+ a scalp-cap spec. Output is per-ROLE meshes (Base/Shade/Deep/
Highlight/Tip/Accent) so Studio can weld one MeshPart per role and
colour it from Hair.celPalette (cel look without textures).

Coordinate frame (same as hair_recipes.luau): origin = Head centre,
Head = 1.2 cube, front = -Z, +Y up, +X = character's left side mirror
irrelevant (all styles symmetric unless stated).

Numpy only. Pure functions; no file IO except write_obj/write_all.
CLI:  python hair_clumps.py [outdir]   -> writes <style>.obj per style
      and output/hair_mesh_metrics.json
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
HEAD_HALF = 0.6
ROLES = ("Base", "Shade", "Deep", "Highlight", "Tip", "Accent")
LIGHT = np.array([-0.45, 0.62, -0.64])  # front-top-left, head space
LIGHT = LIGHT / np.linalg.norm(LIGHT)
RING = 8  # lens cross-section vertices


# ----------------------------------------------------------------- helpers
def _unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def catmull(points, n):
    """Open Catmull-Rom through points, n samples (endpoints included)."""
    P = [np.asarray(p, float) for p in points]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    segs = len(P) - 3
    out = []
    for i in range(n):
        t = i / (n - 1) * segs
        s = min(int(t), segs - 1)
        u = t - s
        p0, p1, p2, p3 = P[s], P[s + 1], P[s + 2], P[s + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u
                          + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)


def spike_spine(root, direction, length, bend=0.0, flick=0.0):
    """4-point spine: straight start, side `bend`, tip flicked up."""
    r = np.asarray(root, float)
    d = _unit(direction)
    up = np.array([0.0, 1.0, 0.0])
    side = up - d * np.dot(up, d)
    side = _unit(side) if np.linalg.norm(side) > 1e-6 else np.array([1., 0, 0])
    return [r, r + d * 0.34 * length,
            r + d * 0.70 * length + side * bend * length * 0.5,
            r + d * length + side * (bend + flick) * length]


# ------------------------------------------------------------------- clump
class Mesh:
    def __init__(self):
        self.v = []      # (x,y,z)
        self.f = []      # (a,b,c)
        self.role = []   # per face
        self.group = []  # per face: clump name

    def add(self, verts, faces, roles, name):
        base = len(self.v)
        self.v.extend(map(tuple, verts))
        for f, r in zip(faces, roles):
            self.f.append((f[0] + base, f[1] + base, f[2] + base))
            self.role.append(r)
            self.group.append(name)

    def arrays(self):
        return np.array(self.v, float), np.array(self.f, int)


def face_role(u, n, tier_roles=True):
    """Cel role of one clump face from its along-length u and normal n.
    Derived, not picked: root = Deep (scalp shadow), lit band =
    Highlight, underside = Shade, last 18% = Tip, rest Base."""
    lit = float(np.dot(n, LIGHT))
    if u < 0.14:
        return "Deep"
    if 0.20 < u < 0.62 and lit > 0.62:
        return "Highlight"
    if lit < -0.28:
        return "Shade"
    if u > 0.80:
        return "Tip"
    return "Base"


def stripe_role(u, lit, is_best):
    """Cel role from along-length u and the sector's light value: root =
    Deep, ONE highlight stripe (best-lit sector), dark sectors = Shade,
    last 20% = Tip. Bands stay straight along the lock."""
    if u < 0.14:
        return "Deep"
    if u > 0.80:
        return "Tip"
    if is_best and lit > 0.35 and 0.16 < u < 0.76:
        return "Highlight"
    if lit < -0.20:
        return "Shade"
    return "Base"


def build_clump(spine_pts, w0, t0, *, seg=9, wpow=0.85, bulge=0.22,
                tip_w=0.0, role=None, ref=None, name="clump", twist=0.0):
    """Sweep a lens cross-section along the spine.

    w0/t0   root width (tangent to scalp) / thickness (off the scalp)
    wpow    taper exponent: <1 keeps width long then snaps to the point
    bulge   mid-length swell (anime locks swell before they taper)
    ref     reference 'outward' vector that fixes the blade's flat side
    """
    pts = catmull(spine_pts, seg + 1)
    T = np.gradient(pts, axis=0)
    T = np.array([_unit(t) for t in T])
    R = _unit(ref) if ref is not None else _unit(pts[0] - np.array([0, 0.05, 0]))
    verts, rings = [], []
    for i, (p, t) in enumerate(zip(pts, T)):
        u = i / seg
        w = w0 * ((1 - u) ** wpow) * (1 + bulge * math.sin(math.pi * u)) \
            + tip_w * u
        th = t0 * (1 - u ** 1.4) * (1 + 0.15 * math.sin(math.pi * u))
        S = np.cross(t, R)
        if np.linalg.norm(S) < 1e-5:
            S = np.cross(t, [0.0, 0.0, 1.0])
        S = _unit(S)
        B = _unit(np.cross(S, t))
        if i == seg:  # welded apex: one vertex, no duplicate ring
            rings.append(len(verts))
            verts.append(p)
            continue
        if i == seg // 2:
            mid_SB = (S, B, w, th)
        ring = []
        for k in range(RING):
            a = 2 * math.pi * k / RING + twist * u
            ring.append(p + S * math.cos(a) * w / 2 + B * math.sin(a) * th / 2)
        rings.append(len(verts))
        verts.extend(ring)
    faces, roles = [], []
    c0 = pts.mean(axis=0)
    # STRIPE roles: one lit value per ring sector (ellipse normal at the
    # mid ring) -> straight cel bands along the lock, not per-triangle facets.
    mS, mB, mw, mth = mid_SB
    stripe = []
    for k in range(RING):
        ac = 2 * math.pi * (k + 0.5) / RING
        nn = _unit(mS * math.cos(ac) / max(mw, 1e-3) + mB * math.sin(ac) / max(mth, 1e-3))
        stripe.append(float(np.dot(nn, LIGHT)))
    kbest = int(np.argmax(stripe))
    for i in range(seg):
        for k in range(RING):
            a, b = rings[i] + k, rings[i] + (k + 1) % RING
            if i + 1 == seg:
                c = d = rings[i + 1]
            else:
                c, d = rings[i + 1] + k, rings[i + 1] + (k + 1) % RING
            quad = []
            for tri in ((a, c, b), (b, c, d)):
                V = [verts[j] for j in tri]
                n = np.cross(V[1] - V[0], V[2] - V[0])
                if np.linalg.norm(n) < 1e-12:
                    continue
                n = _unit(n)
                cen = sum(V) / 3
                sp = pts[min(i, seg)]
                if np.dot(n, cen - sp) < 0:
                    tri = (tri[0], tri[2], tri[1])
                    n = -n
                quad.append((tri, n))
            if not quad:
                continue
            # one role per QUAD (both triangles agree): no checkerboard facets
            rq = role or stripe_role((i + 0.5) / seg, stripe[k], k == kbest)
            for tri, _ in quad:
                faces.append(tri)
                roles.append(rq)
    return np.array(verts), faces, roles, name


# --------------------------------------------------------------------- cap
def build_cap(radius=0.70, expo=8.0, lim_front=26, lim_side=4, lim_back=-34,
              asym=0.0, role_top="Base", name="Cap", phis=44, rows=11):
    """Scalp shell: superellipsoid hugging the cube head, clipped below
    a per-azimuth elevation limit (front hairline high so the bangs own
    the forehead, sides above the ears, back down to the nape)."""
    def lim(phi):
        a = abs(phi)
        if a < 40:
            e = lim_front + (lim_side - lim_front) * _smooth(0, 40, a) * 0.0
        e = (lim_front if a < 38 else
             lim_front + (lim_side - lim_front) * _smooth(38, 70, a)
             if a < 110 else
             lim_side + (lim_back - lim_side) * _smooth(110, 150, a))
        return math.radians(e)

    verts, faces, roles = [], [], []
    grid = []
    for ip in range(phis):
        phi = 360 * ip / phis - 180  # 0 = front
        e0 = lim(phi)
        col = []
        for ir in range(rows):
            e = e0 + (math.pi / 2 - e0) * ir / (rows - 1)
            ph = math.radians(phi)
            d = np.array([math.cos(e) * math.sin(ph), math.sin(e),
                          -math.cos(e) * math.cos(ph)])
            p = radius * d / (abs(d[0]) ** expo + abs(d[1]) ** expo
                              + abs(d[2]) ** expo) ** (1 / expo)
            p = p + np.array([0, 0.02, 0])
            col.append(len(verts))
            verts.append(p)
        grid.append(col)
    V = np.array(verts)
    for ip in range(phis):
        jp = (ip + 1) % phis
        for ir in range(rows - 1):
            a, b = grid[ip][ir], grid[jp][ir]
            c, d = grid[ip][ir + 1], grid[jp][ir + 1]
            for tri in ((a, b, c), (b, d, c)):
                P = [V[j] for j in tri]
                n = np.cross(P[1] - P[0], P[2] - P[0])
                if np.linalg.norm(n) < 1e-12:
                    continue
                n = _unit(n)
                cen = sum(P) / 3
                if np.dot(n, cen - np.array([0, 0.0, 0])) < 0:
                    tri = (tri[0], tri[2], tri[1])
                    n = -n
                lit = float(np.dot(n, LIGHT))
                depth = ir / (rows - 1)  # 0 = lower rim, 1 = crown
                if depth < 0.16:
                    r = "Deep"
                elif lit > 0.66 and depth > 0.45:
                    r = "Highlight"
                elif lit < -0.08:
                    r = "Shade"
                else:
                    r = role_top
                faces.append(tri)
                roles.append(r)
    return V, faces, roles, name


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ styles
def _bangs(xs, lean, lows, *, w0=0.30, t0=0.09, y_root=0.63, z_root=-0.28,
           reach=-0.76, role=None, seg=8, spread=1.0):
    """Fringe clumps rooted at the crown front, falling over the brow.
    xs = root x per clump, lean = tip sideways offset, lows = tip y."""
    out = []
    for i, (x, ln, lo) in enumerate(zip(xs, lean, lows)):
        spine = [(x * 0.9, y_root, z_root), (x * 0.98, y_root + 0.03, -0.60),
                 (x * 1.04 * spread, 0.5 * (y_root + lo) + 0.06, reach + 0.01),
                 (x * 1.06 * spread + ln, lo, reach + 0.04)]
        out.append(dict(name=f"Bang{i}", spine=spine, w0=w0 * (1.1 if abs(x) < 0.2 else 1.0),
                        t0=t0, seg=seg, wpow=0.8, bulge=0.3, role=role,
                        ref=(x * 0.4, 0.4, -1.0)))
    return out


def _spike(name, root, d, L, w, t=0.16, bend=0.0, flick=0.0, **kw):
    return dict(name=name, spine=spike_spine(root, d, L, bend, flick), w0=w * 1.5,
                t0=max(t, 0.26), seg=kw.pop("seg", 9), wpow=kw.pop("wpow", 0.55),
                bulge=kw.pop("bulge", 0.12), ref=_unit(root), **kw)


def _mirror(c):
    m = dict(c)
    m["name"] = c["name"] + "_R"
    m["spine"] = [np.array([-p[0], p[1], p[2]]) for p in c["spine"]]
    if c.get("ref") is not None:
        r = np.asarray(c["ref"], float)
        m["ref"] = np.array([-r[0], r[1], r[2]])
    return m


def _tuft(name, root, d, L, w, n=3, fan=0.30, bend=0.14, flick=0.22, lenvar=0.22, t=0.30, side=(1, 0, 0)):
    """A TUFT = n fat blade locks sharing one S-curve, fanned a little,
    lengths staggered (long centre, shorter flanks) — how anime spikes
    are actually drawn (3 grouped masses, not 12 loose thorns)."""
    out = []
    d = _unit(d)
    sd = _unit(np.asarray(side, float) - d * np.dot(side, d))
    for j in range(n):
        o = (j - (n - 1) / 2)
        dd = _unit(d + sd * o * fan)
        Lj = L * (1 - lenvar * abs(o) / max(1, (n - 1) / 2))
        r = np.asarray(root, float) + sd * o * w * 0.55
        out.append(dict(name=f"{name}{j}", spine=spike_spine(r, dd, Lj, bend, flick),
                        w0=w * 0.86, t0=t, seg=9, wpow=0.52, bulge=0.26, ref=_unit(r)))
    return out


def style_spiky():
    cl = []
    # S-curved clumps overlap at their shoulders. A shorter lock breaks
    # the sweep on the temple opposite the long, off-center fringe.
    cl += _bangs([-.48,-.29,-.09,.14,.32,.52],
                 [-.23,-.22,-.04,-.14,.12,.17],
                 [.14,.24,.142,.18,.28,.133],w0=.43,y_root=.84,z_root=-.15,reach=-.81,t0=.14)
    for i,(x,tx,ty,tz,w) in enumerate([
        (-.50,-1.04,.54,.11,.49),(-.40,-.95,.92,.31,.66),
        (-.29,-.84,1.28,.16,.66),(-.13,-.46,1.48,.44,.81),
        (.06,.28,1.36,.74,.75),(.32,.78,1.17,.58,.69),
        (.44,.98,.72,.23,.57),(.49,1.03,.29,.46,.52),
        (-.28,-.62,.85,1.12,.73),(.18,.32,.70,1.29,.86)]):
        cl.append(dict(name='Tuft'+str(i),spine=[(x,.53,-.16),
            (x*1.2,.76,.02),(.54*tx,.40+.52*ty,.15+tz*.32),(tx,ty,tz)],
            w0=w,t0=.43,seg=9,wpow=.68,bulge=.26,ref=(x,.2,-1)))
    sb = dict(name="SideburnL", spine=[(-0.62, 0.30, -0.22), (-0.66, 0.08, -0.30),
                                       (-0.665, -0.14, -0.32), (-0.655, -0.30, -0.30)],
              w0=0.22, t0=0.08, seg=6, wpow=0.8, bulge=0.2, ref=(-1, 0, 0))
    cl += [sb, _mirror(sb)]
    return dict(cap=dict(), clumps=cl)


def style_wild_mane():
    """Enemy: heavy swept-back mane — fat blade locks hug the skull and
    hang down the back, two short swept horns, one ragged fringe."""
    cl = []
    cl += _bangs([-0.52, -0.33, -0.12, 0.08, 0.28, 0.48],
                 [-0.14, -0.08, -0.02, 0.10, 0.08, 0.16],
                 [0.20, 0.17, 0.22, 0.16, 0.24, 0.27], w0=0.33, role=None)
    cl += [_spike("HornL", (-0.30, 0.62, 0.0), (-0.55, 0.85, 0.45), 1.15, 0.50, 0.30, 0.16, 0.22),
           _spike("HornR", (0.30, 0.62, 0.0), (0.55, 0.85, 0.45), 1.00, 0.46, 0.30, -0.16, 0.22)]
    for i, (x, L, w) in enumerate([(-0.50, 1.55, 0.50), (-0.25, 2.00, 0.52), (0.0, 2.25, 0.54),
                                   (0.25, 2.05, 0.52), (0.50, 1.60, 0.50)]):
        sg = 1 if x >= 0 else -1
        spine = [(x * 0.9, 0.56, 0.18), (x * 1.0, 0.40, 0.66),
                 (x * 1.12 + sg * 0.05, -0.10, 0.90), (x * 1.2 + sg * 0.10, -L * 0.62 + 0.30, 0.86)]
        cl.append(dict(name=f"Mane{i}", spine=spine, w0=w, t0=0.26, seg=11,
                       wpow=0.7, bulge=0.25, ref=(0, 0.1, 1)))
    for sg, nm in ((-1, "L"), (1, "R")):
        cl.append(dict(name=f"SideLock{nm}", spine=[(sg * 0.60, 0.40, -0.05), (sg * 0.72, 0.05, 0.02),
                                                  (sg * 0.78, -0.45, 0.12), (sg * 0.76, -1.05, 0.28)],
                       w0=0.40, t0=0.16, seg=9, wpow=0.7, bulge=0.2, ref=(sg, 0, 0)))
    sb = dict(name="SideburnL", spine=[(-0.62, 0.30, -0.22), (-0.69, 0.05, -0.30),
                                       (-0.72, -0.25, -0.30), (-0.66, -0.55, -0.24)],
              w0=0.24, t0=0.08, seg=6, wpow=0.8, bulge=0.2, ref=(-1, 0, 0))
    cl += [sb, _mirror(sb)]
    return dict(cap=dict(lim_back=-45), clumps=cl)


def style_messy():
    cl = _bangs([-0.50, -0.30, -0.10, 0.10, 0.30, 0.50],
                [-0.12, 0.04, -0.07, 0.10, -0.04, 0.12],
                [0.26, 0.15, 0.22, 0.12, 0.25, 0.18], w0=0.28)
    cl += [_spike("T1", (-0.3, 0.62, -0.05), (-0.70, 0.70, -0.25), 0.85, 0.42, 0.17, 0.2, 0.3),
           _spike("T2", (0.0, 0.64, -0.08), (0.10, 1.0, -0.2), 0.80, 0.40, 0.17, -0.2, 0.3),
           _spike("T3", (0.3, 0.62, -0.02), (0.75, 0.65, -0.1), 0.90, 0.42, 0.17, -0.15, 0.3),
           _spike("T4", (-0.2, 0.60, 0.3), (-0.45, 0.45, 0.85), 0.85, 0.42, 0.17, 0.1, 0.25),
           _spike("T5", (0.22, 0.60, 0.32), (0.55, 0.30, 0.9), 0.90, 0.42, 0.17, -0.2, 0.25),
           _spike("T6", (0.0, 0.5, 0.45), (-0.1, 0.4, 0.95), 0.75, 0.4, 0.17, 0.2, 0.2)]
    sb = dict(name="SideburnL", spine=[(-0.62, 0.30, -0.22), (-0.66, 0.08, -0.30),
                                       (-0.665, -0.12, -0.31), (-0.65, -0.26, -0.28)],
              w0=0.21, t0=0.08, seg=6, wpow=0.8, bulge=0.2, ref=(-1, 0, 0))
    cl += [sb, _mirror(sb)]
    return dict(cap=dict(), clumps=cl)


def _long_back(n, x0, x1, y_top, y_bot, w, flare=0.10, z=0.50, role=None):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        yb = y_bot + 0.28 * math.sin(i * 2.1)
        spine = [(x * 0.92, y_top, z - 0.08), (x * 1.02, y_top - 0.5, z + 0.12),
                 (x * (1.10 + flare), (y_top + yb) / 2, z + 0.16),
                 (x * (1.06 + flare), yb, z + 0.10)]
        out.append(dict(name=f"Back{i}", spine=spine, w0=w, t0=0.16, seg=10,
                        wpow=0.8, bulge=0.15, role=role, ref=(0, 0.1, 1)))
    return out


def style_long_straight():
    cl = _bangs([-0.52, -0.30, -0.06, 0.18, 0.40, 0.55],
                [-0.14, -0.06, 0.0, 0.02, 0.06, 0.10],
                [0.26, 0.19, 0.15, 0.17, 0.23, 0.12], w0=0.30)
    cl += _long_back(7, -0.62, 0.62, 0.36, -2.0, 0.46)
    side = dict(name="FrameL", spine=[(-0.60, 0.44, -0.20), (-0.70, 0.10, -0.36),
                                      (-0.72, -0.50, -0.32), (-0.68, -1.15, -0.26)],
                w0=0.30, t0=0.10, seg=9, wpow=0.85, bulge=0.2, ref=(-1, 0, -0.2))
    cl += [side, _mirror(side)]
    cl.append(_spike("Ahoge", (0.0, 0.66, -0.10), (0.15, 1.0, -0.35), 0.75, 0.16, 0.10, 0.2, 0.5, detail=True))
    return dict(cap=dict(lim_back=-50), clumps=cl)


def style_twin_tails():
    cl = _bangs([-0.52, -0.30, -0.08, 0.10, 0.32, 0.52],
                [-0.10, -0.04, 0.0, 0.03, 0.05, 0.08],
                [0.27, 0.20, 0.15, 0.17, 0.21, 0.27], w0=0.30)
    for sgn, nm in ((-1, "L"), (1, "R")):
        for j, (dx, L, w) in enumerate([(0.0, 2.25, 0.56), (-0.22, 2.0, 0.46), (0.22, 1.9, 0.46)]):
            s = (sgn * 0.78, 0.46, 0.10)
            spine = [s, (sgn * (0.95 + dx * 0.2), 0.14, 0.14),
                     (sgn * (1.18 + dx), -0.80, 0.12),
                     (sgn * (1.28 + dx * 1.4), -L + 0.25, 0.08)]
            cl.append(dict(name=f"Tail{nm}{j}", spine=spine, w0=w, t0=0.26,
                           seg=11, wpow=0.9, bulge=0.18, ref=(sgn, 0.2, 0.6)))
        cl.append(dict(name=f"Tie{nm}", spine=[(sgn * 0.74, 0.58, 0.08), (sgn * 0.84, 0.42, 0.10),
                                           (sgn * 0.92, 0.30, 0.12), (sgn * 1.00, 0.20, 0.13)],
                       w0=0.40, t0=0.34, seg=4, wpow=0.1, bulge=0.1, role="Accent",
                       ref=(sgn, 0.3, 0.5), tip_w=0.30))
    return dict(cap=dict(lim_back=-20), clumps=cl)


def style_ponytail():
    cl = _bangs([-0.50, -0.30, -0.08, 0.14, 0.34, 0.52],
                [-0.10, -0.05, 0.0, 0.04, 0.07, 0.10],
                [0.26, 0.19, 0.14, 0.18, 0.22, 0.12], w0=0.31)
    for j, (dx, L, w) in enumerate([(-0.20, 2.1, 0.5), (0.0, 2.3, 0.56), (0.20, 2.0, 0.5)]):
        spine = [(dx * 0.5, 0.60, 0.45), (dx, 0.78, 0.95),
                 (dx * 1.4, 0.20, 1.45), (dx * 1.8, -L * 0.62, 1.50)]
        cl.append(dict(name=f"Pony{j}", spine=spine, w0=w, t0=0.24, seg=12,
                       wpow=0.9, bulge=0.2, ref=(0, 1, 0.3)))
    cl.append(dict(name="Tie", spine=[(0, 0.62, 0.42), (0, 0.70, 0.62), (0, 0.78, 0.80)],
                   w0=0.46, t0=0.40, seg=3, wpow=0.1, bulge=0.1, role="Accent",
                   ref=(0, 1, 0), tip_w=0.40))
    sb = dict(name="SideburnL", spine=[(-0.62, 0.30, -0.22), (-0.66, 0.08, -0.30),
                                       (-0.665, -0.14, -0.31), (-0.65, -0.30, -0.28)],
              w0=0.21, t0=0.08, seg=6, wpow=0.8, bulge=0.2, ref=(-1, 0, 0))
    cl += [sb, _mirror(sb)]
    return dict(cap=dict(lim_back=-30), clumps=cl)


def style_bob():
    cl = _bangs([-0.52, -0.31, -0.10, 0.11, 0.31, 0.52],
                [-0.04, -0.02, 0.0, 0.0, 0.02, 0.04],
                [0.26, 0.21, 0.19, 0.19, 0.21, 0.26], w0=0.31)
    for sgn, nm in ((-1, "L"), (1, "R")):
        for j, (zz, yb, w) in enumerate([(-0.28, -0.50, 0.40), (0.05, -0.62, 0.46), (0.38, -0.58, 0.46)]):
            spine = [(sgn * 0.60, 0.40, zz), (sgn * 0.71, 0.0, zz),
                     (sgn * 0.74, -0.34, zz + 0.02), (sgn * 0.64, yb, zz + 0.05)]
            cl.append(dict(name=f"Side{nm}{j}", spine=spine, w0=w, t0=0.14,
                           seg=8, wpow=0.55, bulge=0.1, ref=(sgn, 0, 0)))
    for i in range(5):
        x = -0.40 + 0.2 * i
        cl.append(dict(name=f"BackB{i}", spine=[(x, 0.30, 0.55), (x * 1.04, -0.10, 0.66),
                                                (x * 1.0, -0.40, 0.66), (x * 0.90, -0.60 + 0.06 * (i % 2), 0.60)],
                       w0=0.34, t0=0.14, seg=8, wpow=0.5, bulge=0.1, ref=(0, 0, 1)))
    return dict(cap=dict(lim_back=-25), clumps=cl)


STYLES = {
    "spiky": style_spiky, "wild_mane": style_wild_mane, "messy": style_messy,
    "long_straight": style_long_straight, "twin_tails": style_twin_tails,
    "ponytail": style_ponytail, "bob": style_bob,
}
# which styles belong to which archetype (enemy vs hero is a colour/
# face choice; wild_mane is the dedicated menacing enemy silhouette)


def build_style(name, lod="hero"):
    spec = STYLES[name]()
    mesh = Mesh()
    V, F, R, nm = build_cap(**spec["cap"])
    mesh.add(V, F, R, nm)
    seg_override = {"hero": None, "td": 6, "low": 4}[lod]
    for c in spec["clumps"]:
        if lod != "hero" and c.pop("detail", False):
            continue
        c.pop("detail", None)
        seg = c.pop("seg", 9)
        if seg_override:
            seg = min(seg, seg_override)
        nm_ = c.pop("name")
        spine = c.pop("spine")
        w0 = c.pop("w0")
        t0 = c.pop("t0")
        V, F, R, nm = build_clump(spine, w0, t0, seg=seg, name=nm_, **c)
        mesh.add(V, F, R, nm)
    fit_to_head(mesh)
    return mesh


def fit_to_head(mesh, gap=0.025):
    """Accessory fit pass: any vertex that ended up inside the 1.2 Head
    cube (clump roots, frame locks) is pushed out along its shallowest
    axis to `gap` studs off the surface, so nothing z-fights/clips the
    head or its decal."""
    lim = HEAD_HALF + gap
    for i, v in enumerate(mesh.v):
        a = [abs(v[0]), abs(v[1]), abs(v[2])]
        if max(a) < lim:
            ax = int(np.argmin([lim - x for x in a]))
            w = list(v)
            w[ax] = math.copysign(lim, v[ax] if v[ax] else 1.0)
            mesh.v[i] = tuple(w)


# ---------------------------------------------------------------- metrics
def metrics(mesh):
    V, F = mesh.arrays()
    out = {}
    out["tris"] = int(len(F))
    out["verts"] = int(len(V))
    out["width_studs"] = round(float(V[:, 0].max() - V[:, 0].min()), 2)
    out["top_studs"] = round(float(V[:, 1].max()), 2)
    out["bottom_studs"] = round(float(V[:, 1].min()), 2)
    out["depth_studs"] = round(float(V[:, 2].max() - V[:, 2].min()), 2)
    # penetration: vertices strictly inside the 1.2 head cube
    h = HEAD_HALF - 0.01
    inside = (abs(V[:, 0]) < h) & (abs(V[:, 1]) < h) & (abs(V[:, 2]) < h)
    out["head_penetration_verts"] = int(inside.sum())
    # eye clearance: front face window where the decal eyes live
    eye = ((V[:, 2] < -0.55) & (abs(V[:, 0]) < 0.50)
           & (V[:, 1] > -0.30) & (V[:, 1] < 0.12))
    out["eye_zone_verts"] = int(eye.sum())
    # role coverage by face area
    A = {}
    for f, r in zip(F, mesh.role):
        a = 0.5 * np.linalg.norm(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]))
        A[r] = A.get(r, 0.0) + a
    tot = sum(A.values()) or 1
    out["role_share"] = {k: round(v / tot, 3) for k, v in sorted(A.items())}
    out["clumps"] = len(set(mesh.group))
    # silhouette tips: count clump apexes that stick out of the 0.68 shell
    tips = 0
    seen = set()
    for f, g in zip(F, mesh.group):
        if g in seen or g == "Cap":
            continue
        seen.add(g)
    for g in seen:
        idx = sorted({i for f, gg in zip(F, mesh.group) if gg == g for i in f})
        far = max(np.linalg.norm(V[i] - np.array([0, 0.05, 0])) for i in idx)
        if far > 0.95:
            tips += 1
    out["protruding_clumps"] = tips
    return out


# --------------------------------------------------------------------- io
def write_obj(mesh, path, name="hair"):
    """Roblox-style OBJ (y up, front -z), one object per cel role so
    Studio welds one MeshPart per role and colours it from celPalette."""
    V, F = mesh.arrays()
    lines = [f"# {name} — hair_clumps.py v1.11 (generated, original)"]
    for v in V:
        lines.append(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}")
    for role in ROLES:
        idx = [i for i, r in enumerate(mesh.role) if r == role]
        if not idx:
            continue
        lines.append(f"o {name}_{role}")
        for i in idx:
            a, b, c = F[i] + 1
            lines.append(f"f {a} {b} {c}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "hair_meshes"
    outdir.mkdir(parents=True, exist_ok=True)
    allm = {}
    for s in STYLES:
        for lod in ("hero", "td", "low"):
            m = build_style(s, lod)
            allm.setdefault(s, {})[lod] = metrics(m)
            write_obj(m, outdir / f"{s}_{lod}.obj", f"{s}_{lod}")
    OUT.mkdir(exist_ok=True)
    (OUT / "hair_mesh_metrics.json").write_text(json.dumps(allm, indent=1))
    for s, d in allm.items():
        h = d["hero"]
        print(f"{s:14s} hero tris={h['tris']:5d} w={h['width_studs']} top={h['top_studs']} "
              f"bot={h['bottom_studs']} pen={h['head_penetration_verts']} "
              f"eye={h['eye_zone_verts']} clumps={h['clumps']} "
              f"td={d['td']['tris']} low={d['low']['tris']}")


if __name__ == "__main__":
    main()
