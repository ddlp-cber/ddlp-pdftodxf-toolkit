# =====================================================
# Fichier : updates.py
# Créé le : 2026-11-28
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-28
# Modifié par : Cyril Bertez
# Version : 1.0.0
# Modifications :
# - 2026-11-28 : Vérification de version reprise de l'Opti Toolkit, adaptée à PDF 2 DXF Toolkit - CB
# =====================================================

"""Vérification manuelle ou quotidienne de la dernière version publiée.

Le manifeste est un petit fichier JSON `{"version": "X.Y.Z", "url": "https://ddlp.ovh/..."}`.
Rien n'est téléchargé ni installé : l'interface propose seulement un lien vers le site DDLP Lab.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
import re
from threading import Lock
import time
from urllib.parse import urlsplit
from urllib.request import urlopen

from ddlp_pdftodxf import __version__

logger = logging.getLogger("ddlp_pdftodxf.updates")

# Point ouvert : le manifeste est à publier à la livraison, à cette adresse.
MANIFEST_URL = "https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json"
HOTE_AUTORISE = "ddlp.ovh"
MANIFESTE_MAX_OCTETS = 4096
INTERVALLE_AUTO_S = 24 * 60 * 60


def verifier_version() -> dict[str, str]:
    """Lit le manifeste publié. Lève OSError ou ValueError si la vérification est impossible."""
    with urlopen(MANIFEST_URL, timeout=5) as reponse:
        contenu = reponse.read(MANIFESTE_MAX_OCTETS + 1)
    if len(contenu) > MANIFESTE_MAX_OCTETS:
        raise ValueError("Manifeste de mise à jour trop volumineux.")
    return lire_manifeste(json.loads(contenu))


def lire_manifeste(manifeste: object) -> dict[str, str]:
    """Renvoie {version, url} si une version plus récente existe, sinon {}."""
    if not isinstance(manifeste, dict):
        raise ValueError("Manifeste de mise à jour invalide.")
    version = manifeste.get("version")
    url = manifeste.get("url")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6}){2}", version):
        raise ValueError("Version de mise à jour invalide.")
    if not isinstance(url, str):
        raise ValueError("Lien de mise à jour invalide.")
    cible = urlsplit(url)
    if cible.scheme != "https" or cible.netloc != HOTE_AUTORISE or not cible.path.startswith("/"):
        raise ValueError("Le lien de mise à jour doit pointer vers le site DDLP Lab.")
    derniere = tuple(map(int, version.split(".")))
    courante = tuple(map(int, __version__.split(".")))
    return {"version": version, "url": url} if derniere > courante else {}


class VerificateurMiseAJour:
    """Garde le résultat du jour, échecs compris, sans bloquer le démarrage."""

    def __init__(self, chemin_etat: Path) -> None:
        self.chemin_etat = chemin_etat
        self.verrou = Lock()
        try:
            etat = json.loads(chemin_etat.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            etat = {}
        self.etat: dict[str, object] = etat if isinstance(etat, dict) else {}

    def verifier(self, *, automatique: bool = False) -> dict[str, str]:
        """Résultat de la vérification. Un contrôle automatique réutilise celui des dernières 24 h."""
        with self.verrou:
            maintenant = time.time()
            controle = self.etat.get("controle")
            if (
                automatique
                and self.etat.get("version_app") == __version__
                and isinstance(controle, (int, float))
                and 0 <= maintenant - controle < INTERVALLE_AUTO_S
            ):
                if self.etat.get("echec"):
                    raise OSError("Vérification indisponible lors du dernier contrôle.")
                memorise = self.etat.get("resultat")
                if memorise == {}:
                    return {}
                try:
                    return lire_manifeste(memorise)
                except ValueError:
                    pass  # Un résultat mémorisé invalide ne doit jamais fournir un lien non vérifié.
            self.etat = {"version_app": __version__, "controle": maintenant, "echec": True}
            try:
                resultat = verifier_version()
                self.etat.update(resultat=resultat, echec=False)
                return resultat
            finally:
                try:
                    self.chemin_etat.parent.mkdir(parents=True, exist_ok=True)
                    self.chemin_etat.write_text(json.dumps(self.etat), encoding="utf-8")
                except OSError:
                    logger.warning("Résultat de la vérification non enregistré (profil en lecture seule).")
