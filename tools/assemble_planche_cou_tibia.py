"""Assemble la planche cou / tibia (Pillow) depuis G:/hl_work/point5/cellules : 3 poses x (cou OFF/ON, tibia OFF/ON) avec compteurs de plis en légende."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path("G:/hl_work/point5"); rows = json.loads((D / "cellules" / "compteurs.json").read_text(encoding="utf-8"))
def font(size, bold=False): return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", size)
cell, left, top, legend = 520, 250, 150, 70
cols = [("cou_OFF", "Rotation du cou : NON"), ("cou_ON", "Rotation du cou : OUI"), ("tibia_OFF", "Rotation tibiale : NON"), ("tibia_ON", "Rotation tibiale : OUI")]
W, H = left + 4 * cell + 20, top + len(rows) * (cell + legend) + 120
im = Image.new("RGB", (W, H), "#f1f4f7"); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 12), fill="#216aa3")
d.text((20, 24), "Cou et tibia : mêmes actions réelles de la bibliothèque, option désactivée / activée", font=font(34, True), fill="#172b43")
d.text((20, 72), "Vues de près : cou en trois-quarts (colonnes 1-2), genou gauche de profil (colonnes 3-4). Rendu Workbench, cage du corps (sans subdivision). Image choisie : tête tournée au maximum / flexion maximale du genou.", font=font(18), fill="#536879")
d.text((20, 100), "Plis proches = paires de triangles voisins (rayon 11 cm autour de neck.02 ou du genou) dont l'angle a augmenté (produit scalaire des normales −0,4 ou plus) par rapport au repos ; retournées = voisins plats devenus opposés.", font=font(16), fill="#536879")
for c, (key, title) in enumerate(cols):
    d.text((left + c * cell + 10, top - 34), title, font=font(24, True), fill="#172b43")
for r, row in enumerate(rows):
    y = top + r * (cell + legend)
    d.text((10, y + 20), row["pose"].replace("_", " ").upper(), font=font(24, True), fill="#172b43")
    d.text((10, y + 52), f"{row['action'][:30]}", font=font(13), fill="#536879"); d.text((10, y + 72), f"image {row['image']}", font=font(15), fill="#536879")
    for c, (key, _) in enumerate(cols):
        info = row["cellules"][key]
        im.paste(Image.open(D / "cellules" / info["fichier"]).convert("RGB").resize((cell, cell)), (left + c * cell, y))
        d.text((left + c * cell + 10, y + cell + 6), f"plis {info['plis']} · retournées {info['retournees']}", font=font(24, True), fill="#216aa3")
d.text((20, H - 80), "Lecture : sur ces trois poses les compteurs ne changent presque pas entre OFF et ON (écarts de 0 à 2 plis) ; les images ne montrent pas de différence nette.", font=font(20, True), fill="#172b43")
d.text((20, H - 48), "Décision laissée à l'utilisateur : aucune option n'apporte de gain mesuré ici, donc elles restent inactives par défaut.", font=font(18), fill="#536879")
im.save(D / "planche_cou_tibia.png"); print("planche", im.size)
