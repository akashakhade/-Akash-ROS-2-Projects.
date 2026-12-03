#!/usr/bin/env python3
"""
Fingerprint-inspired interdigitated electrode patterns for thin-film
piezoresistive (FSR-style) pressure sensors.

Each pattern has two electrodes, A and B, that interleave but never touch.
A pressure-sensitive layer (Velostat / carbon ink) placed on top bridges
A and B when pressed, so resistance drops as force increases.

Patterns (named after the three basic fingerprint types):
  1. whorl : two interleaved spirals in a fingertip-shaped oval
  2. loop  : nested hairpin curves (like a fingerprint "loop")
  3. arch  : stacked hill-shaped curves (like a fingerprint "arch")

All dimensions are in millimetres.

Outputs (in ./output):
  <name>_colored.png  A = orange, B = blue (to understand the design)
  <name>_black.svg    solid black, real scale (for printing, stencils,
                      or KiCad: File > Import > Graphics onto a copper layer)
  all_patterns.png    overview of all three

Usage:  python3 generate_patterns.py
"""
import os
import numpy as np
from shapely.geometry import LineString, MultiLineString
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

# ---------------- design parameters (edit these) ----------------
W = 0.4          # electrode line width (mm)
G = 0.4          # gap between A and B (mm)
PITCH = W + G    # centre-to-centre distance between neighbouring A and B lines
LEAD = 6.0       # length of the lead wires below the pattern (mm)
LEAD_SEP = 2.54  # spacing between the two lead pads (standard 0.1")
PAD = 1.5        # pad width at the end of each lead (mm)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def thick(lines):
    """Turn centre lines into filled copper shapes of width W."""
    return unary_union([l.buffer(W / 2, cap_style=1, join_style=1) for l in lines])


def pads(xa, xb, y):
    """Square pads at the ends of the leads."""
    sq = lambda x: LineString([(x, y), (x, y - PAD)]).buffer(PAD / 2, cap_style=3)
    return sq(xa), sq(xb)


# ------------------------------ WHORL ------------------------------
def whorl(turns=5.0, sx=1.0, sy=1.25):
    """Two interleaved Archimedean spirals, stretched into a fingertip oval.

    Spiral A: r = 2*PITCH * t / (2*pi)        (one line every 2*PITCH)
    Spiral B: same spiral rotated by 180 deg  -> sits exactly between A's turns
    """
    p = 2 * PITCH / min(sx, sy) * 1.02   # radial pitch; keeps the A-B gap >= G after stretching
    t0 = 1.2 * np.pi            # start a little away from the centre
    tA_end = 2 * np.pi * turns + np.radians(-80 + 90)   # A ends at -80 deg
    tB_end = tA_end + np.pi - np.radians(20)           # B ends at -100 deg, outermost

    def spiral(t_start, t_end, phase):
        t = np.linspace(t_start, t_end, 4000)
        r = p * t / (2 * np.pi)
        ang = t + phase - np.pi / 2
        return np.c_[sx * r * np.cos(ang), sy * r * np.sin(ang)]

    a = spiral(t0, tA_end, 0.0)
    b = spiral(t0, tB_end, np.pi)
    bottom = min(a[:, 1].min(), b[:, 1].min()) - 1.5

    # leads: go straight down from each spiral's outer end, then to the pads
    xa, xb = LEAD_SEP / 2, -LEAD_SEP / 2
    la = np.vstack([a, [[a[-1, 0], bottom], [xa, bottom - 2], [xa, bottom - LEAD]]])
    lb = np.vstack([b, [[b[-1, 0], bottom], [xb, bottom - 2], [xb, bottom - LEAD]]])
    pa, pb = pads(xa, xb, bottom - LEAD)
    return thick([LineString(la)]).union(pa), thick([LineString(lb)]).union(pb)


# ------------------------------ LOOP ------------------------------
def loop(n=12, height=4.0, tilt_deg=-12):
    """Nested hairpins opening downward (fingerprint 'loop').

    Even hairpins -> A, odd -> B.
    A's LEFT legs run down to a left bus, A's right legs stop (free ends).
    B's RIGHT legs run down to a right bus, B's left legs stop.
    So the two buses never have to cross each other.
    """
    A, B = [], []
    r0 = PITCH   # innermost radius leaves room for the centre core finger
    bus_y = -1.2
    for k in range(n):
        R = r0 + k * PITCH
        th = np.linspace(0, np.pi, 200)
        top = np.c_[R * np.cos(th), height + R * np.sin(th)]  # semicircle
        right_leg = [(R, height), (R, 0.0)]
        left_leg = [(-R, height), (-R, 0.0)]
        if k % 2 == 0:   # A: extend LEFT leg down to the left bus
            pts = [(R, 0.0)] + right_leg[:1] + [tuple(p) for p in top[1:]] + [(-R, bus_y)]
            A.append(pts)
        else:            # B: extend RIGHT leg down to the right bus
            pts = [(R, bus_y)] + right_leg[:1] + [tuple(p) for p in top[1:]] + [(-R, 0.0)]
            B.append(pts)
    Rmax = r0 + (n - 1) * PITCH
    a_left_xs = [-(r0 + k * PITCH) for k in range(0, n, 2)]
    b_right_xs = [(r0 + k * PITCH) for k in range(1, n, 2)]
    busA = [(min(a_left_xs), bus_y), (max(a_left_xs), bus_y)]
    busB = [(min(b_right_xs), bus_y), (max(b_right_xs), bus_y)]
    # Centre "core" finger of B inside the innermost A hairpin. It runs down to the
    # bus level and joins the right bus (A's right legs stop at y=0, above it).
    B_core = [(0.0, height), (0.0, bus_y), (min(b_right_xs), bus_y)]

    xa, xb = -Rmax / 2, Rmax / 2
    yl = bus_y - LEAD
    leadA = [((-Rmax + max(a_left_xs)) / 2, bus_y), ((-Rmax + max(a_left_xs)) / 2, yl)]
    leadB = [((Rmax + min(b_right_xs)) / 2, bus_y), ((Rmax + min(b_right_xs)) / 2, yl)]
    pa, pb = pads(leadA[0][0], leadB[0][0], yl)

    ea = thick([LineString(p) for p in A] + [LineString(busA), LineString(leadA)]).union(pa)
    eb = thick([LineString(p) for p in B] + [LineString(busB), LineString(B_core),
                                             LineString(leadB)]).union(pb)
    # tilt like a real fingerprint loop
    from shapely import affinity
    ea = affinity.rotate(ea, tilt_deg, origin=(0, 0))
    eb = affinity.rotate(eb, tilt_deg, origin=(0, 0))
    return ea, eb


# ------------------------------ ARCH ------------------------------
def arch(n=16, half_width=8.0, hump=3.0, sigma=4.0):
    """Stacked hill-shaped curves (fingerprint 'arch'), as a curved comb.

    A curves attach to a LEFT bus, B curves to a RIGHT bus,
    alternating, each stopping a gap short of the opposite bus.
    """
    max_slope = hump / sigma * np.exp(-0.5) * np.sqrt(2)   # steepest point of the bump
    dy = PITCH * np.sqrt(1 + max_slope ** 2) * 1.02       # keep perpendicular gap >= G
    xl, xr = -half_width - 1.0, half_width + 1.0          # bus x positions
    A, B = [], []
    for k in range(n):
        y0 = k * dy
        if k % 2 == 0:
            x = np.linspace(xl, xr - W - G, 300)
        else:
            x = np.linspace(xl + W + G, xr, 300)
        y = y0 + hump * np.exp(-(x / sigma) ** 2)
        (A if k % 2 == 0 else B).append(LineString(np.c_[x, y]))
    top = (n - 1) * dy
    busA = LineString([(xl, top), (xl, -LEAD)])
    busB = LineString([(xr, top), (xr, -LEAD)])
    pa, pb = pads(xl, xr, -LEAD)
    return thick(A + [busA]).union(pa), thick(B + [busB]).union(pb)


# ------------------------------ output ------------------------------
def to_path(geom):
    verts, codes = [], []
    polys = getattr(geom, "geoms", [geom])
    for poly in polys:
        for ring in [poly.exterior, *poly.interiors]:
            c = np.asarray(ring.coords)
            verts += c.tolist()
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def draw(ax, ea, eb, title):
    ax.add_patch(PathPatch(to_path(ea), fc="#e8710a", ec="none", label="Electrode A"))
    ax.add_patch(PathPatch(to_path(eb), fc="#1a73e8", ec="none", label="Electrode B"))
    minx, miny, maxx, maxy = ea.union(eb).bounds
    ax.set_xlim(minx - 1, maxx + 1); ax.set_ylim(miny - 1, maxy + 1)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=11)
    ax.set_xlabel("mm"); ax.grid(alpha=0.2)


def save_svg(ea, eb, fname):
    geom = ea.union(eb)
    minx, miny, maxx, maxy = geom.bounds
    m = 1.0
    w, h = maxx - minx + 2 * m, maxy - miny + 2 * m
    d = []
    for poly in getattr(geom, "geoms", [geom]):
        for ring in [poly.exterior, *poly.interiors]:
            c = np.asarray(ring.coords)
            # flip y (SVG y goes down)
            pts = [f"{x - minx + m:.3f},{maxy - y + m:.3f}" for x, y in c]
            d.append("M" + " L".join(pts) + " Z")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" '
           f'viewBox="0 0 {w:.3f} {h:.3f}">\n'
           f'<path fill="black" fill-rule="evenodd" d="{" ".join(d)}"/>\n</svg>\n')
    with open(fname, "w") as f:
        f.write(svg)


def check(name, ea, eb):
    gap = ea.distance(eb)
    ok = "OK" if gap >= G - 0.005 else "TOO SMALL!"
    parts = lambda g: len(getattr(g, "geoms", [g]))
    minx, miny, maxx, maxy = ea.union(eb).bounds
    print(f"{name:6s} min A-B gap = {gap:.3f} mm ({ok}); "
          f"A pieces = {parts(ea)}, B pieces = {parts(eb)}; "
          f"size = {maxx - minx:.1f} x {maxy - miny:.1f} mm")
    assert gap >= G - 0.005, "electrodes too close"
    assert parts(ea) == 1 and parts(eb) == 1, "each electrode must be one connected piece"


def main():
    os.makedirs(OUT, exist_ok=True)
    designs = {
        "whorl": ("Whorl: double spiral", whorl()),
        "loop": ("Loop: nested hairpins", loop()),
        "arch": ("Arch: stacked hills", arch()),
    }
    fig_all, axes = plt.subplots(1, 3, figsize=(16, 7))
    for ax_all, (name, (title, (ea, eb))) in zip(axes, designs.items()):
        check(name, ea, eb)
        fig, ax = plt.subplots(figsize=(7, 8))
        draw(ax, ea, eb, f"{title}  (line {W} mm, gap {G} mm)")
        ax.legend(loc="upper right")
        fig.savefig(os.path.join(OUT, f"{name}_colored.png"), dpi=150, bbox_inches="tight")
        plt.close(fig)
        save_svg(ea, eb, os.path.join(OUT, f"{name}_black.svg"))
        draw(ax_all, ea, eb, title)
    axes[0].legend(loc="upper right")
    fig_all.suptitle("Fingerprint-inspired pressure-sensor electrodes "
                     "(orange = A, blue = B; they never touch)", fontsize=13)
    fig_all.savefig(os.path.join(OUT, "all_patterns.png"), dpi=150, bbox_inches="tight")
    print("Saved to", OUT)


if __name__ == "__main__":
    main()
