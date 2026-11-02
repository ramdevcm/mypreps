import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")

# ---------------- overview ----------------
d = D(1000, 610, "MSK = Kafka that AWS runs for you")
d.box(30, 200, 160, 70, "Producers\n(apps that write)", GREEN, 16)
d.box(810, 200, 160, 70, "Consumers\n(apps that read)", GREEN, 16)
d.box(230, 70, 540, 330, "MSK cluster (your VPC)", "transparent", 18, dashed=True, label_top=True)
for i, az in enumerate(["AZ-a", "AZ-b", "AZ-c"]):
    x = 250 + i * 175
    d.box(x, 110, 160, 220, az, GREY, 16, dashed=True, label_top=True)
    d.box(x + 20, 160, 120, 60, f"Broker {i+1}", BLUE, 16)
    d.box(x + 20, 240, 120, 60, "EBS disk", ORANGE, 16)
    d.arrow(x + 80, 220, x + 80, 240)
d.box(330, 345, 340, 42, "Controller quorum (KRaft) - AWS hidden", YELLOW, 15)
d.box(60, 430, 400, 110, "AWS takes care of:\n- servers, patching, broken brokers\n- controller (KRaft / ZooKeeper)\n- disks attached, Kafka install", BLUE, 15)
d.box(540, 430, 400, 110, "YOU take care of:\n- topics, partitions, RF, retention\n- capacity, disk, monitoring, alerts\n- client config, auth, networking", RED, 15)

bx = [330, 505, 680]
for k in range(3):                       # write -> broker -> disk -> read
    t = 0.03 + k * 0.12
    dot(d, [(190, 235), (bx[k], 190)], t, t + 0.06, label=f"m{k+1}")
    dot(d, [(bx[k], 222), (bx[k], 270)], t + 0.065, t + 0.10, label=f"m{k+1}", r=8)
    dot(d, [(bx[k], 160), (bx[k], 140), (810, 235)], t + 0.11, t + 0.20, GREEN, f"m{k+1}")
# AWS patches broker 2
overlay(d, lambda: (d.box(425, 110, 160, 220, None, YELLOW, dashed=True),
                    d.text(505, 190, "AWS patching\nBroker 2...", 16)), 0.55, 0.85)
dot(d, [(190, 235), (330, 190)], 0.6, 0.66, label="m4")
dot(d, [(330, 160), (330, 140), (810, 235)], 0.68, 0.78, GREEN, "m4")
caption(d, 500, 580, [
    (0.0, 0.5, "Producers write -> brokers store on disk -> consumers read"),
    (0.5, 0.87, "AWS patches / replaces brokers one at a time - clients retry, traffic keeps flowing"),
    (0.87, 0.995, "AWS runs the building. YOU decide what goes on the shelves."),
], 16)
d.save(OUT + "msk-overview")

# ---------------- kid analogy ----------------
d = D(1000, 560, "Kafka for a 10-year-old: a library of notebooks")
d.box(30, 80, 190, 80, "Kids who WRITE\n(producers)", GREEN, 16)
d.box(780, 80, 190, 80, "Kids who READ\n(consumers)", GREEN, 16)
d.box(270, 60, 460, 300, 'Shelf named "orders" (topic)', "transparent", 17, dashed=True, label_top=True)
nx = [290 + i * 148 for i in range(3)]
for i in range(3):
    d.box(nx[i], 100, 130, 200, f"Notebook {i}\n(partition)", YELLOW, 14, label_top=True)
    for p in range(3):
        d.box(nx[i] + 15, 165 + p * 38, 100, 30, f"page {p}", "#ffffff", 13)
d.box(40, 390, 280, 110, "Photocopies of each\nnotebook in 3 different\nbuildings (= replicas in AZs)", BLUE, 15)
d.box(360, 390, 280, 110, "Each reader keeps a\nbookmark (= committed\noffset) so they don't re-read", ORANGE, 15)
d.box(680, 390, 280, 110, "Old pages are thrown away\nafter 7 days, read or not\n(= retention)", RED, 15)

order = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
for k, (nb, pg) in enumerate(order):         # writing pages
    t = 0.02 + k * 0.045
    cx, cy = nx[nb] + 65, 180 + pg * 38
    dot(d, [(220, 120), (cx, cy)], t, t + 0.04, label="msg", r=12)
    overlay(d, lambda cx=cx, cy=cy, pg=pg: d.box(cx - 50, cy - 15, 100, 30, f"page {pg}: msg", ORANGE, 13), t + 0.04, 0.995)
for p in range(3):                            # reader reads notebook 0 page by page, bookmark moves
    t = 0.45 + p * 0.09
    cy = 180 + p * 38
    dot(d, [(nx[0] + 65, cy), (nx[0] + 65, 330), (780, 140)], t, t + 0.08, GREEN, "read", r=12)
    overlay(d, lambda cy=cy: d._rough_line(nx[0] + 120, cy, nx[0] + 140, cy, "#e03131", 6), t + 0.08,
            0.45 + (p + 1) * 0.09 if p < 2 else 0.995)
caption(d, 500, 535, [
    (0.0, 0.43, "Writers always add to the NEXT empty page (append only)"),
    (0.43, 0.72, "A reader moves a red bookmark page by page (committed offset)"),
    (0.72, 0.995, "Next time the reader starts from the bookmark, not page 0"),
], 16)
d.save(OUT + "msk-kid-analogy")
print("ok")
