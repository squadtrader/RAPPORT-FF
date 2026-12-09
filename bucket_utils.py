# -*- coding: utf-8 -*-
"""
Regle de nommage des fichiers de donnees, configurable.

Change simplement PERIODE ci-dessous (ou la variable d'environnement
FF_PERIODE) pour choisir la taille des fichiers :

    "jour"     -> un fichier par jour            FF-2026-12-09.txt
    "2jours"   -> jours pairs uniquement         FF-2026-12-10.txt
                  (impair -> pair suivant ; jour orphelin -> 02 du mois suivant)
    "semaine"  -> un fichier par semaine         FF-2026-12-07.txt (le lundi)
    "mois"     -> un fichier par mois            FF-2026-12-01.txt (le 1er)
"""

import calendar
import os
from datetime import date, timedelta

PERIODE = "semaine"   # "jour", "2jours", "semaine" ou "mois"


def date_bucket(d, periode=None):
    """Retourne la date (datetime.date) qui nomme le fichier contenant d."""
    periode = (periode or os.environ.get("FF_PERIODE") or PERIODE).lower()

    if periode == "jour":
        return d

    if periode == "semaine":
        return d - timedelta(days=d.weekday())  # lundi de la semaine

    if periode == "mois":
        return date(d.year, d.month, 1)

    if periode == "2jours":
        jour = d.day if d.day % 2 == 0 else d.day + 1
        dernier_jour = calendar.monthrange(d.year, d.month)[1]
        if jour <= dernier_jour:
            return date(d.year, d.month, jour)
        if d.month == 12:
            return date(d.year + 1, 1, 2)
        return date(d.year, d.month + 1, 2)

    raise ValueError(f"PERIODE inconnue : {periode!r} "
                     f"(choix : jour, 2jours, semaine, mois)")


def nom_fichier(prefixe, d):
    b = date_bucket(d)
    return f"{prefixe}-{b.year:04d}-{b.month:02d}-{b.day:02d}.txt"


if __name__ == "__main__":
    for p in ("jour", "2jours", "semaine", "mois"):
        print(p, "->", nom_fichier("FF", date(2026, 12, 9)) if False
              else f"FF-{date_bucket(date(2026, 12, 9), p)}.txt")
