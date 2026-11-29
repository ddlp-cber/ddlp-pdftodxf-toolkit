# =====================================================
# Fichier : desktop.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.3.0
# Modifications :
# - 2026-11-29 : Titre de fenêtre DDLP pdf2dxf Toolkit, dossier de données conservé - CB
# - 2026-11-28 : Recherche de mise à jour dans le pied de page (état dans le dossier de données) - CB
# - 2026-11-28 : Libellé de la boîte « Enregistrer sous » dans la langue de l'interface - CB
# - 2026-11-27 : Fenêtre Windows (WebView2 via pywebview) pour l'interface locale - CB
# =====================================================

"""Application Windows : l'interface locale de DDLP pdf2dxf Toolkit dans une fenêtre WebView2.

Le serveur écoute uniquement sur 127.0.0.1. L'enregistrement de l'archive des DXF et du
rapport passe par la boîte « Enregistrer sous » de Windows. Les dépendances de fenêtre
(pywebview) sont dans le groupe `windows-build` : `uv run --group windows-build pdftodxf-app`.
"""

from __future__ import annotations

import ctypes
from http.server import ThreadingHTTPServer
from functools import partial
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Thread

TITLE = "DDLP pdf2dxf Toolkit"
# Le dossier de données garde l'ancien nom : le journal et l'état des mises à jour survivent à la mise à niveau.
NOM_DOSSIER_DONNEES = "PDF 2 DXF Toolkit"
FOND = "#F3F0E7"
logger = logging.getLogger("ddlp_pdftodxf.desktop")


def dossier_donnees() -> Path:
    """Dossier utilisateur de l'application (journal), hors du paquet installé."""
    base = os.environ.get("LOCALAPPDATA")
    return (Path(base) if base else Path.home()) / "DDLP" / NOM_DOSSIER_DONNEES


def configurer_journal() -> Path:
    """Journal dans un fichier : l'application sans console n'a pas de sortie standard."""
    dossier = dossier_donnees()
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / "journal.log"
    gestionnaire = RotatingFileHandler(chemin, maxBytes=512 * 1024, backupCount=2, encoding="utf-8")
    gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    racine = logging.getLogger()
    racine.setLevel(logging.INFO)
    racine.addHandler(gestionnaire)
    logging.getLogger("ezdxf").setLevel(logging.WARNING)
    return chemin


def enregistrer_copie(source: Path, destination: Path) -> str:
    """Écrit la copie à côté de la destination avant de la remplacer (pas de fichier à moitié écrit)."""
    with TemporaryDirectory(dir=destination.parent, prefix="pdftodxf-") as temp:
        intermediaire = Path(temp) / "export"
        shutil.copyfile(source, intermediaire)
        intermediaire.replace(destination)
    return destination.name


def main() -> int:
    try:
        import webview

        from ddlp_pdftodxf import __version__
        from ddlp_pdftodxf import web
        from ddlp_pdftodxf.updates import VerificateurMiseAJour

        journal = configurer_journal()
        logger.info("%s %s démarre (journal : %s)", TITLE, __version__, journal)
        anciens = web.purger_temporaires()
        if anciens:
            logger.info("%s dossier(s) temporaire(s) ancien(s) supprimé(s).", anciens)

        webview.settings["ALLOW_FILE_URLS"] = False

        def choisir_destination(source: Path, nom: str) -> str | None:
            from System import Action  # type: ignore[import-not-found]

            from ddlp_pdftodxf.langues import filtre_fichier

            archive = nom.lower().endswith(".zip")
            types = (filtre_fichier(web.langue_du_fil(), archive),)
            choix: list[str] = []

            def afficher() -> None:
                selection = window.create_file_dialog(webview.FileDialog.SAVE, save_filename=nom, file_types=types)
                if isinstance(selection, str):
                    choix.append(selection)
                elif selection:
                    choix.append(selection[0])

            # La boîte de dialogue doit s'ouvrir dans le fil de l'interface, pas dans celui du serveur.
            window.native.Invoke(Action(afficher))
            return enregistrer_copie(source, Path(choix[0])) if choix else None

        verificateur = VerificateurMiseAJour(dossier_donnees() / "updates.json")
        gestionnaire = partial(web.Handler, save_export=choisir_destination, verificateur=verificateur)
        with ThreadingHTTPServer(("127.0.0.1", 0), gestionnaire) as serveur:
            url = f"http://127.0.0.1:{serveur.server_port}/"
            window = webview.create_window(
                TITLE,
                url,
                width=1180,
                height=820,
                min_size=(480, 520),
                text_select=True,
                background_color=FOND,
            )
            fil = Thread(target=serveur.serve_forever, daemon=True)
            fil.start()
            try:
                webview.start(gui="edgechromium")
            finally:
                serveur.shutdown()
                fil.join()
                web._fermer_sessions()
        logger.info("%s s'est arrêté.", TITLE)
    except Exception as exc:
        logger.exception("Démarrage impossible")
        if os.name == "nt":
            ctypes.windll.user32.MessageBoxW(None, f"Impossible de démarrer l’application.\n\n{exc}", TITLE, 0x10)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
