"""Annuler / Rétablir (Ctrl+Z / Ctrl+Maj+Z) après les opérateurs principaux (point 3 de la v1.0) : testé avec `bpy.ops.ed.undo` en processus headless (la pile d'annulation globale existe en arrière-plan).

  python tools/probe_undo.py          (lance une instance Blender 5.2 AVEC fenêtre, isolée : BLENDER_USER_RESOURCES temporaire, usine ; ce n'est PAS la session de l'utilisateur ; elle se ferme seule)

`bpy.ops.ed.undo` n'a pas de contexte en arrière-plan (« poll() failed, context is incorrect », constaté) : le test exige donc une vraie fenêtre. Limite : pas d'événements clavier réels ; l'annulation modale (Échap) n'est pas couverte."""
import os
import subprocess
import sys
from pathlib import Path

if "--worker" not in sys.argv:
    work = Path("G:/hl_work/undo")
    resources = work / "res"
    resources.mkdir(parents=True, exist_ok=True)
    result = work / "resultat.txt"
    result.unlink(missing_ok=True)
    env = dict(os.environ, BLENDER_USER_RESOURCES=str(resources), TEMP="G:/hl_work/tmp", TMP="G:/hl_work/tmp", HL_UNDO_RESULT=str(result))
    exe = os.environ.get("BLENDER", r"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe")
    subprocess.run([exe, "--factory-startup", "--offline-mode", "--window-geometry", "0", "0", "900", "650", "--python", str(Path(__file__)), "--", "--worker"], env=env, timeout=900)
    text = result.read_text(encoding="utf-8") if result.exists() else "ECHEC : aucun resultat"
    print(text)
    sys.exit(0 if "RESULTAT tout OK" in text else 1)

import bpy
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon
from extension import human
from extension.animation import skeleton

addon.register()
LINES = []
FAILURES = []


def check(label, condition, detail=""):
    LINES.append(("OK   " if condition else "ECHEC") + f" {label} {detail}")
    if not condition:
        FAILURES.append(label)


def native_body():
    return next((o for o in bpy.data.objects if human.is_native(o)), None)


def signature():
    """État observable : objets par type, modes, pièces, groom, foule."""
    body = native_body()
    from extension import crowd, garments
    return {"objets": len(bpy.data.objects), "armatures": sum(1 for o in bpy.data.objects if o.type == "ARMATURE"), "maillages": sum(1 for o in bpy.data.objects if o.type == "MESH"), "courbes": sum(1 for o in bpy.data.objects if o.type == "CURVES"),
            "dentition": body.get("hl_dentition") if body else None, "pieces": sorted(o.get("hl_garment", "") or o.name for o in bpy.data.objects if o.get("hl_garment")), "foule": len(crowd.members_of(bpy.context.scene)), "accessoires": sum(1 for o in bpy.data.objects if o.get("hl_accessory")), "couleur_piece": next((tuple(round(c, 3) for c in garments.color_of(o)) for o in bpy.data.objects if o.get("hl_garment") and o.material_slots), None)}


def override():
    window = bpy.context.window_manager.windows[0]
    area = next(a for a in window.screen.areas if a.type == "VIEW_3D")
    return dict(window=window, area=area, region=next(r for r in area.regions if r.type == "WINDOW"), screen=window.screen)


def run(op, **kwargs):
    """Appelle un opérateur comme le fait l'interface : fenêtre/zone réelles, corps actif par la couche de vue, PUIS une étape d'annulation (un opérateur appelé depuis Python ne la pousse pas : constaté, même pour un cube natif)."""
    body = native_body()
    with bpy.context.temp_override(**override()):
        if body is not None:
            bpy.context.view_layer.objects.active = body
            body.select_set(True)
        result = op(**kwargs)
        bpy.ops.ed.undo_push(message=getattr(op, "idname_py", lambda: "operateur")())
    return result


def operations():
    return [
        ("creation d'un humain", lambda: run(bpy.ops.humanloom.create)),
        ("installation du squelette", lambda: run(bpy.ops.humanloom.rig_install)),
        ("ajout d'un vetement", lambda: run(bpy.ops.humanloom.garment_add, piece="t_shirt")),
        ("couleur du vetement", lambda: run(bpy.ops.humanloom.garment_color, piece="t_shirt", color=(0.1, 0.8, 0.2))),
        ("ajout d'un accessoire", lambda: run(bpy.ops.humanloom.accessory_add, piece="lunettes") if hasattr(bpy.ops.humanloom, "accessory_add") else None),
        ("dentition lacteale", lambda: run(bpy.ops.humanloom.dentition, mode="PRIMARY")),
        ("mise a jour du squelette", lambda: run(bpy.ops.humanloom.rig_update)),
        ("ajout de pilosite (groom)", lambda: run(bpy.ops.humanloom.groom_build)),
        ("generation d'une foule de 3", lambda: run(bpy.ops.humanloom.crowd_generate)),
    ]


def steps():
    with bpy.context.temp_override(**override()):
        bpy.ops.ed.undo_push(message="depart")
    yield
    states = [signature()]
    for label, call in operations():
        before = signature()
        try:
            call()
        except Exception as error:  # noqa: BLE001
            check(f"UNDO {label} : operateur execute", False, f"{type(error).__name__}: {str(error)[:100]}")
            yield
            continue
        yield
        after = signature()
        if after == before:
            LINES.append(f"INFO {label} : aucun changement observable par la signature (non jugeable)")
            continue
        with bpy.context.temp_override(**override()):
            try:
                bpy.ops.ed.undo()
            except RuntimeError as error:
                check(f"UNDO {label} : annuler", False, str(error)[:100])
                continue
        yield
        undone = signature()
        check(f"UNDO {label} : annuler restaure l'etat precedent", undone == before, "" if undone == before else f"{undone} vs {before}")
        with bpy.context.temp_override(**override()):
            try:
                bpy.ops.ed.redo()
            except RuntimeError as error:
                check(f"UNDO {label} : retablir", False, str(error)[:100])
                continue
        yield
        redone = signature()
        check(f"UNDO {label} : retablir restaure le resultat", redone == after, "" if redone == after else f"{redone} vs {after}")


generator = steps()


def tick():
    try:
        next(generator)
        return 0.8
    except StopIteration:
        pass
    except Exception as error:  # noqa: BLE001
        check("UNDO erreur du test", False, f"{type(error).__name__}: {str(error)[:150]}")
    LINES.append("RESULTAT " + ("ECHECS " + ", ".join(FAILURES) if FAILURES else "tout OK"))
    Path(os.environ["HL_UNDO_RESULT"]).write_text(chr(10).join(LINES), encoding="utf-8")
    os._exit(0)


bpy.app.timers.register(tick, first_interval=3.0)
