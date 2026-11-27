# =====================================================
# Fichier : cotes.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.1.0
# Modifications :
# - 2026-11-27 : Cotes sans correspondance listées une seule fois - CB
# - 2026-11-27 : Longueur minimale 20 pt, unité retenue à 3x la suivante (refuser plutôt que deviner) - CB
# - 2026-11-27 : Tolérance liée à la résolution de la cote, rayon de proximité élargi - CB
# - 2026-11-27 : Inférence de l'unité des cotes et contrôle sur les traits voisins - CB
# =====================================================

"""Contrôle des cotes chiffrées d'une planche.

L'unité des cotes (mm, cm ou m) n'est pas supposée : elle est déduite des cotes qui
retrouvent un trait de la bonne longueur. Un trait ne valide une cote que s'il est
proche du texte et parallèle à lui ; la somme de traits alignés bout à bout est admise
(cotes chaînées). Si l'unité n'est pas claire, le contrôle le dit.
"""

from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass, field
import math

PT_VERS_MM = 25.4 / 72.0
FACTEURS_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0}
# Bruit d'arrondi du PDF (coordonnées arrondies à 0,1 pt) admis en plus de la résolution de la cote.
BRUIT_PT = 0.15
# En dessous, un trait est trop court pour être mesuré : la cote n'est pas contrôlée.
LONGUEUR_MIN_PT = 20.0
# Distance maximale texte-trait : au moins ce rayon, ou six fois la taille du texte.
RAYON_MIN_PT = 48.0
# Écart d'angle admis entre le texte et le trait, en degrés.
TOLERANCE_ANGLE = 12.0
# Une unité n'est retenue que si elle a au moins ce multiple des correspondances de la suivante.
RATIO_UNITE = 3.0
# Jonction de deux traits alignés bout à bout, en points.
JONCTION_PT = 1.2


@dataclass(frozen=True)
class CoteLue:
    """Texte de cote : valeur lue, centre du texte, taille de police et angle (degrés)."""

    contenu: str
    valeur: float
    decimale: bool
    cx: float
    cy: float
    taille: float
    rotation: float


@dataclass
class AnalyseCotes:
    """Résultat du contrôle : unité retenue (vide si indéterminée) et état de chaque cote."""

    unite: str = ""
    resultats: list[tuple[str, float, str]] = field(default_factory=list)
    correspondances: dict[str, int] = field(default_factory=dict)
    indeterminee: bool = False

    @property
    def lues(self) -> int:
        return len(self.resultats)

    @property
    def ok(self) -> int:
        return sum(1 for _contenu, _valeur, etat in self.resultats if etat == "ok")


class _Index:
    """Traits horizontaux et verticaux rangés par ligne, pour retrouver les voisins d'un texte."""

    def __init__(self, segments: list[tuple[float, float, float, float]]) -> None:
        brut: dict[str, dict[int, list[tuple[float, float]]]] = {"h": {}, "v": {}}
        for x0, y0, x1, y1 in segments:
            if abs(y1 - y0) <= 0.5 and abs(x1 - x0) > 0.0:
                brut["h"].setdefault(round((y0 + y1) / 2.0), []).append((min(x0, x1), max(x0, x1)))
            elif abs(x1 - x0) <= 0.5 and abs(y1 - y0) > 0.0:
                brut["v"].setdefault(round((x0 + x1) / 2.0), []).append((min(y0, y1), max(y0, y1)))
        self.brut = brut
        self.fusion = {axe: {ligne: _fusionner(intervalles) for ligne, intervalles in lignes.items()} for axe, lignes in brut.items()}
        self.lignes = {axe: sorted(lignes) for axe, lignes in brut.items()}

    def longueurs_voisines(self, axe: str, perpendiculaire: float, parallele: float, rayon: float) -> list[float]:
        """Longueurs (pt) des traits et des chaînes de traits proches du point donné."""
        cles = self.lignes[axe]
        debut = bisect_left(cles, round(perpendiculaire - rayon))
        longueurs: list[float] = []
        for position in range(debut, len(cles)):
            ligne = cles[position]
            if ligne > perpendiculaire + rayon:
                break
            for source in (self.brut[axe][ligne], self.fusion[axe][ligne]):
                for a0, a1 in source:
                    if a1 >= parallele - rayon and a0 <= parallele + rayon:
                        longueurs.append(a1 - a0)
        return longueurs


def analyser_cotes(
    cotes: list[CoteLue],
    segments: list[tuple[float, float, float, float]],
    echelle: int,
) -> AnalyseCotes:
    """Contrôle chaque cote sur les traits voisins et en déduit l'unité (mm, cm ou m)."""
    if not cotes:
        return AnalyseCotes()
    index = _Index(segments)
    mm_par_pt = PT_VERS_MM * echelle
    longueurs = [_longueurs_pour(cote, index) for cote in cotes]
    correspondances: dict[str, int] = {}
    concernees: dict[str, list[int]] = {}
    for unite, facteur in FACTEURS_MM.items():
        positions = [
            position
            for position, cote in enumerate(cotes)
            if cote.decimale == (unite == "m")
            and LONGUEUR_MIN_PT <= cote.valeur * facteur / mm_par_pt
        ]
        concernees[unite] = positions
        correspondances[unite] = sum(
            1 for position in positions if _correspond(cotes[position], longueurs[position], facteur, mm_par_pt)
        )
    classement = sorted(correspondances.items(), key=lambda element: -element[1])
    meilleur, score = classement[0]
    second = classement[1][1]
    if score == 0:
        # Aucune unité ne donne de correspondance : les cotes lues sont listées comme non retrouvées.
        positions = sorted(set(concernees["mm"] + concernees["cm"])) or concernees["m"]
        resultats = [(cotes[p].contenu, _valeur(cotes[p]), "sans trait") for p in positions]
        return AnalyseCotes("", resultats, correspondances, False)
    if second > 0 and score < RATIO_UNITE * second:
        resultats = [(cotes[p].contenu, _valeur(cotes[p]), "sans trait") for p in concernees[meilleur]]
        return AnalyseCotes("", resultats, correspondances, True)
    facteur = FACTEURS_MM[meilleur]
    resultats = [
        (
            cotes[p].contenu,
            _valeur(cotes[p]),
            "ok" if _correspond(cotes[p], longueurs[p], facteur, mm_par_pt) else "sans trait",
        )
        for p in concernees[meilleur]
    ]
    return AnalyseCotes(meilleur, resultats, correspondances, False)


def _valeur(cote: CoteLue) -> float:
    return cote.valeur if cote.decimale else int(cote.valeur)


def _longueurs_pour(cote: CoteLue, index: _Index) -> list[float]:
    angle = cote.rotation % 180.0
    if min(angle, 180.0 - angle) <= TOLERANCE_ANGLE:
        axe = "h"
        perpendiculaire, parallele = cote.cy, cote.cx
    elif abs(angle - 90.0) <= TOLERANCE_ANGLE:
        axe = "v"
        perpendiculaire, parallele = cote.cx, cote.cy
    else:
        return []
    rayon = max(RAYON_MIN_PT, 6.0 * cote.taille)
    return index.longueurs_voisines(axe, perpendiculaire, parallele, rayon)


def _correspond(cote: CoteLue, longueurs: list[float], facteur: float, mm_par_pt: float) -> bool:
    attendu_pt = cote.valeur * facteur / mm_par_pt
    tolerance = tolerance_pt(cote, facteur, mm_par_pt)
    return any(abs(longueur - attendu_pt) <= tolerance for longueur in longueurs)


def tolerance_pt(cote: CoteLue, facteur: float, mm_par_pt: float) -> float:
    """Écart admis : demi-résolution de la cote affichée (dernier chiffre) plus le bruit d'arrondi du PDF."""
    if cote.decimale:
        decimales = len(cote.contenu.strip().replace("\u202f", "").replace(" ", "").split(",")[-1])
        resolution_mm = facteur * 10.0 ** -decimales
    else:
        resolution_mm = facteur
    return 0.5 * resolution_mm / mm_par_pt + BRUIT_PT


def _fusionner(intervalles: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Fusionne les traits alignés qui se touchent ou se recouvrent (cotes chaînées)."""
    fusion: list[tuple[float, float]] = []
    for debut, fin in sorted(intervalles):
        if fusion and debut <= fusion[-1][1] + JONCTION_PT:
            fusion[-1] = (fusion[-1][0], max(fusion[-1][1], fin))
        else:
            fusion.append((debut, fin))
    return fusion


def angle_degres(dx: float, dy: float) -> float:
    """Angle trigonométrique (degrés) d'un vecteur du repère page (Y vers le bas)."""
    return math.degrees(math.atan2(-dy, dx))

