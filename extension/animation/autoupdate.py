"""Mise à jour AUTOMATIQUE du squelette, des dents, de la gencive, de la langue et des yeux après un changement de morphologie (sexe, âge, contrôles du corps et du visage).

Avant : dents et langue gardaient l'ancienne forme et sortaient de la bouche tant que l'utilisateur ne cliquait pas « Mettre à jour le squelette ». Maintenant :
- le gestionnaire `depsgraph_update_post` signale les corps modifiés au minuteur ; celui-ci compare l'empreinte de morphologie (sexe, âge et contrôles hors expressions) au plus une fois par intervalle ;
- si elle diffère de celle mémorisée sur le rig et sur les pièces dentaires, le minuteur attend que les réglages soient stables (`DEBOUNCE`, pour ne pas régénérer à chaque cran d'un curseur)
  puis appelle `skeleton.update(body, dental=True)` (repose des os d'après la règle, poids et actions conservés, regard et paupières, dents, gencives, langue) ;
- une expression (sourire, bouche ouverte, clignement) ne déclenche RIEN : elle n'entre pas dans l'empreinte de morphologie ;
- on ne met rien à jour pendant la lecture d'une animation, en mode édition ou si le rig est d'une version différente (la migration des poids reste explicite) ;
- case « Mise à jour automatique » dans le panneau du squelette (`Object.hl_rig_autoupdate`, vraie par défaut) ; le bouton « Mettre à jour le squelette » reste disponible.
Scènes existantes : un rig sans empreinte de morphologie est adopté silencieusement si son empreinte complète est à jour ; sinon il est reposé au premier changement de la morphologie."""
import bpy

from .. import human
from . import dental, skeleton

DEBOUNCE = 0.8  # secondes de stabilité des réglages avant la régénération
INTERVAL = 0.4  # période du minuteur tant qu'un corps est en attente
COUNT_KEY = "hl_autoupdate_count"  # nombre de mises à jour automatiques déjà faites sur ce corps (diagnostic, tests)
ERROR_KEY = "hl_autoupdate_error"
_pending = {}  # nom du corps -> [dernière empreinte vue, instant de la dernière modification]
_busy = False
_clock = None  # horloge remplaçable par les tests


def _now():
    import time
    return time.monotonic() if _clock is None else _clock()


def enabled(body):
    return bool(getattr(body, "hl_rig_autoupdate", True))


def is_stale(body, adopt=False, *, current=None):
    """Vrai si les os ou les pièces dentaires ne correspondent plus à la morphologie actuelle. Ne fait aucune mise à jour ; `adopt=True` mémorise l'empreinte de morphologie d'un ancien rig à jour (écriture : jamais dans un gestionnaire de graphe de dépendances)."""
    rigs = skeleton.rigs_of(body)
    if len(rigs) != 1:
        return False
    rig = rigs[0]
    parts = dental.parts_of(body)
    if current is None:
        current = skeleton.morph_fingerprint(body)
    full = None
    for holder in [rig] + parts:
        stored = holder.get(skeleton.MORPH_FINGERPRINT)
        if stored is None:  # ancien rig : l'empreinte complète dit s'il est à jour
            full = skeleton.fingerprint(body) if full is None else full
            if holder.get(skeleton.FINGERPRINT if holder is rig else dental.FINGERPRINT) != full:
                return True
            if adopt:
                holder[skeleton.MORPH_FINGERPRINT] = current
        elif stored != current:
            return True
    return False


def _eligible(body):
    if not human.is_native(body) or not enabled(body):
        return False
    rigs = skeleton.rigs_of(body)
    return len(rigs) == 1 and rigs[0].get(skeleton.MARKER) == skeleton.VERSION


def refresh(body):
    """Met à jour os, yeux, dents et langue d'après la morphologie actuelle. Retourne True si une mise à jour a été faite."""
    global _busy
    if not _eligible(body) or not is_stale(body, adopt=True):
        return False
    _busy = True
    try:
        skeleton.update(body, dental=True)
        body[COUNT_KEY] = int(body.get(COUNT_KEY, 0)) + 1
        if ERROR_KEY in body:
            del body[ERROR_KEY]
    finally:
        _busy = False
    return True


def _timer():
    """Minuteur : régénère les corps dont les réglages sont stables depuis `DEBOUNCE`. Retourne l'intervalle suivant, ou None quand plus rien n'attend."""
    if not _pending:
        return None
    screen = bpy.context.screen
    if bpy.context.mode != "OBJECT" or (screen is not None and screen.is_animation_playing):
        return INTERVAL
    now = _now()
    for name in list(_pending):
        body = bpy.data.objects.get(name)
        if body is None or not _eligible(body):
            del _pending[name]
            continue
        seen, since = _pending[name]
        try:
            current = skeleton.morph_fingerprint(body)
            if not is_stale(body, current=current):
                del _pending[name]
                continue
            if seen is not None and current != seen:
                _pending[name] = [current, now]  # encore en mouvement
                continue
            _pending[name][0] = current
            if now - since < DEBOUNCE:
                continue
            del _pending[name]
            refresh(body)
        except human.HumanStateError:  # groupe ancien ou incompatible : voir la mise à niveau du corps
            _pending.pop(name, None)
        except Exception as error:  # ne jamais boucler : l'utilisateur garde le bouton manuel
            _pending.pop(name, None)
            body[ERROR_KEY] = str(error)[:200]
            print("HumanLoom : mise à jour automatique impossible pour", name, ":", error)
    return INTERVAL if _pending else None


def process_pending(wait=False):
    """Traite immédiatement les corps en attente (tests, scripts) : `wait=False` ignore le délai de stabilité."""
    global _clock
    saved = _clock
    if not wait:
        _clock = lambda: 1e12  # noqa: E731 : tout est « stable depuis longtemps »
        for entry in _pending.values():
            entry[1] = 0.0
    try:
        for _ in range(2):  # un premier passage met à jour la « dernière empreinte vue », le second régénère
            _timer()
    finally:
        _clock = saved
    return not _pending


def _queue(obj, *, stale_only=False):
    """Confie le contrôle au minuteur. Le balayage explicite compte seulement les corps obsolètes."""
    if obj.name in _pending or not _eligible(obj):
        return False
    current = None
    if stale_only:
        try:
            current = skeleton.morph_fingerprint(obj)
            if not is_stale(obj, current=current):
                return False
        except human.HumanStateError:
            return False
    _pending[obj.name] = [current, _now()]
    if not bpy.app.timers.is_registered(_timer):
        bpy.app.timers.register(_timer, first_interval=INTERVAL)
    return True


def scan_all():
    """Met en attente tous les corps obsolètes de la session (fichier enregistré avant la mise à jour : dents et langue de l'ancienne morphologie). Retourne leur nombre."""
    return sum(1 for obj in bpy.data.objects if _queue(obj, stale_only=True))


def _scan_timer():
    for obj in bpy.data.objects:  # scènes enregistrées avec un ancien groupe de nœuds : mise à niveau silencieuse (forme au neutre inchangée)
        if human.is_native(obj) and human.group_state(obj) == "old":  # un graphe personnalisé (« custom ») n'est JAMAIS touché ici : la mise à niveau est un choix explicite de l'artiste (audit B01)
            try:
                human.upgrade_node_group(obj)
            except Exception as error:  # noqa: BLE001
                print("HumanLoom : mise à niveau du groupe impossible pour", obj.name, ":", error)
    scan_all()
    return None


def _on_toggle(self, _context):
    if self.hl_rig_autoupdate:
        _queue(self)
    else:
        _pending.pop(self.name, None)


@bpy.app.handlers.persistent
def _on_depsgraph(scene, depsgraph=None):
    if _busy or depsgraph is None:
        return
    screen = getattr(bpy.context, "screen", None)
    if screen is not None and screen.is_animation_playing:
        return  # pas de régénération pendant la lecture d'une animation
    for update in depsgraph.updates:
        if isinstance(update.id, bpy.types.Object):
            _queue(getattr(update.id, "original", update.id))


@bpy.app.handlers.persistent
def _on_load(*_args):
    _pending.clear()
    if not bpy.app.timers.is_registered(_scan_timer):
        bpy.app.timers.register(_scan_timer, first_interval=1.5)  # le contexte n'est prêt qu'après le chargement


def register():
    bpy.types.Object.hl_rig_autoupdate = bpy.props.BoolProperty(
        name="Mise à jour automatique", default=True, update=_on_toggle,
        description="Repose les os et régénère les dents, la gencive et la langue quand la morphologie (sexe, âge, contrôles) change ; les expressions ne déclenchent rien")
    if _on_depsgraph not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(_on_depsgraph)
    if _on_load not in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.append(_on_load)


def unregister():
    for handlers, function in ((bpy.app.handlers.depsgraph_update_post, _on_depsgraph), (bpy.app.handlers.load_post, _on_load)):
        if function in handlers:
            handlers.remove(function)
    for function in (_timer, _scan_timer):
        if bpy.app.timers.is_registered(function):
            bpy.app.timers.unregister(function)
    _pending.clear()
    del bpy.types.Object.hl_rig_autoupdate
