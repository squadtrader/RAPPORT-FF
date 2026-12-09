# -*- coding: utf-8 -*-
"""
Backfill ForexFactory : remonte dans les pages precedentes pour recuperer
les news des jours passes. Reutilise ff_cloud.py et le meme cache.

Usage :
    python ff_backfill.py                      # 10 pages, 30 jours
    python ff_backfill.py --pages 30 --jours 60
    python ff_backfill.py --debug 2            # affiche les dates brutes de la page 2
"""

import argparse
import time
from datetime import datetime, timedelta, timezone

import requests
from bs4 import BeautifulSoup

import ff_cloud as ff
from dedup_cache import charger_cache, sauvegarder_cache, marquer_traite
from git_utils import git_commit_et_push

BASE = "https://www.forexfactory.com/news"


def url_page(n):
    return BASE if n == 1 else f"{BASE}?page={n}"


def debug_page(n):
    """Affiche les textes de date bruts d'une page, pour verifier le format."""
    r = requests.get(url_page(n), headers=ff.HEADERS, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    blocs = soup.select(".news-block__item")
    print(f"{url_page(n)} -> {len(blocs)} blocs")
    for b in blocs[:15]:
        titre = b.select_one(".news-block__title a")
        span = b.select_one(".news-block__details span.nowrap")
        print(" -", (span.get_text(strip=True) if span else "???"),
              "|", (titre.get_text(strip=True)[:60] if titre else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=10)
    ap.add_argument("--jours", type=int, default=30)
    ap.add_argument("--debug", type=int, default=0)
    args = ap.parse_args()

    if args.debug:
        debug_page(args.debug)
        return

    maintenant = datetime.now(timezone.utc)
    debut = maintenant - timedelta(days=args.jours)
    cache = charger_cache(ff.NOM_SOURCE)
    total_ecrites = 0

    for page in range(1, args.pages + 1):
        ff.URL_LISTE = url_page(page)
        try:
            news, total_brut = ff.recuperer_liens_articles(maintenant)
        except requests.exceptions.RequestException as e:
            print(f"Page {page} : erreur {e}, arret.")
            break

        if total_brut == 0:
            print(f"Page {page} : vide, fin.")
            break

        ecrites, sans_date, trop_vieilles = 0, 0, 0
        for n in news:
            doc_id = ff.hash_url(n["url"])
            if doc_id in cache:
                continue
            if ff.page_erreur(n["titre"], n["extrait"]):
                marquer_traite(cache, doc_id)
                continue
            if n["date_pub"] is None:
                sans_date += 1
                continue
            if n["date_pub"] < debut:
                trop_vieilles += 1
                marquer_traite(cache, doc_id)
                continue
            ff.ecrire_news(n["titre"], n["url"], n["source"],
                           n["impact"], n["date_pub"], n["extrait"])
            marquer_traite(cache, doc_id)
            ecrites += 1

        total_ecrites += ecrites
        print(f"Page {page} : {total_brut} blocs, {len(news)} retenus, "
              f"{ecrites} ecrites, {sans_date} sans date lisible, "
              f"{trop_vieilles} hors fenetre.")

        sauvegarder_cache(ff.NOM_SOURCE, cache)
        time.sleep(2)  # politesse envers le serveur

    print(f"\nTermine : {total_ecrites} news ecrites au total.")
    if total_ecrites:
        git_commit_et_push(f"ForexFactory backfill : +{total_ecrites} news",
                           [ff.DOSSIER_DATA, ff.DOSSIER_CACHE])


if __name__ == "__main__":
    main()
