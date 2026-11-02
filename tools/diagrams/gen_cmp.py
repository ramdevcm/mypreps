import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")

d = D(960, 420, "Compaction (cleanup.policy=compact): keep the LATEST value per key")
d.text(480, 62, "Like a phone book: only the newest number for each person survives", 15)

W, G, Y, H = 100, 12, 120, 80
x = lambda i: 30 + i * (W + G)
# (key, value, offset, fill)
recs = [("A", "1", 0), ("B", "1", 1), ("A", "2", 2), ("C", "1", 3),
        ("B", "2", 4), ("A", "3", 5), ("C", "null", 6), ("D", "1", 7)]
col = {"A": BLUE, "B": GREEN, "C": PURPLE, "D": ORANGE}
latest = {}
for i, (k, v, o) in enumerate(recs):
    latest[k] = i
stale = [i for i in range(len(recs)) if latest[recs[i][0]] != i]   # 0,1,2,3
keep = [i for i in range(len(recs)) if i not in stale]              # 4,5,6,7
tomb = 6

for i, (k, v, o) in enumerate(recs):
    label = f"{k} = {v}" if v != "null" else f"{k} = null\n(tombstone)"
    fill = GREY if v == "null" else col[k]
    body = grab(d, lambda: (d.box(x(i), Y, W, H, label, fill, 16),
                            d.text(x(i) + W / 2, Y + H + 18, f"offset {o}", 13)))
    if i in stale:
        red = grab(d, lambda: (d.box(x(i), Y, W, H, f"{k} = {v}", RED, 16),
                               d._rough_line(x(i) + 8, Y + 8, x(i) + W - 8, Y + H - 8, "#e03131", 3)))
        group(d, body + f"<g opacity='0'>{op('0;0;1;1', '0;0.25;0.30;1')}{red}</g>",
              op("1;1;0;0", "0;0.40;0.50;1"))
    else:
        shift = x(keep.index(i)) - x(i)
        anims = [mv(f"0 0;0 0;{shift} 0;{shift} 0", "0;0.52;0.66;1")]
        if i == tomb:
            anims.append(op("1;1;0.25;0.25", "0;0.74;0.84;1"))
        group(d, body, *anims)

caps = [(0.0, 0.25, "1. The log has old and new values for the same keys"),
        (0.25, 0.50, "2. The log cleaner (background thread) finds older values for each key"),
        (0.50, 0.72, "3. Survivors keep their ORIGINAL offsets (gaps are normal)"),
        (0.72, 0.995, "4. Tombstone (value = null) deletes key C later (after delete.retention.ms)")]
for a, b, s in caps:
    c = grab(d, lambda s=s: d.text(480, 270, s, 17))
    if a == 0:
        group(d, c, op("1;1;0;0", f"0;{b-0.01:.3f};{b};1"))
    else:
        group(d, c, op("0;0;1;1;0;0", f"0;{a};{a+0.01:.3f};{b-0.01:.3f};{b};1"), opacity=0)

d.box(30, 310, 900, 90, "Used by: __consumer_offsets, Kafka Connect / Debezium state topics, 'current state' topics.\n"
      "The active segment is never compacted, so recent duplicates still exist for a while.\n"
      "Compaction happens in the background, so readers may still see older values.", GREY, 14)
d.save(OUT + "msk-compaction-anim")
print("ok")
