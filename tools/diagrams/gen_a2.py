import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")

# ---------------- partitions ----------------
d = D(1000, 480, "Topic, partitions, offsets")
d.box(30, 170, 170, 90, "Producer\n(keyed msgs)", GREEN, 16)
d.ellipse(290, 215, 70, 45, "hash(key)\n% 3", YELLOW, 15)
d.arrow(200, 215, 220, 215)
ry = lambda p: 80 + p * 110
for p in range(3):
    d.text(700, ry(p) - 6, f"Partition {p}", 15)
    d.arrow(360, 215, 470, ry(p) + 30)
    for o in range(6):
        if o < 3:
            d.box(490 + o * 70, ry(p) + 8, 64, 44, str(o), BLUE, 16)
        else:
            d.box(490 + o * 70, ry(p) + 8, 64, 44, None, "transparent", dashed=True)
kcol = {"42": ORANGE, "7": GREEN, "9": PURPLE}
kpart = {"42": 1, "7": 0, "9": 2}
nxt = {0: 3, 1: 3, 2: 3}
for k, key in enumerate(["42", "7", "42", "9", "7", "42"]):
    p, o = kpart[key], nxt[kpart[key]]
    nxt[p] += 1
    t = 0.03 + k * 0.13
    sx, sy = 522 + o * 70, ry(p) + 30
    dot(d, [(200, 215), (290, 215), (470, ry(p) + 30), (sx, sy)], t, t + 0.10, kcol[key], key, r=13)
    overlay(d, lambda sx=sx, sy=sy, o=o, key=key: d.box(sx - 32, sy - 22, 64, 44, f"{o}\nk={key}", kcol[key], 13),
            t + 0.10, 0.995)
caption(d, 500, 430, [
    (0.0, 0.40, "Each message has a key -> hash(key) % 3 picks the partition"),
    (0.40, 0.80, "Same key (42) ALWAYS lands in the same partition -> in order"),
    (0.80, 0.995, "New messages get the next OFFSET. Order across partitions is NOT guaranteed"),
], 16)
d.save(OUT + "msk-partitions")

# ---------------- consumer groups ----------------
d = D(1000, 480, "Consumer group: one partition -> one consumer")
for p in range(4):
    d.box(60, 70 + p * 85, 170, 60, f"Partition {p}", YELLOW, 16)
d.box(420, 60, 330, 340, 'Group "payments-svc"', "transparent", 17, dashed=True, label_top=True)
for c in range(3):
    d.box(500, 110 + c * 95, 170, 60, f"Consumer {c+1}", GREEN, 16)
for p, c in [(0, 0), (1, 0), (2, 1)]:
    d.arrow(230, 100 + p * 85, 500, 140 + c * 95)
group(d, grab(d, lambda: d.arrow(230, 355, 500, 330)), vanish(0.44, 0.46))
overlay(d, lambda: d.arrow(230, 355, 500, 245, None, color="#1971c2"), 0.56)
d.box(790, 110, 180, 160, "__consumer\n_offsets\n(bookmarks)", ORANGE, 14)
d.arrow(670, 190, 790, 190, "commit")
PC = lambda p: (230, 100 + p * 85)
CC = lambda c: (500, 140 + c * 95)
for rnd, t in enumerate([0.02, 0.20]):            # normal flow, 2 rounds
    for p, c in [(0, 0), (1, 0), (2, 1), (3, 2)]:
        dot(d, [PC(p), CC(c)], t + p * 0.02, t + p * 0.02 + 0.08, label=f"P{p}", r=11)
    dot(d, [(670, 190), (790, 190)], t + 0.12, t + 0.16, ORANGE, "+1", r=11)
overlay(d, lambda: (d.box(500, 300, 170, 60, "Consumer 3\nCRASHED", RED, 15),
                    d._rough_line(505, 305, 665, 355, "#c92a2a", 4)), 0.42)
overlay(d, lambda: d.text(585, 420, "REBALANCE... (pause)", 18, "#c92a2a"), 0.46, 0.56)
for p, c in [(0, 0), (1, 0), (2, 1), (3, 1)]:   # after rebalance
    t = 0.62 + p * 0.03
    dot(d, [PC(p), CC(c)], t, t + 0.09, label=f"P{p}", r=11)
dot(d, [(670, 190), (790, 190)], 0.80, 0.85, ORANGE, "+1", r=11)
caption(d, 500, 455, [
    (0.0, 0.42, "Each partition is read by exactly ONE consumer; progress is committed as offsets"),
    (0.42, 0.58, "Consumer 3 dies -> group rebalances -> everyone pauses briefly"),
    (0.58, 0.995, "Partition 3 moves to Consumer 2, which resumes from the last committed offset"),
], 15)
d.save(OUT + "msk-consumer-groups")
print("ok")
