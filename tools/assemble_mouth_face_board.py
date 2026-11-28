"""Assemble la planche avant/après de la bouche vue de face (Pillow) : python tools/assemble_mouth_face_board.py DOSSIER_RENDUS SORTIE.png [--tags avant,apres] [--morphs defaut,femme_jeune,homme_age]

Lignes : une par (morphologie, état) ; colonnes : angles de mâchoire 0/5/10/15/20/30° (rendus de tools/render_mouth_face_board.py)."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

src, out = Path(sys.argv[1]), sys.argv[2]
args = sys.argv[3:]
tags = args[args.index("--tags") + 1].split(",") if "--tags" in args else ["avant", "apres"]
morphs = args[args.index("--morphs") + 1].split(",") if "--morphs" in args else ["defaut", "femme_jeune", "homme_age"]
angles = [0, 5, 10, 15, 20, 30]
w, h = Image.open(src / f"{tags[0]}_{morphs[0]}_0.png").size
rows = [(m, t) for m in morphs for t in tags]
label = 120
board = Image.new("RGB", (label + len(angles) * w, 24 + len(rows) * h), "white")
draw = ImageDraw.Draw(board)
for c, a in enumerate(angles):
    draw.text((label + c * w + w // 2 - 12, 6), f"{a} deg", fill="black")
for r, (m, t) in enumerate(rows):
    y = 24 + r * h
    draw.text((6, y + h // 2 - 8), f"{m}\n{t}", fill="black")
    for c, a in enumerate(angles):
        board.paste(Image.open(src / f"{t}_{m}_{a}.png").convert("RGB"), (label + c * w, y))
    if r % len(tags) == len(tags) - 1:
        draw.line([(0, y + h - 1), (board.width, y + h - 1)], fill=(120, 120, 120), width=2)
board.save(out)
print("PLANCHE", out)
