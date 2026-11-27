# =====================================================
# Fichier : generer_notices.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.0.0
# Modifications :
# - 2026-11-27 : Génération des notices des composants open source depuis les paquets installés - CB
# =====================================================

"""Génère src/ddlp_pdftodxf/legal/NOTICES.txt et recopie LICENSE.

Lancer après `uv sync` : uv run python outils/generer_notices.py
Les composants sont lus dans les métadonnées des paquets réellement installés,
dépendances indirectes comprises.
"""

from __future__ import annotations

from importlib import metadata
import logging
from pathlib import Path
import re
import shutil

logger = logging.getLogger("generer_notices")

RACINE = Path(__file__).resolve().parents[1]
LEGAL = RACINE / "src" / "ddlp_pdftodxf" / "legal"
PAQUET = "ddlp-pdftodxf"


def _nom(valeur: str) -> str:
    return re.sub(r"[-_.]+", "-", valeur).lower()


def _dependances(nom: str, vus: dict[str, metadata.Distribution]) -> None:
    cle = _nom(nom)
    if cle in vus:
        return
    try:
        distribution = metadata.distribution(nom)
    except metadata.PackageNotFoundError:
        logger.warning("Paquet %s non installé, ignoré.", nom)
        return
    vus[cle] = distribution
    for exigence in distribution.requires or []:
        if "extra ==" in exigence:
            continue
        brut = re.split(r"[\s;<>=!~\[(]", exigence, maxsplit=1)[0]
        if brut:
            _dependances(brut, vus)


def _licence(distribution: metadata.Distribution) -> str:
    infos = distribution.metadata
    expression = infos.get("License-Expression")
    if expression:
        return str(expression)
    libre = infos.get("License")
    if libre and len(libre) < 80:
        return str(libre)
    classes = [valeur.split("::")[-1].strip() for valeur in infos.get_all("Classifier") or [] if "License ::" in valeur]
    if classes:
        return ", ".join(classes)
    return "voir les métadonnées du paquet"


def _auteur(distribution: metadata.Distribution) -> str:
    infos = distribution.metadata
    return str(infos.get("Author") or infos.get("Author-email") or infos.get("Maintainer") or "non renseigné")


def _page(distribution: metadata.Distribution) -> str:
    infos = distribution.metadata
    adresse = infos.get("Home-page")
    if adresse:
        return str(adresse)
    for url in infos.get_all("Project-URL") or []:
        return str(url.split(",", 1)[-1]).strip()
    return ""


def generer() -> Path:
    composants: dict[str, metadata.Distribution] = {}
    _dependances(PAQUET, composants)
    composants.pop(_nom(PAQUET), None)
    lignes = [
        "PDF 2 DXF Toolkit - Composants open source et remerciements",
        "",
        "Ce logiciel est distribué sous licence GNU Affero General Public License v3.0 (voir LICENSE.txt).",
        "Il s'appuie sur les composants suivants, lus dans les paquets installés au moment de la génération.",
        "",
    ]
    for cle in sorted(composants):
        distribution = composants[cle]
        infos = distribution.metadata
        lignes.append(f"- {infos.get('Name', cle)} {distribution.version}")
        lignes.append(f"  Licence : {_licence(distribution)}")
        lignes.append(f"  Auteur : {_auteur(distribution)}")
        page = _page(distribution)
        if page:
            lignes.append(f"  Page : {page}")
        lignes.append("")
    lignes.extend(
        [
            "PyMuPDF et MuPDF (Artifex Software) sont sous licence AGPL-3.0 : c'est la raison pour laquelle",
            "PDF 2 DXF Toolkit est lui-même publié sous AGPL-3.0, code source disponible.",
            "",
        ]
    )
    LEGAL.mkdir(parents=True, exist_ok=True)
    destination = LEGAL / "NOTICES.txt"
    destination.write_text("\n".join(lignes), encoding="utf-8")
    shutil.copyfile(RACINE / "LICENSE", LEGAL / "LICENSE.txt")
    return destination


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    destination = generer()
    logger.info("Notices écrites : %s", destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
