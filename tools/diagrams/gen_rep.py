import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")

d = D(1000, 560, "RF=3 across 3 AZs, acks=all, min.insync.replicas=2")
d.box(40, 230, 170, 80, "Producer\nacks=all", GREEN, 16)
cols = [("AZ-a", "Broker 1", "LEADER\nP0", ORANGE), ("AZ-b", "Broker 2", "follower\nP0", BLUE), ("AZ-c", "Broker 3", "follower\nP0", BLUE)]
for i, (az, br, role, fill) in enumerate(cols):
    x = 280 + i * 235
    d.box(x, 70, 210, 235, az, GREY, 16, dashed=True, label_top=True)
    d.text(x + 105, 125, br, 16)
    d.box(x + 30, 160, 150, 90, role, fill, 16)
d.box(280, 320, 680, 80, None, YELLOW, 16)
sc = [(40, "All 3 AZs up\nISR=3 -> writes OK", GREEN), (355, "1 AZ down\nISR=2 -> writes OK\nno data lost", GREEN),
      (670, "2 AZs down\nISR=1 -> writes REJECTED\n(NotEnoughReplicas)", RED)]
for x, s, f in sc:
    d.box(x, 430, 290, 110, s, f, 16)

# ---- animation ----
P, L, B2, B3 = (210, 270), (385, 205), (620, 205), (855, 205)
Lr, Ll = (460, 205), (310, 230)


def az_down(i, t0):
    x = 280 + i * 235
    overlay(d, lambda: (d.box(x, 70, 210, 235, None, RED, dashed=True),
                        d.text(x + 105, 125, "AZ DOWN", 20, "#c92a2a"),
                        d._rough_line(x + 20, 90, x + 190, 290, "#c92a2a", 4),
                        d._rough_line(x + 190, 90, x + 20, 290, "#c92a2a", 4)), t0)


def highlight(i, t0, t1):
    x = sc[i][0]
    overlay(d, lambda: d.box(x - 6, 424, 302, 122, None, "transparent", stroke="#1971c2"), t0, t1)
    overlay(d, lambda: d.box(x - 9, 421, 308, 128, None, "transparent", stroke="#1971c2"), t0, t1)


# phase A: healthy
highlight(0, 0.0, 0.33)
dot(d, [P, Ll], 0.02, 0.08, label="m1")
dot(d, [Lr, B2], 0.10, 0.17, BLUE, "m1")
dot(d, [(385, 250), (385, 275), (855, 275), (855, 250)], 0.10, 0.19, BLUE, "m1")
dot(d, [Ll, P], 0.21, 0.27, GREEN, "ok")
# phase B: AZ-c down
az_down(2, 0.33)
highlight(1, 0.33, 0.66)
dot(d, [P, Ll], 0.36, 0.42, label="m2")
dot(d, [Lr, B2], 0.44, 0.50, BLUE, "m2")
dot(d, [Ll, P], 0.53, 0.59, GREEN, "ok")
# phase C: AZ-b down too
az_down(1, 0.66)
highlight(2, 0.66, 0.995)
dot(d, [P, Ll], 0.69, 0.75, label="m3")
dot(d, [Ll, P], 0.79, 0.86, RED, "X")

caption(d, 620, 360, [
    (0.0, 0.33, "ISR = {1, 2, 3}: leader + 2 followers copy m1\nack once >= 2 in-sync copies have it"),
    (0.33, 0.66, "AZ-c lost -> ISR = {1, 2}\n2 copies >= min.insync 2 -> still OK, no data lost"),
    (0.66, 0.995, "AZ-b lost too -> ISR = {1} < 2\nKafka REFUSES writes (safe) - reads still work"),
], 16)
d.save(OUT + "msk-replication")
print("ok")
