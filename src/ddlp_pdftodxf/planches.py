# =====================================================
# Fichier : planches.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 2.2.0
# Modifications :
# - 2026-11-27 : Calque PDF, épaisseur, pointillés et couleur de texte lus ; fusion des traits limitée aux traits identiques - CB
# - 2026-11-27 : Page exportable sans échelle (échelle papier 1:1) sur demande explicite, suffixe _SANS-ECHELLE - CB
# - 2026-11-27 : Lecture, tri et contrôle d'échelle des planches - CB
# - 2026-11-27 : Format de page, verdict de vérification d'échelle, éléments ignorés, texte à l'origine réelle - CB
# - 2026-11-27 : Moteur générique : repère de la page tournée, cartouche et échelle lus par libellés,
#   unité des cotes déduite, cartouche conservé sur un calque - CB
# =====================================================

"""Lecture des planches PDF et contrôle des cotes.

Le moteur ne suppose ni cabinet d'architectes, ni gabarit de cartouche, ni unité de cotes.
Dans le doute (échelle ambiguë, unité indéterminée, cartouche non délimité), il refuse la
page ou le dit : il ne devine pas.

L'échelle du cartouche (1:100, 1:50) passe du point PDF au millimètre bâtiment.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
import re
import unicodedata

import pymupdf as fitz

from ddlp_pdftodxf.cartouche import (
    LONGUEUR_TRAIT_LONG,
    Cartouche,
    ResultatEchelle,
    TraitLong,
    Zone,
    dans_zone,
    lire_cartouche,
    lire_echelle,
)
from ddlp_pdftodxf.cotes import PT_VERS_MM, AnalyseCotes, CoteLue, analyser_cotes

# Marge du cadre de page : au moins 18 pt, ou cette part de la plus grande dimension.
MARGE_CADRE_MIN_PT = 18
MARGE_CADRE_RELATIVE = 0.02
# Une page avec moins de tracés que cela n'est pas une planche (page de garde, photographies).
TRACES_MIN = 30
COUVERTURE_IMAGE_MAX = 0.25
# Formats ISO (petit côté, grand côté) en mm. L'échelle du cartouche suppose une impression à 100 %.
FORMATS_PAPIER = {
    "A0": (841.0, 1189.0),
    "A1": (594.0, 841.0),
    "A2": (420.0, 594.0),
    "A3": (297.0, 420.0),
    "A4": (210.0, 297.0),
}
FORMATS_PLANCHE = ("A0", "A1", "A2", "A3")
TOLERANCE_FORMAT_MM = 3.0
# En dessous de cette part de cotes retrouvées sur un trait, l'échelle est jugée suspecte.
SEUIL_COTES_SUSPECT = 0.5
LONGUEUR_TRAIT_MIN_PT = 0.4

_COTE = re.compile(r"^\d{2,5}$")
_COTE_DECIMALE = re.compile(r"^\d{1,3},\d{1,3}$")
_NIVEAU = re.compile(r"^(?:±|\+|-)?\d+,\d+$")


@dataclass(frozen=True)
class Attributs:
    """Attributs d'un tracé du PDF repris tels quels dans le DXF (la géométrie n'en dépend pas).

    calque_pdf : nom du calque PDF (vide si le tracé n'en a pas).
    epaisseur : épaisseur de trait du PDF en points (0 : non précisée).
    pointilles : motif de pointillés du PDF en points, alternance trait et blanc (vide : trait continu).
    """

    calque_pdf: str = ""
    epaisseur: float = 0.0
    pointilles: tuple[float, ...] = ()


_SANS_ATTRIBUT = Attributs()


@dataclass(frozen=True)
class Segment:
    """Trait en coordonnées de la page affichée (origine en haut à gauche, Y vers le bas).

    couche : rôle du trait dans l'analyse (GEO, REMPLI, CARTOUCHE). Le calque réellement écrit dans
    le DXF dépend de la page (voir export_dxf).
    """

    x0: float
    y0: float
    x1: float
    y1: float
    rouge: float
    vert: float
    bleu: float
    couche: str = "GEO"
    attributs: Attributs = _SANS_ATTRIBUT


@dataclass(frozen=True)
class Polyligne:
    """Courbe aplatie, mêmes coordonnées que Segment."""

    points: tuple[tuple[float, float], ...]
    rouge: float
    vert: float
    bleu: float
    couche: str = "GEO"
    attributs: Attributs = _SANS_ATTRIBUT


@dataclass(frozen=True)
class Texte:
    """Texte du PDF. couleur : couleur du texte (0 à 1), ou None si inconnue."""

    contenu: str
    x: float
    y: float
    hauteur: float
    rotation: float
    couche: str
    cx: float = 0.0
    cy: float = 0.0
    calque_pdf: str = ""
    couleur: tuple[float, float, float] | None = None


@dataclass
class Planche:
    fichier: str
    page: int
    largeur_pt: float
    hauteur_pt: float
    identifiant: str | None
    titre: str | None
    echelle: int | None
    echelles_lues: tuple[str, ...]
    couverture_image: float
    nb_images: int
    nb_traits: int
    decision: str
    raison: str
    limite: str = ""
    format_papier: str = ""
    echelle_source: str = ""
    cartouche_zone: Zone | None = None
    cartouche_delimite: bool = False
    unite_cotes: str = ""
    remplissages: int = 0
    traits_courts_ignores: int = 0
    # Page vectorielle dont seule l'échelle manque : exportable à l'échelle papier si l'utilisateur le demande.
    sans_echelle_possible: bool = False
    # Choix explicite de l'utilisateur pour la durée d'un export : DXF à l'échelle papier (1:1).
    sans_echelle: bool = False
    # Noms des calques du PDF présents sur la page. S'il y en a, le DXF les reprend à l'identique.
    calques_pdf: tuple[str, ...] = ()
    segments: list[Segment] = field(default_factory=list)
    polylignes: list[Polyligne] = field(default_factory=list)
    textes: list[Texte] = field(default_factory=list)

    @property
    def echelle_export(self) -> int | None:
        """Rapport d'échelle appliqué à l'export : l'échelle lue, 1 si l'export sans échelle est demandé, sinon rien."""
        if self.echelle is not None:
            return self.echelle
        return 1 if self.sans_echelle and self.sans_echelle_possible else None

    @property
    def avec_calques_pdf(self) -> bool:
        """Vrai si la page porte des calques nommés : le DXF les reprend et n'en invente aucun."""
        return bool(self.calques_pdf)


@dataclass(frozen=True)
class Verification:
    """Verdict sur la fiabilité de l'échelle appliquée à une planche.

    etat : verifiee, partielle, suspecte ou non_verifiee.
    alertes : points à lire avant d'utiliser le DXF.
    informations : éléments du PDF traités à part (contours de formes remplies, traits ignorés).
    """

    etat: str
    message: str
    alertes: tuple[str, ...] = ()
    informations: tuple[str, ...] = ()


@dataclass
class _Compteurs:
    traits_courts: int = 0


def auditer_pdf(chemin: Path, nom: str | None = None) -> list[Planche]:
    """Audite chaque page et extrait la géométrie des planches à garder."""
    document = fitz.open(chemin)
    try:
        fichier = nom or chemin.name
        return [_auditer_page(document[index], fichier, index) for index in range(document.page_count)]
    finally:
        document.close()


def analyser(planche: Planche) -> AnalyseCotes:
    """Contrôle des cotes de la planche chargée : unité déduite, état de chaque cote."""
    if planche.echelle is None:
        return AnalyseCotes()
    cotes: list[CoteLue] = []
    for texte in planche.textes:
        if texte.couche not in ("COTE", "NIVEAU"):
            continue
        nombre = _normaliser_nombre(texte.contenu)
        if texte.couche == "COTE" and _COTE.match(nombre):
            valeur, decimale = float(int(nombre)), False
        elif _COTE_DECIMALE.match(nombre):
            valeur, decimale = float(nombre.replace(",", ".")), True
        else:
            continue
        cotes.append(CoteLue(texte.contenu, valeur, decimale, texte.cx, texte.cy, texte.hauteur, texte.rotation))
    segments = [(s.x0, s.y0, s.x1, s.y1) for s in planche.segments if s.couche == "GEO"]
    analyse = analyser_cotes(cotes, segments, planche.echelle)
    planche.unite_cotes = analyse.unite
    return analyse


def verifier_cotes(planche: Planche) -> list[tuple[str, float, str]]:
    """Compare chaque cote à la longueur d'un trait voisin, dans l'unité déduite des cotes."""
    return analyser(planche).resultats


def format_papier(largeur_pt: float, hauteur_pt: float) -> str:
    """Nom du format ISO (A0 à A4) de la page, ou chaîne vide si non standard."""
    petit, grand = sorted((largeur_pt * PT_VERS_MM, hauteur_pt * PT_VERS_MM))
    for nom, (court, long) in FORMATS_PAPIER.items():
        if abs(petit - court) <= TOLERANCE_FORMAT_MM and abs(grand - long) <= TOLERANCE_FORMAT_MM:
            return nom
    return ""


def evaluer_verification(planche: Planche, analyse: AnalyseCotes | None = None) -> Verification:
    """Verdict sur l'échelle : les cotes chiffrées retrouvées sur un trait la confirment ou non.

    Une planche sans cote lue n'est pas contrôlée : le verdict le dit, il ne la déclare pas bonne.
    """
    if analyse is None:
        analyse = analyser(planche)
    alertes: list[str] = []
    informations: list[str] = []
    if planche.format_papier not in FORMATS_PLANCHE:
        dimensions = f"{planche.largeur_pt * PT_VERS_MM:.0f} x {planche.hauteur_pt * PT_VERS_MM:.0f} mm"
        format_lu = planche.format_papier or f"non standard ({dimensions})"
        alertes.append(
            f"Format de page {format_lu} inhabituel pour une planche à l'échelle : "
            "vérifiez que le PDF n'a pas été réduit à l'impression."
        )
    if planche.cartouche_zone is None:
        alertes.append("Cartouche non repéré : s'il existe, son contenu est exporté avec le dessin.")
    elif not planche.cartouche_delimite:
        endroit = "vérifiez-le sur la planche" if planche.avec_calques_pdf else "vérifiez le calque CARTOUCHE"
        alertes.append(f"Cartouche repéré sans traits de bordure nets : {endroit}.")
    if planche.echelle_source == "dessin":
        alertes.append("Échelle lue dans le dessin, sans libellé « échelle » repéré à côté : vérifiez-la.")
    if planche.remplissages:
        endroit = "sur leur calque du PDF" if planche.avec_calques_pdf else "sur le calque REMPLI"
        informations.append(
            f"{planche.remplissages} forme(s) remplie(s) exportée(s) en contour {endroit} "
            "(le remplissage lui-même n'est pas repris)."
        )
    if planche.avec_calques_pdf:
        informations.append(
            f"{len(planche.calques_pdf)} calque(s) du PDF repris tels quels dans le DXF "
            "(aucun calque ajouté par l'outil)."
        )
    if planche.traits_courts_ignores:
        informations.append(
            f"{planche.traits_courts_ignores} trait(s) de moins de {LONGUEUR_TRAIT_MIN_PT} pt ignoré(s)."
        )
    figees = (tuple(alertes), tuple(informations))
    if planche.echelle is None:
        return Verification("non_verifiee", "Échelle absente du cartouche.", *figees)
    lues = analyse.lues
    if analyse.indeterminee:
        message = (
            "Unité des cotes indéterminée (plusieurs unités donnent des correspondances) : "
            "l'échelle n'est pas vérifiée. Mesurez une dimension connue dans la CAO."
        )
        return Verification("non_verifiee", message, *figees)
    if lues == 0:
        message = (
            "Aucune cote chiffrée contrôlable : l'échelle n'est pas vérifiée. "
            "Mesurez une dimension connue dans la CAO avant d'utiliser ce DXF."
        )
        return Verification("non_verifiee", message, *figees)
    if not analyse.unite:
        message = (
            f"Aucune des {lues} cotes ne correspond à un trait voisin, ni en mm, ni en cm, ni en m : "
            "l'échelle ou la lecture des cotes est peut-être fausse."
        )
        return Verification("suspecte", message, *figees)
    ok = analyse.ok
    pluriel = "s" if ok > 1 else ""
    unite = f"unité des cotes : {analyse.unite}"
    if ok == lues:
        return Verification("verifiee", f"{ok} cote{pluriel} contrôlée{pluriel} sur un trait ({unite}).", *figees)
    if ok / lues < SEUIL_COTES_SUSPECT:
        message = (
            f"Seulement {ok} cote{pluriel} sur {lues} retrouvée{pluriel} sur un trait ({unite}) : "
            "l'échelle ou l'unité des cotes est peut-être fausse."
        )
        return Verification("suspecte", message, *figees)
    return Verification("partielle", f"{ok} cotes sur {lues} contrôlées sur un trait ({unite}).", *figees)


def charger_dessin(chemin: Path, planche: Planche) -> None:
    """Charge traits, textes et limites d'une page, même si le tri automatique l'écartait."""
    document = fitz.open(chemin)
    try:
        if planche.page < 1 or planche.page > document.page_count:
            raise ValueError(f"Page {planche.page} absente du PDF.")
        page = document[planche.page - 1]
        textes = _textes_bruts(page)
        dessins = page.get_drawings()
        planche.segments, planche.polylignes, planche.remplissages, planche.traits_courts_ignores = _geometrie(
            dessins,
            page.rotation_matrix,
            float(page.rect.width),
            float(page.rect.height),
            planche.cartouche_zone,
        )
        planche.textes = _textes_dessin(textes, planche.cartouche_zone)
        planche.calques_pdf = _noms_calques(dessins, textes)
    finally:
        document.close()
    planche.limite = _limite(planche.titre)


def emprise_m(planche: Planche) -> tuple[float, float] | None:
    """Largeur et hauteur du dessin exporté (hors cartouche), en mètres."""
    if planche.echelle is None:
        return None
    xs: list[float] = []
    ys: list[float] = []
    for segment in planche.segments:
        if segment.couche == "CARTOUCHE":
            continue
        for x_pt, y_pt in ((segment.x0, segment.y0), (segment.x1, segment.y1)):
            x_mm, y_mm = vers_mm(x_pt, y_pt, planche.hauteur_pt, planche.echelle)
            xs.append(x_mm)
            ys.append(y_mm)
    if not xs:
        return None
    return (max(xs) - min(xs)) / 1000.0, (max(ys) - min(ys)) / 1000.0


def _auditer_page(page: fitz.Page, fichier: str, index: int) -> Planche:
    matrice = page.rotation_matrix
    largeur = float(page.rect.width)
    hauteur = float(page.rect.height)
    textes_bruts = _textes_bruts(page)
    dessins = page.get_drawings()
    traits_h, traits_v = _traits_longs(dessins, matrice, largeur, hauteur)
    cartouche: Cartouche = lire_cartouche(textes_bruts, traits_h, traits_v, largeur, hauteur)
    echelle: ResultatEchelle = lire_echelle(textes_bruts, largeur, hauteur)
    nb_images, couverture = _images(page)
    decision, raison = _decider(len(dessins), couverture, cartouche.titre, echelle, len(textes_bruts))
    planche = Planche(
        fichier=fichier,
        page=index + 1,
        largeur_pt=largeur,
        hauteur_pt=hauteur,
        identifiant=cartouche.identifiant,
        titre=cartouche.titre,
        echelle=echelle.valeur,
        echelles_lues=echelle.lues,
        couverture_image=couverture,
        nb_images=nb_images,
        nb_traits=len(dessins),
        decision=decision,
        raison=raison,
        limite=_limite(cartouche.titre) if decision == "garder" else "",
        format_papier=format_papier(largeur, hauteur),
        echelle_source=echelle.source,
        cartouche_zone=cartouche.zone,
        cartouche_delimite=cartouche.delimite,
        sans_echelle_possible=_sans_echelle_possible(len(dessins), couverture, cartouche.titre, echelle, len(textes_bruts)),
        calques_pdf=_noms_calques(dessins, textes_bruts),
    )
    if decision == "garder":
        planche.segments, planche.polylignes, planche.remplissages, planche.traits_courts_ignores = _geometrie(
            dessins, matrice, largeur, hauteur, cartouche.zone
        )
        planche.textes = _textes_dessin(textes_bruts, cartouche.zone)
    return planche


def _decider(
    nb_traits: int, couverture: float, titre: str | None, echelle: ResultatEchelle, nb_textes: int
) -> tuple[str, str]:
    titre_l = (titre or "").lower()
    if nb_traits < TRACES_MIN:
        return "ecarter", "peu de tracés vectoriels : page de garde, photographies ou texte seul"
    if couverture >= COUVERTURE_IMAGE_MAX:
        return "ecarter", "fond cartographique ou image couvrant une grande part de la page, hors dessin vectoriel"
    if "photo" in titre_l or "insertion" in titre_l:
        return "ecarter", "photographies, pas de géométrie à vectoriser"
    if "situation" in titre_l:
        return "ecarter", "plan de situation : fond cartographique, hors modèle bâtiment"
    if nb_textes == 0:
        return (
            "ecarter",
            "aucun texte lisible (texte vectorisé ou export sans cartouche) : échelle impossible à lire, page non convertie",
        )
    if echelle.valeur is None:
        if echelle.motif == "ambigue":
            lues = ", ".join(echelle.lues)
            return "ecarter", f"plusieurs échelles sur la page ({lues}) : échelle non certaine, page non convertie"
        lues = f" (lu : {', '.join(echelle.lues)})" if echelle.lues else ""
        return "ecarter", f"échelle absente ou illisible{lues} : page non convertie"
    origine = "près du libellé du cartouche" if echelle.source == "libellé" else "dans le dessin"
    return "garder", f"planche vectorielle au 1:{echelle.valeur} (échelle lue {origine})"


def _sans_echelle_possible(
    nb_traits: int, couverture: float, titre: str | None, echelle: ResultatEchelle, nb_textes: int
) -> bool:
    """Page vectorielle écartée pour la seule raison d'une échelle illisible, absente ou ambiguë.

    Seule cette page peut être exportée à l'échelle papier, sur demande explicite : elle a de la
    géométrie, pas de fond d'image, et ne se présente pas comme une photo ou un plan de situation.
    """
    titre_l = (titre or "").lower()
    if nb_traits < TRACES_MIN or couverture >= COUVERTURE_IMAGE_MAX:
        return False
    if "photo" in titre_l or "insertion" in titre_l or "situation" in titre_l:
        return False
    return nb_textes == 0 or echelle.valeur is None


def _limite(titre: str | None) -> str:
    titre_l = (titre or "").lower()
    if " et " in titre_l:
        return "deux vues sur la meme planche, exportees ensemble"
    if "façade" in titre_l or "facade" in titre_l:
        return "plusieurs facades sur la meme planche, exportees ensemble"
    return ""


def _noms_calques(dessins: list[dict[str, object]], textes: list[dict[str, object]]) -> tuple[str, ...]:
    """Noms des calques du PDF portés par les tracés et textes de la page, dans l'ordre d'apparition."""
    noms: dict[str, None] = {}
    for trace in dessins:
        nom = str(trace.get("layer") or "").strip()
        if nom:
            noms.setdefault(nom, None)
    for texte in textes:
        nom = str(texte.get("calque") or "").strip()
        if nom:
            noms.setdefault(nom, None)
    return tuple(noms)


def _calques_des_textes(page: fitz.Page) -> dict[tuple[float, float], str]:
    """Calque PDF de chaque texte, retrouvé par l'origine de son premier caractère (repère de la page non tournée)."""
    calques: dict[tuple[float, float], str] = {}
    try:
        traces = page.get_texttrace()
    except Exception:  # noqa: BLE001 - PyMuPDF peut échouer sur un PDF atypique : les textes restent lus, sans calque.
        return calques
    for trace in traces:
        nom = str(trace.get("layer") or "")
        if not nom:
            continue
        for caractere in trace.get("chars") or ():
            origine = caractere[2]
            calques.setdefault((round(float(origine[0]), 1), round(float(origine[1]), 1)), nom)
    return calques


def _couleur_texte(valeur: object) -> tuple[float, float, float] | None:
    """Couleur sRGB entière d'un span PyMuPDF convertie en 0 à 1."""
    if not isinstance(valeur, int):
        return None
    return (((valeur >> 16) & 255) / 255.0, ((valeur >> 8) & 255) / 255.0, (valeur & 255) / 255.0)


def _textes_bruts(page: fitz.Page) -> list[dict[str, object]]:
    """Lignes de texte dans le repère de la page affichée (rotation de page appliquée)."""
    matrice = page.rotation_matrix
    brut: list[dict[str, object]] = []
    calques = _calques_des_textes(page)
    for bloc in page.get_text("dict")["blocks"]:
        if bloc.get("type") != 0:
            continue
        for ligne in bloc["lines"]:
            contenu = "".join(span["text"] for span in ligne["spans"]).strip()
            if not contenu:
                continue
            dx, dy = ligne.get("dir") or (1.0, 0.0)
            direction = (matrice.a * dx + matrice.c * dy, matrice.b * dx + matrice.d * dy)
            boite = fitz.Rect(ligne["bbox"]) * matrice
            # Origine et corps du premier texte visible : la boîte englobante d'un texte tourné
            # donnerait une hauteur égale à sa longueur et un point d'ancrage faux.
            visibles = [span for span in ligne["spans"] if str(span["text"]).strip()]
            premier = visibles[0]
            origine = fitz.Point(premier["origin"]) * matrice
            taille = max(float(span.get("size") or 0.0) for span in visibles)
            brut.append(
                {
                    "texte": contenu,
                    "bbox": (float(boite.x0), float(boite.y0), float(boite.x1), float(boite.y1)),
                    "dir": direction,
                    "origine": (float(origine.x), float(origine.y)),
                    "taille": taille,
                    "calque": calques.get((round(float(premier["origin"][0]), 1), round(float(premier["origin"][1]), 1)), ""),
                    "couleur": _couleur_texte(premier.get("color")),
                }
            )
    return brut


def _images(page: fitz.Page) -> tuple[int, float]:
    infos = page.get_image_info()
    aire = 0.0
    for info in infos:
        boite = info.get("bbox")
        if boite:
            aire += max(0.0, boite[2] - boite[0]) * max(0.0, boite[3] - boite[1])
    aire_page = float(page.rect.width * page.rect.height)
    return len(infos), (aire / aire_page if aire_page else 0.0)


def _pt(valeur: object, matrice: fitz.Matrix) -> tuple[float, float]:
    """Point du PDF converti dans le repère de la page affichée."""
    if isinstance(valeur, (tuple, list)):
        x, y = float(valeur[0]), float(valeur[1])
    else:
        x, y = float(valeur.x), float(valeur.y)  # type: ignore[attr-defined]
    return (
        matrice.a * x + matrice.c * y + matrice.e,
        matrice.b * x + matrice.d * y + matrice.f,
    )


def _traits_longs(
    dessins: list[dict[str, object]], matrice: fitz.Matrix, largeur: float, hauteur: float
) -> tuple[list[TraitLong], list[TraitLong]]:
    """Longs traits horizontaux (y, x0, x1) et verticaux (x, y0, y1) : bords possibles du cartouche."""
    horizontaux: set[tuple[float, float, float]] = set()
    verticaux: set[tuple[float, float, float]] = set()
    for trace in dessins:
        for item in trace.get("items") or []:  # type: ignore[attr-defined]
            if item[0] == "l":
                paires = [(item[1], item[2])]
            elif item[0] == "re":
                r = item[1]
                coins = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
                paires = list(zip(coins, coins[1:] + coins[:1], strict=True))
            else:
                continue
            for debut, fin in paires:
                x0, y0 = _pt(debut, matrice)
                x1, y1 = _pt(fin, matrice)
                if abs(y1 - y0) <= 0.5 and abs(x1 - x0) >= LONGUEUR_TRAIT_LONG * largeur:
                    horizontaux.add((round((y0 + y1) / 2.0, 1), round(min(x0, x1), 1), round(max(x0, x1), 1)))
                elif abs(x1 - x0) <= 0.5 and abs(y1 - y0) >= LONGUEUR_TRAIT_LONG * hauteur:
                    verticaux.add((round((x0 + x1) / 2.0, 1), round(min(y0, y1), 1), round(max(y0, y1), 1)))
    return sorted(horizontaux), sorted(verticaux)


def _geometrie(
    dessins: list[dict[str, object]],
    matrice: fitz.Matrix,
    largeur: float,
    hauteur: float,
    zone: Zone | None,
) -> tuple[list[Segment], list[Polyligne], int, int]:
    """Traits et courbes tracés, plus le décompte des formes remplies et des traits trop courts."""
    vus: set[_CleSegment] = set()
    segments: list[Segment] = []
    polylignes: list[Polyligne] = []
    compteurs = _Compteurs()
    remplissages = 0
    motifs: dict[str, tuple[float, ...]] = {}
    for trace in dessins:
        couleur = _couleur(trace.get("color"))
        couche = "GEO"
        # Calque, épaisseur et pointillés du PDF : repris dans le DXF, sans effet sur la géométrie.
        attributs = _attributs(trace, couleur is not None, motifs)
        if couleur is None:
            # Forme remplie sans contour : son contour est repris sur le calque REMPLI.
            if not _remplissage_visible(trace):
                continue
            couleur = _couleur(trace.get("fill"))
            if couleur is None:
                continue
            couche = "REMPLI"
            zone_forme = trace.get("rect")
            if zone_forme is not None:
                boite = fitz.Rect(zone_forme) * matrice
                if dans_zone((boite.x0, boite.y0, boite.x1, boite.y1), zone):
                    couche = "CARTOUCHE"
            if couche == "REMPLI":
                remplissages += 1
        for item in trace.get("items") or []:  # type: ignore[attr-defined]
            operation = item[0]
            if operation == "l":
                _ajouter_segment(
                    segments, vus, item[1], item[2], couleur, largeur, hauteur, compteurs, couche, matrice, zone, attributs
                )
            elif operation == "re":
                rectangle = item[1]
                coins = [
                    (rectangle.x0, rectangle.y0),
                    (rectangle.x1, rectangle.y0),
                    (rectangle.x1, rectangle.y1),
                    (rectangle.x0, rectangle.y1),
                ]
                for debut, fin in zip(coins, coins[1:] + coins[:1], strict=True):
                    _ajouter_segment(
                        segments, vus, debut, fin, couleur, largeur, hauteur, compteurs, couche, matrice, zone, attributs
                    )
            elif operation == "c":
                points = _aplatir_bezier(
                    _pt(item[1], matrice), _pt(item[2], matrice), _pt(item[3], matrice), _pt(item[4], matrice)
                )
                centre = _centre(points)
                en_zone = dans_zone((centre[0], centre[1], centre[0], centre[1]), zone)
                if _longueur(points) >= LONGUEUR_TRAIT_MIN_PT:
                    polylignes.append(Polyligne(tuple(points), *couleur, "CARTOUCHE" if en_zone else couche, attributs))
                elif not en_zone:
                    compteurs.traits_courts += 1
            elif operation == "qu":
                quad = item[1]
                coins = [
                    (quad.ul.x, quad.ul.y),
                    (quad.ur.x, quad.ur.y),
                    (quad.lr.x, quad.lr.y),
                    (quad.ll.x, quad.ll.y),
                ]
                for debut, fin in zip(coins, coins[1:] + coins[:1], strict=True):
                    _ajouter_segment(
                        segments, vus, debut, fin, couleur, largeur, hauteur, compteurs, couche, matrice, zone, attributs
                    )
    return segments, polylignes, remplissages, compteurs.traits_courts


_CleSegment = tuple[
    str, tuple[float, float], tuple[float, float], tuple[float, float, float], Attributs
]

_NOMBRE = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def _attributs(trace: dict[str, object], est_trait: bool, motifs: dict[str, tuple[float, ...]]) -> Attributs:
    """Calque, épaisseur et pointillés d'un tracé PDF. Un contour de forme remplie n'a ni épaisseur ni motif."""
    calque = str(trace.get("layer") or "").strip()
    if not est_trait:
        return Attributs(calque) if calque else _SANS_ATTRIBUT
    try:
        epaisseur = max(0.0, float(trace.get("width") or 0.0))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        epaisseur = 0.0
    return Attributs(calque, round(epaisseur, 3), _motif(trace.get("dashes"), motifs))


def _motif(valeur: object, memoire: dict[str, tuple[float, ...]]) -> tuple[float, ...]:
    """Motif de pointillés « [ trait blanc ... ] phase » du PDF : alternance trait et blanc en points."""
    if not valeur:
        return ()
    texte = str(valeur)
    if texte in memoire:
        return memoire[texte]
    debut, fin = texte.find("["), texte.find("]")
    brut = [float(nombre) for nombre in _NOMBRE.findall(texte[debut + 1 : fin])] if 0 <= debut < fin else []
    motif = tuple(round(v, 3) for v in brut) if brut and all(v >= 0 for v in brut) and sum(brut) > 0 else ()
    if len(motif) % 2:
        motif = motif * 2
    memoire[texte] = motif
    return motif


def _remplissage_visible(trace: dict[str, object]) -> bool:
    """Forme remplie sans contour et hors fond blanc : son contour est exporté."""
    fond = trace.get("fill")
    if fond is None:
        return False
    return not (isinstance(fond, (tuple, list)) and len(fond) >= 3 and all(float(v) >= 0.999 for v in fond[:3]))


def _ajouter_segment(
    segments: list[Segment],
    vus: set[_CleSegment],
    debut: object,
    fin: object,
    couleur: tuple[float, float, float],
    largeur: float,
    hauteur: float,
    compteurs: _Compteurs,
    couche: str,
    matrice: fitz.Matrix,
    zone: Zone | None,
    attributs: Attributs,
) -> None:
    x0, y0 = _pt(debut, matrice)
    x1, y1 = _pt(fin, matrice)
    if _est_cadre(x0, y0, x1, y1, largeur, hauteur):
        return
    milieu = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    en_zone = dans_zone((milieu[0], milieu[1], milieu[0], milieu[1]), zone)
    if math.hypot(x1 - x0, y1 - y0) < LONGUEUR_TRAIT_MIN_PT:
        if not en_zone:
            compteurs.traits_courts += 1
        return
    couche_finale = "CARTOUCHE" if en_zone else couche
    extremites = _cle_segment(x0, y0, x1, y1)
    # Deux traits superposés ne sont fusionnés que s'ils sont identiques sur tous leurs attributs.
    cle = (couche_finale, extremites[0], extremites[1], couleur, attributs)
    if cle in vus:
        return
    vus.add(cle)
    segments.append(Segment(x0, y0, x1, y1, *couleur, couche_finale, attributs))


def _centre(points: list[tuple[float, float]]) -> tuple[float, float]:
    return (sum(x for x, _y in points) / len(points), sum(y for _x, y in points) / len(points))


def _longueur(points: list[tuple[float, float]]) -> float:
    return sum(math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(points, points[1:]))


def _textes_dessin(textes: list[dict[str, object]], zone: Zone | None) -> list[Texte]:
    dessin: list[Texte] = []
    for texte in textes:
        boite = texte["bbox"]  # type: ignore[assignment]
        contenu = str(texte["texte"])
        dx, dy = texte["dir"]  # type: ignore[misc]
        rotation = math.degrees(math.atan2(-float(dy), float(dx)))
        x_origine, y_origine = texte["origine"]  # type: ignore[misc]
        couche = "CARTOUCHE" if dans_zone(boite, zone) else _couche_texte(contenu)  # type: ignore[arg-type]
        dessin.append(
            Texte(
                contenu=contenu,
                x=float(x_origine),
                y=float(y_origine),
                hauteur=max(1.0, float(texte["taille"])),  # type: ignore[arg-type]
                rotation=rotation,
                couche=couche,
                cx=(boite[0] + boite[2]) / 2.0,  # type: ignore[index]
                cy=(boite[1] + boite[3]) / 2.0,  # type: ignore[index]
                calque_pdf=str(texte.get("calque") or ""),
                couleur=texte.get("couleur"),  # type: ignore[arg-type]
            )
        )
    return dessin


def _couche_texte(contenu: str) -> str:
    propre = contenu.strip()
    if _NIVEAU.match(propre) or propre in {"TN", "TN = TAT"}:
        return "NIVEAU"
    if _COTE.match(_normaliser_nombre(propre)):
        return "COTE"
    return "TEXTE"


def _normaliser_nombre(contenu: str) -> str:
    return contenu.replace("\u202f", "").replace("\u00a0", "").replace(" ", "").strip()


def _couleur(valeur: object) -> tuple[float, float, float] | None:
    if not isinstance(valeur, (tuple, list)) or not valeur:
        return None
    if len(valeur) == 1:
        gris = float(valeur[0])
        return (gris, gris, gris)
    return (float(valeur[0]), float(valeur[1]), float(valeur[2]))


def _cle_segment(x0: float, y0: float, x1: float, y1: float) -> tuple[tuple[float, float], tuple[float, float]]:
    a = (round(x0, 1), round(y0, 1))
    b = (round(x1, 1), round(y1, 1))
    return (a, b) if a <= b else (b, a)


def _est_cadre(x0: float, y0: float, x1: float, y1: float, largeur: float, hauteur: float) -> bool:
    """Trait long qui longe le bord de page : cadre de la feuille, non exporté."""
    if math.hypot(x1 - x0, y1 - y0) < 0.35 * min(largeur, hauteur):
        return False
    marge = max(float(MARGE_CADRE_MIN_PT), MARGE_CADRE_RELATIVE * max(largeur, hauteur))

    def au_bord(x: float, y: float) -> bool:
        return x < marge or y < marge or x > largeur - marge or y > hauteur - marge

    return au_bord(x0, y0) and au_bord(x1, y1)


def _aplatir_bezier(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
    pas: int = 8,
) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for index in range(pas + 1):
        t = index / pas
        u = 1.0 - t
        x = u**3 * a[0] + 3 * u**2 * t * b[0] + 3 * u * t**2 * c[0] + t**3 * d[0]
        y = u**3 * a[1] + 3 * u**2 * t * b[1] + 3 * u * t**2 * c[1] + t**3 * d[1]
        points.append((x, y))
    return points


def vers_mm(x_pt: float, y_pt: float, hauteur_pt: float, echelle: int) -> tuple[float, float]:
    return x_pt * PT_VERS_MM * echelle, (hauteur_pt - y_pt) * PT_VERS_MM * echelle


def slug(texte: str) -> str:
    decompose = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii")
    propre = re.sub(r"[^A-Za-z0-9]+", "-", decompose).strip("-").lower()
    return propre or "planche"


def nom_dxf(planche: Planche, sans_echelle: bool | None = None) -> str:
    """Nom de fichier DXF : numéro de planche et titre, ou nom du PDF et numéro de page.

    Un export sans échelle porte le suffixe _SANS-ECHELLE, pour que le fichier ne se confonde pas
    avec un DXF à l'échelle.
    """
    suffixe = "_SANS-ECHELLE" if (planche.sans_echelle if sans_echelle is None else sans_echelle) else ""
    if planche.identifiant:
        base = re.sub(r"[^A-Za-z0-9._-]+", "-", planche.identifiant).strip("-") or f"page-{planche.page}"
    else:
        base = f"{slug(Path(planche.fichier).stem)}_p{planche.page:02d}"
    if planche.titre:
        return f"{base}_{slug(planche.titre)}{suffixe}.dxf"
    return f"{base}{suffixe}.dxf"
