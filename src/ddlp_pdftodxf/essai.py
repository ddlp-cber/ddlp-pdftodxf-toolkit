# =====================================================
# Fichier : essai.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.3.0
# Modifications :
# - 2026-11-27 : Colonne calques_pdf dans le rapport - CB
# - 2026-11-27 : Unité des cotes, état du cartouche et source de l'échelle dans le rapport - CB
# - 2026-11-27 : Format de page, verdict d'échelle et alertes dans le rapport - CB
# - 2026-11-27 : Lancement de l'essai sur les PDF du dossier - CB
# - 2026-11-27 : Journal allégé et cotes sans trait signalées - CB
# - 2026-11-27 : Nom de DXF partagé avec l'interface - CB
# =====================================================

"""Essai en ligne de commande : audit des PDF et DXF des planches gardées."""

from __future__ import annotations

import argparse
import csv
import logging
from pathlib import Path

from ddlp_pdftodxf.export_dxf import ecrire_dxf
from ddlp_pdftodxf.planches import Planche, analyser, auditer_pdf, emprise_m, evaluer_verification, nom_dxf

logger = logging.getLogger("ddlp_pdftodxf")


def main(argv: list[str] | None = None) -> int:
    arguments = _arguments(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("ezdxf").setLevel(logging.WARNING)
    pdfs = _pdfs(arguments.pdfs)
    if not pdfs:
        logger.error("Aucun PDF à essayer.")
        return 2
    arguments.sortie.mkdir(parents=True, exist_ok=True)
    lignes: list[dict[str, str]] = []
    for pdf in pdfs:
        logger.info("PDF %s", pdf.name)
        for planche in auditer_pdf(pdf):
            lignes.append(_traiter(planche, arguments.sortie))
    _ecrire_rapport(arguments.sortie / "rapport.csv", lignes)
    gardes = sum(1 for ligne in lignes if ligne["decision"] == "garder")
    logger.info("Planches gardées : %s / %s. Rapport : %s", gardes, len(lignes), arguments.sortie / "rapport.csv")
    return 0


def _arguments(argv: list[str] | None) -> argparse.Namespace:
    parseur = argparse.ArgumentParser(description="Essai de conversion PDF architecte vers DXF.")
    parseur.add_argument("pdfs", nargs="*", type=Path, help="PDF à lire. Par défaut : samples/*.pdf")
    parseur.add_argument("-o", "--sortie", type=Path, default=Path("tmp/essais"))
    return parseur.parse_args(argv)


def _pdfs(chemins: list[Path]) -> list[Path]:
    if chemins:
        return chemins
    return sorted(Path("samples").glob("*.pdf"))


def _traiter(planche: Planche, sortie: Path) -> dict[str, str]:
    analyse = analyser(planche)
    cotes = analyse.resultats
    ok = analyse.ok
    emprise = emprise_m(planche)
    chemin_dxf = ""
    if planche.decision == "garder":
        nom = nom_dxf(planche)
        destination = sortie / nom
        ecrire_dxf(planche, destination)
        chemin_dxf = str(destination)
    echelle = f"1:{planche.echelle}" if planche.echelle else " ".join(planche.echelles_lues)
    emprise_txt = "" if emprise is None else f"{emprise[0]:.1f} m x {emprise[1]:.1f} m"
    logger.info(
        "  p%s %s %s %s | %s | traits %s | segments %s | cotes %s/%s | %s%s",
        planche.page,
        planche.decision,
        planche.identifiant or "-",
        planche.titre or "-",
        echelle or "-",
        planche.nb_traits,
        len(planche.segments),
        ok,
        len(cotes),
        emprise_txt,
        f" | {planche.limite}" if planche.limite else "",
    )
    if planche.decision != "garder":
        logger.info("    %s", planche.raison)
    manquantes = [str(valeur) for _contenu, valeur, etat in cotes if etat != "ok"]
    if manquantes:
        logger.info("    cotes sans trait unique : %s", ", ".join(manquantes))
    verification = ""
    alertes = ""
    if planche.decision == "garder":
        verdict = evaluer_verification(planche, analyse)
        verification = verdict.etat
        alertes = " | ".join(verdict.alertes)
        logger.info("    échelle %s : %s", verdict.etat, verdict.message)
        for alerte in verdict.alertes:
            logger.info("    attention : %s", alerte)
    return {
        "fichier": planche.fichier,
        "page": str(planche.page),
        "planche": planche.identifiant or "",
        "titre": planche.titre or "",
        "echelle": echelle,
        "format_papier": planche.format_papier,
        "echelle_source": planche.echelle_source,
        "cartouche": _etat_cartouche(planche),
        "unite_cotes": analyse.unite,
        "calques_pdf": " | ".join(planche.calques_pdf),
        "verification": verification,
        "alertes": alertes,
        "couverture_image": f"{planche.couverture_image:.2%}",
        "decision": planche.decision,
        "raison": planche.raison,
        "limite": planche.limite,
        "segments": str(len(planche.segments)),
        "textes": str(len(planche.textes)),
        "cotes_ok": str(ok),
        "cotes_lues": str(len(cotes)),
        "emprise": emprise_txt,
        "dxf": chemin_dxf,
    }


def _etat_cartouche(planche: Planche) -> str:
    if planche.cartouche_zone is None:
        return "non repere"
    return "delimite" if planche.cartouche_delimite else "repere sans bordure"


def _ecrire_rapport(chemin: Path, lignes: list[dict[str, str]]) -> None:
    champs = [
        "fichier",
        "page",
        "planche",
        "titre",
        "echelle",
        "format_papier",
        "echelle_source",
        "cartouche",
        "unite_cotes",
        "calques_pdf",
        "verification",
        "alertes",
        "couverture_image",
        "decision",
        "raison",
        "limite",
        "segments",
        "textes",
        "cotes_ok",
        "cotes_lues",
        "emprise",
        "dxf",
    ]
    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        writer = csv.DictWriter(fichier, fieldnames=champs, delimiter=";")
        writer.writeheader()
        writer.writerows(lignes)


if __name__ == "__main__":
    raise SystemExit(main())
