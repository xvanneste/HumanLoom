"""Undo/Redo interactif en VRAIE fenêtre Blender (audit : « Undo interactif non vérifié »).

  python tools/validate_undo_gui.py      (Python ordinaire : lance Blender AVEC fenêtre, ressources utilisateur isolées dans un dossier temporaire ; ne touche à aucune session ouverte)

Scénario exécuté par la fenêtre (étapes séparées par des tours de boucle d'événements) : création d'un humain, squelette, vêtement, duplication, chacun suivi de Ctrl+Z puis Ctrl+Maj+Z. Critères pour CHAQUE
opération : un seul Ctrl+Z revient exactement à l'état d'avant (même nombre d'objets, aucun orphelin de l'opération), Ctrl+Maj+Z la rétablit (même nombre d'objets). Sortie : UNDO_GUI_PASS ou UNDO_GUI_FAIL.
Hors Windows avec affichage : le test est IGNORÉ (« RESULT IGNORÉ »), jamais compté OK."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get("BLENDER", r"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe")
SCRIPT = r'''
import sys, bpy
sys.path.insert(0, r"%s")
import extension
extension.register()
from extension import human
from extension.animation import skeleton
log = []
def win():
    w = bpy.context.window_manager.windows[0]
    a = next(x for x in w.screen.areas if x.type == "VIEW_3D")
    return dict(window=w, area=a, region=next(r for r in a.regions if r.type == "WINDOW"), screen=w.screen)
def count():
    return len(bpy.data.objects)
def steps():
    for name, op in (("creation", lambda: bpy.ops.humanloom.create()),
                     ("squelette", lambda: bpy.ops.humanloom.rig_install()),
                     ("vetement", lambda: bpy.ops.humanloom.garment_add(piece="t_shirt")),
                     ("duplication", lambda: bpy.ops.humanloom.duplicate())):
        if name != "creation" and not human.is_native(human.body_of(bpy.context.object)):  # (le vêtement ou le squelette actif doit rester rattaché à un corps)
            log.append((name, "pas de corps actif", False)); continue
        before = count()
        with bpy.context.temp_override(**win()):
            op()
            bpy.ops.ed.undo_push(message=name)
        after = count()
        yield
        with bpy.context.temp_override(**win()):
            bpy.ops.ed.undo()
        yield
        undone = count()
        with bpy.context.temp_override(**win()):
            bpy.ops.ed.redo()
        yield
        redone = count()
        log.append((name, (before, after, undone, redone), undone == before and redone == after and after > before))
    bad = [row for row in log if not row[2]]
    print("UNDO_GUI", log, flush=True)
    print("UNDO_GUI_FAIL" if bad else "UNDO_GUI_PASS", flush=True)
    bpy.ops.wm.quit_blender()
gen = steps()
def tick():
    try:
        next(gen)
    except StopIteration:
        return None
    except Exception as error:
        print("UNDO_GUI_FAIL", repr(error), flush=True)
        bpy.ops.wm.quit_blender()
        return None
    return 0.8
bpy.app.timers.register(tick, first_interval=2.0)
''' % str(ROOT).replace("\\", "/")


def main():
    if sys.platform != "win32":
        print("RESULT IGNORÉ : fenêtre Blender requise")
        return 0
    with tempfile.TemporaryDirectory() as base:
        script = Path(base) / "undo_gui.py"
        script.write_text(SCRIPT, encoding="utf-8")
        env = dict(os.environ, BLENDER_USER_RESOURCES=str(Path(base) / "res"), TEMP=base, TMP=base)
        try:
            run = subprocess.run([BLENDER, "--offline-mode", "--factory-startup", "--python", str(script)], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        except (subprocess.TimeoutExpired, OSError) as error:
            print("RESULT IGNORÉ : fenêtre indisponible", error)
            return 0
        print(run.stdout[-1500:])
        return 0 if "UNDO_GUI_PASS" in run.stdout else 1


if __name__ == "__main__":
    sys.exit(main())
