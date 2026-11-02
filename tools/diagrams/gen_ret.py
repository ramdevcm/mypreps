import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")


def appear(t, end=1.0):
    """opacity 0 until t, 1 after (optionally back to 0 at end)."""
    if end >= 1.0:
        return op("0;0;1;1", f"0;{t};{t+0.02:.2f};1")
    return op("0;0;1;1;0;0", f"0;{t};{t+0.02:.2f};{end};{end+0.02:.2f};1")


def vanish(t0, t1):
    return op("1;1;0;0", f"0;{t0};{t1};1")


d = D(960, 400, "Retention (cleanup.policy=delete): old segments get thrown away")
d.text(480, 62, "retention.ms = 7 days  |  the partition log on disk is cut into segment files", 15)

SEG_W, GAP, Y, H = 170, 20, 110, 110
xs = [40 + i * (SEG_W + GAP) for i in range(4)]
labels = ["segment\nDay 1-2\n(oldest)", "segment\nDay 3-4", "segment\nDay 5-6"]

# producer (static)
d.box(810, 130, 130, 70, "Producer", GREEN, 16)
d.arrow(810, 165, xs[3] + SEG_W + 2, 165)

# oldest segment: turns red, then vanishes
f = grab(d, lambda: d.box(xs[0], Y, SEG_W, H, labels[0], BLUE, 15))
red = grab(d, lambda: d.box(xs[0], Y, SEG_W, H, "older than\n7 days\n-> DELETE", RED, 15))
group(d, f + f"<g>{op('0;0;1;1', '0;0.42;0.46;1')}{red}</g>", vanish(0.56, 0.64))

# segments 2,3 + active slide left
mid = grab(d, lambda: [d.box(xs[i], Y, SEG_W, H, labels[i], BLUE, 15) for i in (1, 2)])
act_box = grab(d, lambda: d.box(xs[3], Y, SEG_W, H, None, YELLOW))
act_lbl = grab(d, lambda: d.text(xs[3] + SEG_W / 2, Y + 25, "ACTIVE\n(being written)", 14))
closed_lbl = grab(d, lambda: d.text(xs[3] + SEG_W / 2, Y + 25, "segment\nDay 7-8", 14))
dots = ""
for k in range(4):
    dot = grab(d, lambda k=k: d.box(xs[3] + 15 + k * 38, Y + 65, 28, 28, None, ORANGE))
    dots += f"<g>{appear(0.06 + k * 0.08)}{dot}</g>"
moving = (mid + act_box + f"<g>{vanish(0.8, 0.84)}{act_lbl}</g>"
          f"<g>{appear(0.8)}{closed_lbl}</g>" + dots)
group(d, moving, mv(f"0 0;0 0;{-(SEG_W + GAP)} 0;{-(SEG_W + GAP)} 0", "0;0.68;0.8;1"))

# new active segment appears in the last slot
new = grab(d, lambda: (d.box(xs[3], Y, SEG_W, H, None, YELLOW),
                       d.text(xs[3] + SEG_W / 2, Y + 25, "ACTIVE\n(new, empty)", 14)))
group(d, new, appear(0.84), opacity=0)

# captions (one at a time)
caps = [(0.0, 0.40, "1. New messages are always appended to the ACTIVE segment"),
        (0.40, 0.66, "2. A whole segment is deleted once its NEWEST message is older than 7 days"),
        (0.66, 0.84, "3. Everything shifts: there is no 'read = delete', unread data is gone too"),
        (0.84, 0.995, "4. Active segment rolls when it hits segment.bytes (1 GB) or segment.ms")]
for a, b, s in caps:
    c = grab(d, lambda s=s: d.text(480, 270, s, 17))
    vals = "0;0;1;1;0;0" if a > 0 else "1;1;0;0"
    times = f"0;{a};{a+0.01:.3f};{b-0.01:.3f};{b};1" if a > 0 else f"0;{b-0.01:.3f};{b};1"
    group(d, c, op(vals, times), opacity=0 if a > 0 else 1)

d.box(40, 310, 880, 70, "Also deleted when the partition exceeds retention.bytes.\n"
      "Consumers that fall behind by > 7 days lose data: they jump to the earliest offset (auto.offset.reset).", GREY, 14)
d.save(OUT + "msk-retention-anim")
print("ok")
