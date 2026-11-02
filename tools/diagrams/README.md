# Diagram generators

Hand-drawn (Excalidraw-style) diagrams for the book. Each script writes an `.excalidraw` (static, editable)
and an animated `.svg` (SMIL, no JS) into `src/`.

```
python3 tools/diagrams/gen_a1.py   # overview, kid analogy
python3 tools/diagrams/gen_a2.py   # partitions, consumer groups
python3 tools/diagrams/gen_a3.py   # networking
python3 tools/diagrams/gen_rep.py  # replication (RF / ISR)
python3 tools/diagrams/gen_ret.py  # retention
python3 tools/diagrams/gen_cmp.py  # compaction
./tools/diagrams/frame.sh <svg> <seconds> out.png   # snapshot a frame (needs Chrome)
```

- `exlib.py`: rough shapes (box, ellipse, arrow, text) to Excalidraw JSON + SVG
- `anim.py`: `dot` (moving message), `overlay` (show between times), `caption`, `group`
