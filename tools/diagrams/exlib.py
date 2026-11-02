"""Tiny hand-drawn diagram lib: emits .excalidraw JSON + rough-style .svg."""
import json, random, math
from xml.sax.saxutils import escape

FONT = "Virgil, 'Segoe Print', 'Comic Sans MS', 'Bradley Hand', cursive"
BLUE, ORANGE, GREEN, RED, YELLOW, PURPLE, GREY = "#a5d8ff", "#ffd8a8", "#b2f2bb", "#ffc9c9", "#ffec99", "#d0bfff", "#e9ecef"
INK = "#1e1e1e"


class D:
    def __init__(self, w, h, title=None, seed=7):
        self.w, self.h, self.els, self.svg = w, h, [], []
        self.rnd = random.Random(seed)
        self.n = 0
        if title:
            self.text(w / 2, 24, title, 24)

    # ---------- helpers ----------
    def _id(self):
        self.n += 1
        return f"e{self.n}"

    def _base(self, typ, x, y, w, h, stroke=INK, bg="transparent", dashed=False, sw=2):
        return {"angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
                "strokeWidth": sw, "strokeStyle": "dashed" if dashed else "solid", "roughness": 1,
                "opacity": 100, "groupIds": [], "frameId": None,
                "roundness": {"type": 3} if typ == "rectangle" else None,
                "seed": self.rnd.randint(1, 10**6), "version": 1, "versionNonce": self.rnd.randint(1, 10**6),
                "isDeleted": False, "boundElements": None, "updated": 1, "link": None, "locked": False,
                "id": self._id(), "type": typ, "x": x, "y": y, "width": w, "height": h}

    def _j(self, a=1.6):
        return self.rnd.uniform(-a, a)

    def _rough_line(self, x1, y1, x2, y2, stroke=INK, sw=2, dashed=False):
        d = ""
        for _ in range(2):
            mx1, my1 = x1 + (x2 - x1) * .3 + self._j(), y1 + (y2 - y1) * .3 + self._j()
            mx2, my2 = x1 + (x2 - x1) * .7 + self._j(), y1 + (y2 - y1) * .7 + self._j()
            d += f"M{x1+self._j(1):.1f} {y1+self._j(1):.1f} C{mx1:.1f} {my1:.1f}, {mx2:.1f} {my2:.1f}, {x2+self._j(1):.1f} {y2+self._j(1):.1f} "
        da = ' stroke-dasharray="8 6"' if dashed else ""
        self.svg.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{sw}" fill="none" stroke-linecap="round"{da}/>')

    # ---------- primitives ----------
    def text(self, cx, cy, s, size=18, color=INK, anchor="middle"):
        lines = s.split("\n")
        lh = size * 1.25
        w = max(len(l) for l in lines) * size * 0.55
        h = lh * len(lines)
        x = cx - w / 2 if anchor == "middle" else cx
        e = self._base("text", x, cy - h / 2, w, h, stroke=color)
        e.update({"text": s, "originalText": s, "fontSize": size, "fontFamily": 1,
                  "textAlign": "center" if anchor == "middle" else "left", "verticalAlign": "middle",
                  "containerId": None, "lineHeight": 1.25, "autoResize": True})
        self.els.append(e)
        y0 = cy - h / 2 + lh / 2
        ta = "middle" if anchor == "middle" else "start"
        spans = "".join(f'<tspan x="{cx}" y="{y0 + i*lh:.1f}">{escape(l)}</tspan>' for i, l in enumerate(lines))
        self.svg.append(f'<text font-family="{FONT}" font-size="{size}" fill="{color}" text-anchor="{ta}" dominant-baseline="middle">{spans}</text>')

    def box(self, x, y, w, h, label=None, fill=BLUE, size=18, dashed=False, stroke=INK, label_top=False):
        self.els.append(self._base("rectangle", x, y, w, h, stroke=stroke, bg=fill, dashed=dashed))
        if fill != "transparent":
            pts = [(x + self._j(), y + self._j()), (x + w + self._j(), y + self._j()),
                   (x + w + self._j(), y + h + self._j()), (x + self._j(), y + h + self._j())]
            self.svg.append('<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + f'" fill="{fill}" stroke="none"/>')
        for (a, b, c, d_) in [(x, y, x + w, y), (x + w, y, x + w, y + h), (x + w, y + h, x, y + h), (x, y + h, x, y)]:
            self._rough_line(a, b, c, d_, stroke, dashed=dashed)
        if label:
            if label_top:
                self.text(x + w / 2, y + 20, label, size)
            else:
                self.text(x + w / 2, y + h / 2, label, size)

    def ellipse(self, cx, cy, rx, ry, label=None, fill=YELLOW, size=16):
        self.els.append(self._base("ellipse", cx - rx, cy - ry, 2 * rx, 2 * ry, bg=fill))
        for k in range(2):
            pts = []
            for i in range(0, 37):
                t = 2 * math.pi * i / 36
                pts.append((cx + (rx + self._j(1.2)) * math.cos(t), cy + (ry + self._j(1.2)) * math.sin(t)))
            d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
            f = fill if k == 0 else "none"
            self.svg.append(f'<path d="{d}" fill="{f}" stroke="{INK}" stroke-width="2"/>')
        if label:
            self.text(cx, cy, label, size)

    def arrow(self, x1, y1, x2, y2, label=None, size=14, color=INK, dashed=False, both=False, loff=(0, -14)):
        e = self._base("arrow", x1, y1, abs(x2 - x1), abs(y2 - y1), stroke=color, dashed=dashed)
        e.update({"points": [[0, 0], [x2 - x1, y2 - y1]], "lastCommittedPoint": None,
                  "startBinding": None, "endBinding": None,
                  "startArrowhead": "arrow" if both else None, "endArrowhead": "arrow", "elbowed": False})
        self.els.append(e)
        self._rough_line(x1, y1, x2, y2, color, dashed=dashed)
        for (ax, ay, bx, by) in [(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if both else []):
            ang = math.atan2(by - ay, bx - ax)
            for s in (+1, -1):
                hx = bx - 14 * math.cos(ang + s * 0.45)
                hy = by - 14 * math.sin(ang + s * 0.45)
                self._rough_line(bx, by, hx, hy, color)
        if label:
            self.text((x1 + x2) / 2 + loff[0], (y1 + y2) / 2 + loff[1], label, size, color)

    # ---------- output ----------
    def save(self, path_noext):
        doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
               "elements": self.els, "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
        with open(path_noext + ".excalidraw", "w") as f:
            json.dump(doc, f, indent=1)
        body = "".join(self.svg)
        with open(path_noext + ".svg", "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                    f'<rect width="100%" height="100%" fill="#ffffff"/>{body}</svg>')


def _line(self, pts, color=INK, dashed=False):
    e = self._base("line", pts[0][0], pts[0][1], 1, 1, stroke=color, dashed=dashed)
    e.update({"points": [[x - pts[0][0], y - pts[0][1]] for x, y in pts], "lastCommittedPoint": None,
              "startBinding": None, "endBinding": None, "startArrowhead": None, "endArrowhead": None})
    self.els.append(e)
    for (a, b), (c, d_) in zip(pts, pts[1:]):
        self._rough_line(a, b, c, d_, color, dashed=dashed)
D.line = _line
