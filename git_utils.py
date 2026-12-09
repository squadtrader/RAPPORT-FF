# -*- coding: utf-8 -*-
"""
Commit + push automatique. Ne plante jamais le script : en cas de probleme
(pas de depot git, pas de remote, etc.) il affiche un message et continue.
"""

import os
import subprocess


def _git(*args, check=True):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=check
    )


def git_commit_et_push(message, chemins):
    try:
        if _git("rev-parse", "--is-inside-work-tree", check=False).returncode != 0:
            print("Git : ce dossier n'est pas un depot git, commit/push ignore.")
            return

        # Identite par defaut si rien n'est configure (cas GitHub Actions)
        if not _git("config", "user.email", check=False).stdout.strip():
            _git("config", "user.email", "bot@users.noreply.github.com")
            _git("config", "user.name", "news-bot")

        chemins = [c for c in chemins if os.path.exists(c)]
        if not chemins:
            print("Git : rien a ajouter.")
            return

        _git("add", *chemins)

        # Rien de modifie ? (code 0 = aucune difference stagee)
        if _git("diff", "--cached", "--quiet", check=False).returncode == 0:
            print("Git : aucun changement a commiter.")
            return

        _git("commit", "-m", message)
        print(f"Git : commit '{message}'")

        if not _git("remote", check=False).stdout.strip():
            print("Git : aucun remote configure, push ignore.")
            return

        _git("pull", "--rebase", "--autostash", check=False)
        push = _git("push", check=False)
        if push.returncode == 0:
            print("Git : push OK.")
        else:
            print(f"Git : echec du push : {push.stderr.strip()}")

    except FileNotFoundError:
        print("Git n'est pas installe ou introuvable dans le PATH, ignore.")
    except subprocess.CalledProcessError as e:
        print(f"Git : erreur : {e.stderr.strip() if e.stderr else e}")
