# =====================================================
# Fichier : generer_icone.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.1.0
# Modifications :
# - 2026-11-27 : Déclinaison du visuel « Plan d’architecte » aux tailles Windows
# - 2026-11-27 : Génération de l'icône Windows (pdftodxf-toolkit.ico) avec PyMuPDF - CB
# =====================================================

"""Décline le visuel source de l'icône au format ICO (images PNG de 16 à 256 px).

Lancer : uv run python packaging/windows/generer_icone.py
Le fichier .ico est versionné ; ce script ne sert qu'à le régénérer.
"""

from __future__ import annotations

import logging
from pathlib import Path
import struct

import pymupdf as fitz

logger = logging.getLogger("generer_icone")

DESTINATION = Path(__file__).resolve().parent / "pdftodxf-toolkit.ico"
SOURCE = DESTINATION.with_suffix(".png")
TAILLES = (16, 24, 32, 48, 64, 128, 256)


def generer() -> Path:
    source = fitz.Pixmap(str(SOURCE))
    images = [(taille, fitz.Pixmap(source, float(taille), float(taille)).tobytes("png")) for taille in TAILLES]
    entete = struct.pack("<HHH", 0, 1, len(images))
    decalage = len(entete) + 16 * len(images)
    repertoire = b""
    donnees = b""
    for taille, png in images:
        cote = 0 if taille >= 256 else taille
        repertoire += struct.pack("<BBBBHHII", cote, cote, 0, 0, 1, 32, len(png), decalage + len(donnees))
        donnees += png
    DESTINATION.write_bytes(entete + repertoire + donnees)
    return DESTINATION


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logger.info("Icône écrite : %s", generer())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
