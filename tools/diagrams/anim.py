"""Helpers to wrap rough shapes from exlib.D into animated <g> groups (SMIL)."""
import sys; sys.path.insert(0, sys.path[0])
from exlib import *

DUR = "12s"


def grab(d, fn):
    """Run drawing fn, pull its svg fragments out, return them as one string."""
    start = len(d.svg)
    fn()
    frag = "".join(d.svg[start:])
    del d.svg[start:]
    return frag


def op(values, times):
    return (f'<animate attributeName="opacity" values="{values}" keyTimes="{times}" '
            f'dur="{DUR}" repeatCount="indefinite"/>')


def mv(values, times):
    return (f'<animateTransform attributeName="transform" type="translate" values="{values}" '
            f'keyTimes="{times}" dur="{DUR}" repeatCount="indefinite"/>')


def group(d, frag, *anims, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ""
    d.svg.append(f"<g{o}>{''.join(anims)}{frag}</g>")


def appear(t, end=1.0):
    if end >= 1.0:
        return op("0;0;1;1", f"0;{t};{t+0.02:.3f};1")
    return op("0;0;1;1;0;0", f"0;{t};{t+0.02:.3f};{end-0.02:.3f};{end};1")


def vanish(t0, t1):
    return op("1;1;0;0", f"0;{t0};{t1};1")


def dot(d, pts, t0, t1, fill=ORANGE, label=None, r=10):
    """Move a message token along pts (list of (x,y)) between fractions t0..t1."""
    n = len(pts) - 1
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    vals = [pts[0]] + pts + [pts[-1]]
    times = [0] + ts + [1]
    # dedupe/monotonic keyTimes
    v = ";".join(f"{x:.1f},{y:.1f}" for x, y in vals)
    k = ";".join(f"{t:.3f}" for t in times)
    lbl = (f'<text x="0" y="1" font-family="{FONT}" font-size="11" text-anchor="middle" '
           f'dominant-baseline="middle" fill="{INK}">{label}</text>') if label else ""
    d.svg.append(
        f'<g opacity="0"><animateMotion values="{v}" keyTimes="{k}" dur="{DUR}" repeatCount="indefinite"/>'
        f'{op("0;0;1;1;0;0", f"0;{max(t0-0.005,0.0005):.3f};{t0:.3f};{t1:.3f};{min(t1+0.01,0.999):.3f};1")}'
        f'<circle r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2"/>{lbl}</g>')


def caption(d, x, y, items, size=16):
    """items: [(t0, t1, text)] shown one at a time."""
    for a, b, s in items:
        c = grab(d, lambda s=s: d.text(x, y, s, size))
        if a == 0:
            group(d, c, op("1;1;0;0", f"0;{b-0.01:.3f};{b};1"))
        else:
            group(d, c, op("0;0;1;1;0;0", f"0;{a};{a+0.01:.3f};{b-0.01:.3f};{b};1"), opacity=0)


def overlay(d, fn, t0, t1=1.0):
    """Draw fn's shapes only between t0..t1."""
    group(d, grab(d, fn), appear(t0, t1), opacity=0)
