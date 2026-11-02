import sys; sys.path.insert(0, sys.path[0])
from anim import *
import os; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/aws/msk/")

d = D(1000, 510, "Clients must reach EVERY broker, not just bootstrap")
d.box(40, 180, 180, 90, "App pod\n(client)", GREEN, 16)
d.box(330, 60, 300, 70, "bootstrap: b-1:9098\n-> 'here is the broker list'", YELLOW, 15)
d.arrow(220, 200, 330, 100)
BY = [195 + i * 95 for i in range(3)]
for i in range(3):
    d.box(720, 160 + i * 95, 220, 70, f"b-{i+1}  (AZ-{'abc'[i]})", BLUE, 16)
    d.arrow(220, 240, 720, BY[i])
d.box(40, 372, 540, 90, "Ports: 9092 plaintext | 9094 TLS | 9096 SASL/SCRAM | 9098 IAM\nSecurity group + routes must allow ALL brokers\nOne blocked broker = 'works sometimes' timeouts", RED, 15)

C = (220, 225)
# phase 1: bootstrap
dot(d, [C, (330, 100)], 0.02, 0.08, label="?", r=12)
dot(d, [(330, 100), C], 0.10, 0.17, YELLOW, "list", r=14)
# phase 2: talk directly to each broker (partition leaders live on different brokers)
for i in range(3):
    t = 0.20 + i * 0.04
    dot(d, [C, (720, BY[i])], t, t + 0.10, ORANGE, f"P{i}", r=12)
    dot(d, [(720, BY[i]), C], t + 0.12, t + 0.20, GREEN, "ok", r=12)
# phase 3: SG blocks b-3
overlay(d, lambda: (d.box(700, 335, 260, 110, None, RED, dashed=True),
                    d.text(830, 360, "SG blocks b-3", 16, "#c92a2a"),
                    d._rough_line(720, 350, 940, 440, "#c92a2a", 4)), 0.55)
for i in range(2):
    t = 0.60 + i * 0.04
    dot(d, [C, (720, BY[i])], t, t + 0.10, ORANGE, f"P{i}", r=12)
    dot(d, [(720, BY[i]), C], t + 0.12, t + 0.20, GREEN, "ok", r=12)
dot(d, [C, (580, 344)], 0.68, 0.80, ORANGE, "P2", r=12)
overlay(d, lambda: d.text(560, 312, "timeout!", 18, "#c92a2a"), 0.80, 0.995)
dot(d, [(580, 344), C], 0.82, 0.90, RED, "X", r=12)
caption(d, 500, 485, [
    (0.0, 0.19, "1. Client asks the bootstrap address for the broker list"),
    (0.19, 0.55, "2. Then it talks DIRECTLY to each partition's leader broker"),
    (0.55, 0.995, "3. If one broker is blocked, only partitions led by it fail: 'random' timeouts"),
], 16)
d.save(OUT + "msk-networking")
print("ok")
