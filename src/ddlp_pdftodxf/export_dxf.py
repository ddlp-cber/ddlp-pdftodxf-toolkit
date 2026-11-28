# =====================================================
# Fichier : export_dxf.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-28
# Modifié par : Cyril Bertez
# Version : 1.5.0
# Modifications :
# - 2026-11-28 : Avertissement « sans échelle » du DXF dans la langue de l'interface - CB
# - 2026-11-27 : Calques du PDF repris tels quels, épaisseur, pointillés et couleur de texte conservés - CB
# - 2026-11-27 : Export sans échelle (1:1 papier) avec texte d'avertissement sur le calque AVERTISSEMENT - CB
# - 2026-11-27 : Calque CARTOUCHE pour le cartouche de la planche - CB
# - 2026-11-27 : Calque REMPLI pour les contours de formes remplies - CB
# - 2026-11-27 : Export DXF millimètres des planches gardées - CB
# =====================================================

"""Écriture DXF en millimètres bâtiment.

Calques : une page dont le PDF porte des calques nommés les garde à l'identique (rien n'est inventé,
les éléments sans calque vont sur le calque 0). Une page sans calque nommé garde les calques de
l'outil (GEO, REMPLI, CARTOUCHE, COTE, NIVEAU, TEXTE).

Attributs : couleur, épaisseur de trait (lineweight) et pointillés (type de ligne) du PDF sont repris.
La géométrie n'est jamais modifiée.
"""

from __future__ import annotations

from pathlib import Path

import ezdxf
from ezdxf.colors import rgb2int
from ezdxf.enums import TextEntityAlignment
from ezdxf.lldxf.const import VALID_DXF_LINEWEIGHTS

from ddlp_pdftodxf.langues import texte_sans_echelle
from ddlp_pdftodxf.planches import PT_VERS_MM, Attributs, Planche, vers_mm

CALQUES_OUTIL = (("GEO", 7), ("REMPLI", 8), ("CARTOUCHE", 9), ("COTE", 1), ("NIVEAU", 3), ("TEXTE", 4))
CARACTERES_INTERDITS = '<>/\\":;?*|=`'
LONGUEUR_NOM_MAX = 255
_POIDS_DISPONIBLES = tuple(sorted(poids for poids in VALID_DXF_LINEWEIGHTS if poids > 0))


def nom_calque(nom_pdf: str) -> str:
    """Nom de calque DXF valide à partir d'un nom de calque PDF ; calque 0 si le nom est vide."""
    propre = "".join("_" if caractere in CARACTERES_INTERDITS or ord(caractere) < 32 else caractere for caractere in nom_pdf)
    propre = propre.strip()[:LONGUEUR_NOM_MAX].strip()
    return propre or "0"


def poids_trait(epaisseur_pt: float) -> int | None:
    """Épaisseur de trait du PDF (points) en lineweight DXF (centièmes de mm), valeur normalisée la plus proche."""
    if epaisseur_pt <= 0:
        return None
    centiemes = epaisseur_pt * PT_VERS_MM * 100.0
    return min(_POIDS_DISPONIBLES, key=lambda poids: abs(poids - centiemes))


class _Calques:
    """Calque DXF de chaque élément : celui du PDF si la page en a, sinon celui de l'outil."""

    def __init__(self, document: ezdxf.document.Drawing, planche: Planche) -> None:
        self._document = document
        self._pdf = planche.avec_calques_pdf
        self._noms: dict[str, str] = {}
        if not self._pdf:
            for nom, couleur in CALQUES_OUTIL:
                document.layers.add(nom, color=couleur)

    def choisir(self, couche: str, calque_pdf: str) -> str:
        if not self._pdf:
            return couche
        cle = calque_pdf.strip()
        if cle not in self._noms:
            nom = nom_calque(cle)
            if nom != "0" and not self._document.layers.has_entry(nom):
                self._document.layers.add(nom, color=7)
            self._noms[cle] = nom
        return self._noms[cle]


class _TypesLigne:
    """Types de ligne DXF créés à la demande à partir des motifs de pointillés du PDF."""

    def __init__(self, document: ezdxf.document.Drawing, echelle: int) -> None:
        self._document = document
        self._echelle = echelle
        self._noms: dict[tuple[float, ...], str] = {}

    def choisir(self, motif: tuple[float, ...]) -> str | None:
        if not motif:
            return None
        if motif not in self._noms:
            # Longueurs en unités du dessin : millimètres du papier multipliés par l'échelle, comme la géométrie.
            longueurs = [valeur * PT_VERS_MM * self._echelle for valeur in motif]
            descriptif = "_".join(f"{valeur:g}" for valeur in (round(v, 2) for v in longueurs))
            nom = f"PDF_{descriptif}" if len(descriptif) <= 100 else f"PDF_MOTIF_{len(self._noms) + 1}"
            if not self._document.linetypes.has_entry(nom):
                pattern = [sum(longueurs)]
                for index, valeur in enumerate(longueurs):
                    pattern.append(valeur if index % 2 == 0 else -valeur)
                self._document.linetypes.add(nom, pattern=pattern, description=f"Pointillés du PDF {descriptif}")
            self._noms[motif] = nom
        return self._noms[motif]


def _attributs_dxf(
    calques: _Calques, types: _TypesLigne, couche: str, attributs: Attributs, couleur: int | None
) -> dict[str, object]:
    donnees: dict[str, object] = {"layer": calques.choisir(couche, attributs.calque_pdf)}
    if couleur is not None:
        donnees["true_color"] = couleur
    poids = poids_trait(attributs.epaisseur)
    if poids is not None:
        donnees["lineweight"] = poids
    type_ligne = types.choisir(attributs.pointilles)
    if type_ligne is not None:
        donnees["linetype"] = type_ligne
    return donnees


def ecrire_dxf(planche: Planche, chemin: Path, langue: str = "fr") -> None:
    """Écrit une planche déjà filtrée. L'échelle doit être connue.

    langue ne change que le texte d'avertissement d'un export sans échelle.
    Sans argument, ce texte reste le français d'origine.
    """
    echelle = planche.echelle_export
    if echelle is None:
        raise ValueError(f"{planche.identifiant or planche.page} : échelle absente")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    document = ezdxf.new("R2010")
    document.units = ezdxf.units.MM
    document.header["$LWDISPLAY"] = 1
    calques = _Calques(document, planche)
    types = _TypesLigne(document, echelle)
    espace = document.modelspace()
    hauteur = planche.hauteur_pt
    for segment in planche.segments:
        espace.add_line(
            vers_mm(segment.x0, segment.y0, hauteur, echelle),
            vers_mm(segment.x1, segment.y1, hauteur, echelle),
            dxfattribs=_attributs_dxf(
                calques, types, segment.couche, segment.attributs, _couleur_dxf(segment.rouge, segment.vert, segment.bleu)
            ),
        )
    for polyligne in planche.polylignes:
        points = [vers_mm(x, y, hauteur, echelle) for x, y in polyligne.points]
        espace.add_lwpolyline(
            points,
            dxfattribs=_attributs_dxf(
                calques,
                types,
                polyligne.couche,
                polyligne.attributs,
                _couleur_dxf(polyligne.rouge, polyligne.vert, polyligne.bleu),
            ),
        )
    for texte in planche.textes:
        x_mm, y_mm = vers_mm(texte.x, texte.y, hauteur, echelle)
        hauteur_mm = texte.hauteur * PT_VERS_MM * echelle
        couleur = _couleur_dxf(*texte.couleur) if texte.couleur is not None else None
        entite = espace.add_text(
            texte.contenu,
            height=hauteur_mm,
            rotation=texte.rotation,
            dxfattribs=_attributs_dxf(calques, types, texte.couche, Attributs(texte.calque_pdf), couleur),
        )
        entite.set_placement((x_mm, y_mm), align=TextEntityAlignment.LEFT)
    if planche.sans_echelle:
        _avertissement_sans_echelle(document, planche, langue)
    document.saveas(chemin)


def _avertissement_sans_echelle(document: ezdxf.document.Drawing, planche: Planche, langue: str) -> None:
    """Texte d'avertissement dans le fichier : il reste avec le DXF même si celui-ci est renommé."""
    if not document.layers.has_entry("AVERTISSEMENT"):
        document.layers.add("AVERTISSEMENT", color=6)
    haut_mm = planche.hauteur_pt * PT_VERS_MM
    entite = document.modelspace().add_text(
        texte_sans_echelle(langue),
        height=4.0,
        dxfattribs={"layer": "AVERTISSEMENT"},
    )
    entite.set_placement((0.0, haut_mm + 8.0), align=TextEntityAlignment.LEFT)


def _couleur_dxf(rouge: float, vert: float, bleu: float) -> int:
    return rgb2int((round(rouge * 255), round(vert * 255), round(bleu * 255)))
