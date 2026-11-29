"""Profilage du solveur de mensurations (audit SCI-008) : durée d'une mesure, d'un ajustement complet, nombre d'évaluations et répartition (cProfile) sur le corps natif.

  blender --background --factory-startup --offline-mode --python-exit-code 1 --python tools/profile_anatomy_fit.py"""
import cProfile
import io
import pstats
import sys
import time
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import extension as addon  # noqa: E402
from extension import anatomy, human  # noqa: E402

addon.register()
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.ops.humanloom.create()
body = bpy.context.object
context = bpy.context
base = human.base_coordinates(body)
top, bottom = base[:, 2].max(), base[:, 2].min()
vertex = int(np.argmin(np.abs(base[:, 2] - (bottom + .62 * (top - bottom))) + 10 * (np.abs(base[:, 0]) > .02)))
anatomy.attach(body, "waist_level", vertex)
context.view_layer.update()
times = []
for _ in range(5):
    start = time.perf_counter()
    current = anatomy.value(body, context, "waist_level")
    times.append((time.perf_counter() - start) * 1000)
print("PROFIL mesure unique ms : mediane", round(float(np.median(times)), 1), "min", round(min(times), 1), "max", round(max(times), 1))
calls = {"n": 0}
original = anatomy.value


def counted(*args, **kwargs):
    calls["n"] += 1
    return original(*args, **kwargs)


anatomy.value = counted
profile = cProfile.Profile()
start = time.perf_counter()
profile.enable()
try:
    anatomy.fit(body, context, "waist_level", current * 1.03)
    outcome = "ok"
except ValueError as error:
    outcome = "refus : " + str(error)[:80]
profile.disable()
total = (time.perf_counter() - start) * 1000
anatomy.value = original
print("PROFIL ajustement ms", round(total, 1), "evaluations de mesure", calls["n"], "issue", outcome)
stream = io.StringIO()
stats = pstats.Stats(profile, stream=stream).sort_stats("cumulative")
stats.print_stats(10)
for line in stream.getvalue().splitlines():
    if any(k in line for k in ("anatomy.py", "view_layer", "update", "section_loops", "evaluated", "to_mesh")):
        print("PROFIL  ", line.strip()[:150])
