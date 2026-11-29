# =====================================================
# Fichier : generer_notices.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.3.1
# Modifications :
# - 2026-11-29 : Nom public DDLP pdf2dxf Toolkit dans les notices - CB
# - 2026-11-27 : Adresse du code source de la version publiée en tête des notices - CB
# - 2026-11-27 : Licence d'Inno Setup lue depuis INNO_SETUP_DIR quand l'installateur est construit - CB
# - 2026-11-27 : Textes de licence d'origine ; option --livrable (fenêtre pywebview, Python, outils de construction) - CB
# - 2026-11-27 : Génération des notices des composants open source depuis les paquets installés - CB
# =====================================================

"""Génère src/ddlp_pdftodxf/legal/NOTICES.txt et recopie LICENSE.

Lancer après `uv sync` : uv run python outils/generer_notices.py
Pour l'application Windows (appelé par packaging/windows/build.ps1, groupe windows-build installé) :
uv run --group windows-build python outils/generer_notices.py --livrable
Les composants sont lus dans les métadonnées des paquets réellement installés,
dépendances indirectes comprises.
"""

from __future__ import annotations

from importlib import metadata
import logging
import os
from pathlib import Path
import re
import shutil
import sys

from ddlp_pdftodxf import SOURCE_URL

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


def _textes_licence(distribution: metadata.Distribution) -> list[tuple[str, str]]:
    """Textes d'origine (LICENSE, COPYING, NOTICE...) livrés dans les métadonnées du paquet installé."""
    textes: list[tuple[str, str]] = []
    for fichier in sorted(distribution.files or [], key=str):
        chemin = Path(str(fichier))
        dans_licences = "licenses" in chemin.parts and any(part.endswith(".dist-info") for part in chemin.parts)
        if dans_licences or chemin.name.lower().startswith(("license", "licence", "copying", "notice", "copyright")):
            source = Path(str(distribution.locate_file(fichier)))
            if source.is_file():
                textes.append((str(fichier), source.read_text(encoding="utf-8-sig", errors="replace").rstrip()))
    return textes


def _licence_inno() -> Path | None:
    """license.txt de l'Inno Setup installé, quand build.ps1 fabrique l'installateur (variable INNO_SETUP_DIR)."""
    dossier = os.environ.get("INNO_SETUP_DIR")
    if not dossier:
        return None
    chemin = Path(dossier) / "license.txt"
    if not chemin.is_file():
        logger.warning("Licence d'Inno Setup introuvable : %s", chemin)
        return None
    return chemin


def generer(livrable: bool = False) -> Path:
    """livrable=True : notices de l'application Windows (fenêtre pywebview, outils de construction, Python)."""
    composants: dict[str, metadata.Distribution] = {}
    _dependances(PAQUET, composants)
    if livrable:
        _dependances("pywebview", composants)
    composants.pop(_nom(PAQUET), None)
    outils: dict[str, metadata.Distribution] = {}
    if livrable:
        _dependances("pyinstaller", outils)
        outils = {cle: valeur for cle, valeur in outils.items() if cle not in composants}
    lignes = [
        "DDLP pdf2dxf Toolkit - Composants open source et remerciements",
        "",
        "Ce logiciel est distribué sous licence GNU Affero General Public License v3.0 (voir LICENSE.txt).",
        "Le code source de cette version est disponible à l'adresse",
        SOURCE_URL,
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
            "DDLP pdf2dxf Toolkit est lui-même publié sous AGPL-3.0.",
            f"Code source de cette version : {SOURCE_URL}",
            "",
        ]
    )
    if livrable:
        lignes.extend(
            [
                "Composants incorporés à l'application Windows",
                "",
                f"- Python {sys.version.split()[0]} (Python Software Foundation) : interpréteur et bibliothèque standard",
                "  incorporés ; licence PSF reproduite ci-dessous. https://www.python.org/",
                "- Microsoft Edge WebView2 : prérequis Microsoft distinct, installé sur le poste, sous ses propres conditions.",
                "  Les bibliothèques de chargement livrées avec pywebview et les runtimes Visual C++ sont aussi des",
                "  composants Microsoft distincts, sous leurs propres conditions.",
                "- JavaScript incorporé à pywebview (domJSON, Native Promise Only, Symbol-ES6) : licences MIT,",
                "  mentions dans les fichiers d'origine de pywebview.",
                "",
                "Outils de construction (non exécutés par l'application, cités pour mémoire)",
                "",
                "- PyInstaller : assemble le dossier de l'application (bootloader sous GPL-2.0 avec exception",
                "  pour les applications assemblées). https://pyinstaller.org/",
                "- uv et uv_build (Astral) : gestion de l'environnement et construction du paquet, sous MIT ou Apache-2.0.",
            ]
        )
        if _licence_inno() is not None:
            lignes.extend(
                [
                    "- Inno Setup (Jordan Russell, Martijn Laan et contributeurs) : construit l'installateur ; licence",
                    "  reproduite ci-dessous. https://jrsoftware.org/",
                ]
            )
        for cle in sorted(outils):
            distribution = outils[cle]
            lignes.append(
                f"- {distribution.metadata.get('Name', cle)} {distribution.version} ({_licence(distribution)}) : "
                f"dépendance de PyInstaller"
            )
        lignes.append("")
    lignes.extend(["Textes des licences d'origine", ""])
    for cle in sorted({**composants, **outils}):
        distribution = {**composants, **outils}[cle]
        for chemin, texte in _textes_licence(distribution):
            lignes.extend(
                [f"--- {distribution.metadata.get('Name', cle)} {distribution.version} : {chemin} ---", texte, ""]
            )
    if livrable:
        licence_inno = _licence_inno()
        if licence_inno is not None:
            lignes.extend(["--- Inno Setup : license.txt ---", licence_inno.read_text(encoding="utf-8-sig").rstrip(), ""])
        licence_python = Path(sys.base_prefix) / "LICENSE.txt"
        if licence_python.is_file():
            lignes.extend(
                [f"--- Python {sys.version.split()[0]} : LICENSE.txt ---", licence_python.read_text(encoding="utf-8-sig"), ""]
            )
        else:
            logger.warning("Licence de Python introuvable : %s", licence_python)
    LEGAL.mkdir(parents=True, exist_ok=True)
    destination = LEGAL / "NOTICES.txt"
    destination.write_text("\n".join(lignes), encoding="utf-8")
    shutil.copyfile(RACINE / "LICENSE", LEGAL / "LICENSE.txt")
    return destination


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    destination = generer(livrable="--livrable" in sys.argv[1:])
    logger.info("Notices écrites : %s", destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
