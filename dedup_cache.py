# -*- coding: utf-8 -*-
"""
Cache de deduplication local : cache/<source>.json
Format : {"<hash>": "<date ISO UTC du traitement>", ...}
Les entrees de plus de DUREE_CONSERVATION_JOURS sont purgees a la sauvegarde.
"""

import json
import os
from datetime import datetime, timedelta, timezone

DOSSIER_CACHE = "cache"
DUREE_CONSERVATION_JOURS = 30


def _chemin(source):
    return os.path.join(DOSSIER_CACHE, f"{source}.json")


def charger_cache(source):
    chemin = _chemin(source)
    if not os.path.exists(chemin):
        return {}
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError) as e:
        print(f"Cache illisible ({e}), on repart d'un cache vide.")
        return {}


def marquer_traite(cache, doc_id):
    cache[doc_id] = datetime.now(timezone.utc).isoformat()


def sauvegarder_cache(source, cache):
    limite = datetime.now(timezone.utc) - timedelta(days=DUREE_CONSERVATION_JOURS)
    propre = {}
    for doc_id, horodatage in cache.items():
        try:
            if datetime.fromisoformat(horodatage) >= limite:
                propre[doc_id] = horodatage
        except (ValueError, TypeError):
            propre[doc_id] = horodatage
    cache.clear()
    cache.update(propre)

    os.makedirs(DOSSIER_CACHE, exist_ok=True)
    with open(_chemin(source), "w", encoding="utf-8") as f:
        json.dump(propre, f, indent=1, sort_keys=True)
