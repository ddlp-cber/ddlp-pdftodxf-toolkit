# =====================================================
# Fichier : cartouche.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.1.0
# Modifications :
# - 2026-11-27 : Regroupement des libellés alignés (cartouche aux champs espacés) - CB
# - 2026-11-27 : Lecture générique du cartouche (zone, titre, identifiant) et de l'échelle - CB
# =====================================================

"""Lecture générique du cartouche d'une planche et de son échelle.

Rien ici ne dépend d'un cabinet d'architectes : le cartouche est repéré par ses
libellés (échelle, titre, n° de plan, date...) et délimité par les grands traits
qui l'entourent. Dans le doute, la fonction le dit (zone non délimitée, échelle
ambiguë) au lieu de deviner.

Toutes les coordonnées sont dans le repère de la page affichée (origine en haut
à gauche, Y vers le bas).
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

Zone = tuple[float, float, float, float]
LigneTexte = dict[str, object]
TraitLong = tuple[float, float, float]

# Rapports d'échelle admis pour une planche de bâtiment. Tout le reste (1:1000, 1:2000...)
# est une échelle de carte ou de situation ; une valeur décimale n'est jamais une échelle.
ECHELLES_ADMISES = (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500)

# Part de la page en dessous de laquelle un trait est considéré comme « long » (bord de cartouche).
LONGUEUR_TRAIT_LONG = 0.4
# Écart maximal entre les libellés et le premier trait de bord, en part de la dimension de page.
DISTANCE_BORD_MAX = 0.08
# Écart maximal entre deux traits successifs du même bord de cartouche.
ECART_BORDS_MAX = 0.025
# Épaisseur maximale d'un cartouche, en part de la dimension de page.
EPAISSEUR_MAX = 0.35
# Un cartouche ne dépasse pas cette part de la page.
SURFACE_MAX = 0.45
# Écart maximal entre deux libellés alignés (même ligne ou même colonne), en part de la page.
ALIGNEMENT_MAX = 0.4
# Distance maximale entre un libellé et sa valeur, en part de la plus grande dimension de page.
DISTANCE_VALEUR_MAX = 0.04

_FAMILLES: dict[str, set[str]] = {
    "echelle": {"echelle", "ech", "echelles"},
    "titre": {"titre", "titredeplan", "titreduplan", "intitule"},
    "plan": {
        "ndeplan", "nodeplan", "numerodeplan", "nplan", "numeroduplan", "ndeplanche", "nodeplanche",
        "planchen", "planche", "nrdeplan", "plann", "noplan",
    },
    "projet": {"ndeprojet", "nduprojet", "nrduprojet", "nrdeprojet", "numeroduprojet", "nodeprojet", "noduprojet"},
    "date": {"date", "datedeplan"},
    "objet": {"objet"},
    "maitre_ouvrage": {"maitredouvrage", "maitredelouvrage", "maitreduvrage", "moa"},
    "architecte": {"architecte", "architectes"},
    "phase": {"phasedeprojet", "phaseduprojet", "phase"},
    "adresse": {"adresseduprojet", "adressedeprojet"},
    "signatures": {"signatures", "signature"},
    "modifications": {"modifications", "modification", "indice", "indices", "revision", "revisions"},
    "administration": {"administration"},
    "references": {"referencescadastrales"},
    "telephone": {"telephone", "tel"},
    "dessine": {"dessine", "dessinepar", "dessinateur"},
    "format": {"format"},
}
_FAMILLE_DE: dict[str, str] = {libelle: famille for famille, libelles in _FAMILLES.items() for libelle in libelles}

_JETON_ECHELLE = re.compile(r"(?<![\d.,])1\s*([:/])\s*(\d[\d.,]*)")
_DATE = re.compile(r"^\d{1,2}[./-]\d{1,2}[./-]\d{2,4}$")
_IDENTIFIANT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._\-/]{0,23}$")


@dataclass(frozen=True)
class Cartouche:
    """Résultat de la lecture du cartouche. Zone vide : aucun cartouche repéré."""

    zone: Zone | None = None
    familles: tuple[str, ...] = ()
    delimite: bool = False
    titre: str | None = None
    identifiant: str | None = None


@dataclass(frozen=True)
class ResultatEchelle:
    """Échelle lue. valeur vide : motif vaut « absente » ou « ambigue »."""

    valeur: int | None
    source: str
    lues: tuple[str, ...]
    motif: str


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, sans espaces ni ponctuation : « EC HELLE » devient « echelle »."""
    sans_accent = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]", "", sans_accent)


def famille(texte: str) -> str | None:
    """Famille de libellé de cartouche (echelle, titre, date...) ou None."""
    return _FAMILLE_DE.get(normaliser(texte))


def lire_cartouche(
    textes: list[LigneTexte],
    traits_horizontaux: list[TraitLong],
    traits_verticaux: list[TraitLong],
    largeur: float,
    hauteur: float,
) -> Cartouche:
    """Repère le cartouche par ses libellés, le délimite par ses traits et lit titre et identifiant."""
    libelles = [(famille(str(t["texte"])), t) for t in textes]
    libelles = [(nom, t) for nom, t in libelles if nom]
    if len({nom for nom, _t in libelles}) < 3:
        return Cartouche()
    groupe = _meilleur_groupe(libelles, largeur, hauteur)
    familles = tuple(sorted({nom for nom, _t in groupe}))
    if len(familles) < 3:
        return Cartouche()
    boites = [_boite(t) for _nom, t in groupe]
    zone, delimite = _zone(boites, traits_horizontaux, traits_verticaux, largeur, hauteur)
    dmax = DISTANCE_VALEUR_MAX * max(largeur, hauteur)
    titre = _valeur_associee(groupe, "titre", textes, dmax, accepter=_titre_valide)
    identifiant = _valeur_associee(groupe, "plan", textes, dmax, accepter=_identifiant_valide)
    return Cartouche(zone=zone, familles=familles, delimite=delimite, titre=titre, identifiant=identifiant)


def dans_zone(boite: tuple[float, float, float, float], zone: Zone | None) -> bool:
    """Le centre de la boîte est dans la zone du cartouche."""
    if zone is None:
        return False
    cx = (boite[0] + boite[2]) / 2.0
    cy = (boite[1] + boite[3]) / 2.0
    return zone[0] <= cx <= zone[2] and zone[1] <= cy <= zone[3]


def lire_echelle(textes: list[LigneTexte], largeur: float, hauteur: float) -> ResultatEchelle:
    """Échelle de la planche, lue près du libellé « échelle » ou, à défaut, seule dans le dessin.

    Une échelle n'est retenue que si elle est dans ECHELLES_ADMISES, sans décimale, et si aucune
    autre échelle admise ne figure sur la page. Sinon la page n'a pas d'échelle certaine.
    """
    jetons: list[tuple[int, str, str, bool, int | None]] = []
    for index, texte in enumerate(textes):
        for trouve in _JETON_ECHELLE.finditer(str(texte["texte"])):
            chiffres = trouve.group(2).rstrip(",.")
            separateur = trouve.group(1)
            brut = f"1{separateur}{trouve.group(2).rstrip(',.')}"
            valeur = int(chiffres) if chiffres.isdigit() else None
            admis = valeur in ECHELLES_ADMISES if valeur is not None else False
            jetons.append((index, separateur, brut, admis, valeur))
    lues = tuple(dict.fromkeys(brut for _i, _s, brut, _a, _v in jetons))[:6]
    valides = [(i, s, v) for i, s, _b, admis, v in jetons if admis and v is not None]
    dmax = DISTANCE_VALEUR_MAX * max(largeur, hauteur)
    etiquettes = [
        index
        for index, texte in enumerate(textes)
        if famille(str(texte["texte"])) == "echelle"
        or (normaliser(str(texte["texte"])).startswith("echelle") and any(j[0] == index for j in jetons))
    ]
    proches = {
        v
        for i, _s, v in valides
        if any(_distance(_boite(textes[i]), _boite(textes[e])) <= dmax for e in etiquettes)
    }
    if len(proches) > 1:
        return ResultatEchelle(None, "", lues, "ambigue")
    if proches:
        retenue = next(iter(proches))
        source = "libellé"
    else:
        # Sans libellé exploitable, seule une échelle écrite avec « : » et unique est acceptée.
        deux_points = {v for _i, s, v in valides if s == ":"}
        if len(deux_points) > 1:
            return ResultatEchelle(None, "", lues, "ambigue")
        if not deux_points:
            return ResultatEchelle(None, "", lues, "absente")
        retenue = next(iter(deux_points))
        source = "dessin"
    if any(v != retenue for _i, _s, v in valides):
        return ResultatEchelle(None, "", lues, "ambigue")
    return ResultatEchelle(retenue, source, lues, "ok")


def _boite(texte: LigneTexte) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = texte["bbox"]  # type: ignore[misc]
    return float(x0), float(y0), float(x1), float(y1)


def _distance(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ecart_x = max(a[0] - b[2], b[0] - a[2], 0.0)
    ecart_y = max(a[1] - b[3], b[1] - a[3], 0.0)
    return (ecart_x**2 + ecart_y**2) ** 0.5


def _meilleur_groupe(
    libelles: list[tuple[str | None, LigneTexte]], largeur: float, hauteur: float
) -> list[tuple[str, LigneTexte]]:
    """Regroupe les libellés voisins et garde le groupe qui a le plus de familles différentes."""
    elements = [(str(nom), texte) for nom, texte in libelles]
    seuil = 0.12 * max(largeur, hauteur)
    parent = list(range(len(elements)))

    def racine(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(elements)):
        for j in range(i + 1, len(elements)):
            a, b = _boite(elements[i][1]), _boite(elements[j][1])
            if _distance(a, b) <= seuil or _alignes(a, b, largeur, hauteur):
                parent[racine(i)] = racine(j)
    groupes: dict[int, list[tuple[str, LigneTexte]]] = {}
    for index, element in enumerate(elements):
        groupes.setdefault(racine(index), []).append(element)
    return max(groupes.values(), key=lambda g: (len({nom for nom, _t in g}), len(g)))


def _alignes(
    a: tuple[float, float, float, float], b: tuple[float, float, float, float], largeur: float, hauteur: float
) -> bool:
    """Deux libellés sur la même ligne (ou la même colonne) d'un cartouche aux champs espacés."""
    meme_ligne = abs(a[3] - b[3]) <= 3.0 and _distance(a, b) <= ALIGNEMENT_MAX * largeur
    meme_colonne = abs(a[0] - b[0]) <= 3.0 and _distance(a, b) <= ALIGNEMENT_MAX * hauteur
    return meme_ligne or meme_colonne


def _union(boites: list[tuple[float, float, float, float]]) -> tuple[float, float, float, float]:
    return (
        min(b[0] for b in boites),
        min(b[1] for b in boites),
        max(b[2] for b in boites),
        max(b[3] for b in boites),
    )


def _zone(
    boites: list[tuple[float, float, float, float]],
    traits_h: list[TraitLong],
    traits_v: list[TraitLong],
    largeur: float,
    hauteur: float,
) -> tuple[Zone | None, bool]:
    """Bande du cartouche collée à un bord de page, bordée par de longs traits si possible."""
    union = _union(boites)
    distances = {
        "bas": hauteur - union[3],
        "haut": union[1],
        "gauche": union[0],
        "droite": largeur - union[2],
    }
    candidates: list[tuple[bool, float, Zone]] = []
    for cote, distance in sorted(distances.items(), key=lambda element: element[1]):
        perpendiculaire = hauteur if cote in ("bas", "haut") else largeur
        if distance > 0.15 * perpendiculaire:
            continue
        zone, delimite = _zone_pour(cote, union, traits_h, traits_v, largeur, hauteur)
        if zone is None:
            continue
        surface = (zone[2] - zone[0]) * (zone[3] - zone[1])
        if surface > SURFACE_MAX * largeur * hauteur:
            continue
        contenus = sum(1 for boite in boites if dans_zone(boite, zone))
        if contenus < 0.8 * len(boites):
            continue
        candidates.append((delimite, surface, zone))
    if not candidates:
        return None, False
    meilleur = sorted(candidates, key=lambda c: (not c[0], c[1]))[0]
    return meilleur[2], meilleur[0]


def _zone_pour(
    cote: str,
    union: tuple[float, float, float, float],
    traits_h: list[TraitLong],
    traits_v: list[TraitLong],
    largeur: float,
    hauteur: float,
) -> tuple[Zone | None, bool]:
    horizontal = cote in ("bas", "haut")
    traits = traits_h if horizontal else traits_v
    dimension = hauteur if horizontal else largeur
    ecart_max = ECART_BORDS_MAX * dimension
    depart_max = DISTANCE_BORD_MAX * dimension
    epaisseur_max = EPAISSEUR_MAX * dimension
    if cote == "bas":
        bord = union[1]
        candidats = sorted((t for t in traits if bord - epaisseur_max <= t[0] <= bord + 2), key=lambda t: -t[0])
        proche = lambda t: bord - t[0] <= depart_max  # noqa: E731
    elif cote == "haut":
        bord = union[3]
        candidats = sorted((t for t in traits if bord - 2 <= t[0] <= bord + epaisseur_max), key=lambda t: t[0])
        proche = lambda t: t[0] - bord <= depart_max  # noqa: E731
    elif cote == "droite":
        bord = union[0]
        candidats = sorted((t for t in traits if bord - epaisseur_max <= t[0] <= bord + 2), key=lambda t: -t[0])
        proche = lambda t: bord - t[0] <= depart_max  # noqa: E731
    else:
        bord = union[2]
        candidats = sorted((t for t in traits if bord - 2 <= t[0] <= bord + epaisseur_max), key=lambda t: t[0])
        proche = lambda t: t[0] - bord <= depart_max  # noqa: E731
    chaine: list[TraitLong] = []
    if candidats and proche(candidats[0]):
        chaine = [candidats[0]]
        for trait in candidats[1:]:
            if abs(trait[0] - chaine[-1][0]) <= ecart_max:
                chaine.append(trait)
            else:
                break
    pad = 0.02 * max(largeur, hauteur)
    if chaine:
        interieur = chaine[-1][0]
        debut = min(min(t[1] for t in chaine), union[0] if horizontal else union[1]) - 2
        fin = max(max(t[2] for t in chaine), union[2] if horizontal else union[3]) + 2
        delimite = True
    else:
        if cote == "bas":
            interieur = union[1] - pad
        elif cote == "haut":
            interieur = union[3] + pad
        elif cote == "droite":
            interieur = union[0] - pad
        else:
            interieur = union[2] + pad
        debut = (union[0] if horizontal else union[1]) - pad
        fin = (union[2] if horizontal else union[3]) + pad
        delimite = False
    debut = max(debut, 0.0)
    if horizontal:
        fin = min(fin, largeur)
        if cote == "bas":
            return (debut, interieur - 0.5, fin, hauteur), delimite
        return (debut, 0.0, fin, interieur + 0.5), delimite
    fin = min(fin, hauteur)
    if cote == "droite":
        return (interieur - 0.5, debut, largeur, fin), delimite
    return (0.0, debut, interieur + 0.5, fin), delimite


def _titre_valide(texte: str) -> bool:
    if _DATE.match(texte.strip()) or _JETON_ECHELLE.search(texte):
        return False
    return len(texte.strip()) >= 2


def _identifiant_valide(texte: str) -> bool:
    propre = texte.strip()
    return bool(_IDENTIFIANT.match(propre)) and not _DATE.match(propre) and not _JETON_ECHELLE.search(propre)


def _valeur_associee(
    groupe: list[tuple[str, LigneTexte]],
    nom: str,
    textes: list[LigneTexte],
    dmax: float,
    accepter: object,
) -> str | None:
    """Texte placé sous le libellé (même colonne) ou, à défaut, à sa droite sur la même ligne."""
    meilleur: tuple[int, float, str] | None = None
    for etiquette_nom, etiquette in groupe:
        if etiquette_nom != nom:
            continue
        ex0, ey0, ex1, ey1 = _boite(etiquette)
        largeur_etiquette = max(ex1 - ex0, 1.0)
        for texte in textes:
            if texte is etiquette:
                continue
            contenu = str(texte["texte"])
            if famille(contenu) or not accepter(contenu):  # type: ignore[operator]
                continue
            x0, y0, x1, y1 = _boite(texte)
            recouvrement = min(ex1, x1) - max(ex0, x0)
            meme_colonne = abs(x0 - ex0) <= 6.0 or recouvrement >= 0.5 * min(largeur_etiquette, max(x1 - x0, 1.0))
            if y0 >= ey1 - 2.0 and meme_colonne and y0 - ey1 <= dmax:
                candidat = (0, y0 - ey1, contenu.strip())
            elif abs((y0 + y1) / 2.0 - (ey0 + ey1) / 2.0) <= max(ey1 - ey0, y1 - y0) and x0 >= ex1 - 2.0 and x0 - ex1 <= dmax:
                candidat = (1, x0 - ex1, contenu.strip())
            else:
                continue
            if meilleur is None or candidat[:2] < meilleur[:2]:
                meilleur = candidat
    return meilleur[2] if meilleur else None
