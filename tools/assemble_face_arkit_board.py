"""Assemble les rendus de `render_face_arkit_board.py` en une planche (Python ordinaire avec Pillow).

  python tools/assemble_face_arkit_board.py DOSSIER_DES_RENDUS SORTIE.png --labels neutre,mouthRollUpper,... [--tags avant,apres] [--morphs defaut,femme_jeune,homme_age] [--view face|profil]

Lignes : morphologie (et état `tag` si plusieurs) ; colonnes : étiquettes. Chaque cellule porte son étiquette."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ARGS = sys.argv[1:]
SRC, DST = Path(ARGS[0]), Path(ARGS[1])


def opt(name, default):
    return ARGS[ARGS.index(name) + 1].split(",") if name in ARGS else default.split(",")


labels, tags, morphs, view = opt("--labels", ""), opt("--tags", "apres"), opt("--morphs", "defaut,femme_jeune,homme_age"), opt("--view", "face")[0]
rows = [(m, t) for m in morphs for t in tags]
cells = {}
for m, t in rows:
    for label in labels:
        path = SRC / f"{t}_{m}_{label}_{view}.png"
        if path.exists():
            cells[(m, t, label)] = Image.open(path).convert("RGB")
size = next(iter(cells.values())).size
board = Image.new("RGB", (size[0] * len(labels) + 110, size[1] * len(rows)), "white")
draw = ImageDraw.Draw(board)
for r, (m, t) in enumerate(rows):
    draw.text((4, r * size[1] + size[1] // 2), f"{m}\n{t}", fill="black")
    for c, label in enumerate(labels):
        image = cells.get((m, t, label))
        if image is not None:
            board.paste(image, (110 + c * size[0], r * size[1]))
            draw.text((114 + c * size[0], r * size[1] + 4), label, fill="black")
DST.parent.mkdir(parents=True, exist_ok=True)
board.save(DST)
print("PLANCHE", DST, board.size)
