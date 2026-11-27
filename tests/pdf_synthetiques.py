# =====================================================
# Fichier : pdf_synthetiques.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 2.1.0
# Modifications :
# - 2026-11-27 : Calques PDF nommés, épaisseurs, pointillés, traits superposés et couleur de texte - CB
# - 2026-11-27 : Planches PDF synthétiques pour tester sans fichier client - CB
# - 2026-11-27 : Gabarits variés : cartouche en bandeau ou panneau latéral, valeur sous ou à droite
#   du libellé, formats A1/A3, page tournée, page sans texte, unités des cotes - CB
# =====================================================

"""Planches synthétiques : le gabarit du cartouche et le format varient, le moteur ne doit pas en dépendre."""

from __future__ import annotations

from pathlib import Path

import pymupdf as fitz

A3_LARGEUR_PT = 1190.55
A3_HAUTEUR_PT = 841.89
A1_LARGEUR_PT = 2383.94
A1_HAUTEUR_PT = 1683.78
MM_PAR_PT = 25.4 / 72.0
# 10 m au 1:100 : 10 000 mm / (25,4 / 72 * 100) points.
DIX_METRES_PT = 10000.0 / (MM_PAR_PT * 100.0)
LONGUEUR_FILTRE_MM = 5000.0


def longueur_pt(metres: float, echelle: int) -> float:
    """Longueur sur le papier (pt) d'une longueur réelle en mètres à l'échelle donnée."""
    return metres * 1000.0 / (MM_PAR_PT * echelle)


class _Page:
    """Dessine en coordonnées d'affichage, quelle que soit la rotation de la page."""

    def __init__(self, document: fitz.Document, largeur: float, hauteur: float, rotation: int) -> None:
        self.rotation = rotation
        if rotation in (90, 270):
            self.page = document.new_page(width=hauteur, height=largeur)
        else:
            self.page = document.new_page(width=largeur, height=hauteur)
        self.page.set_rotation(rotation)
        self.inverse = ~self.page.rotation_matrix

    def point(self, x: float, y: float) -> fitz.Point:
        return fitz.Point(x, y) * self.inverse

    def ligne(
        self,
        debut: tuple[float, float],
        fin: tuple[float, float],
        largeur: float = 0.5,
        couleur: tuple[float, float, float] = (0, 0, 0),
        pointilles: str | None = None,
        calque: int = 0,
    ) -> None:
        self.page.draw_line(
            self.point(*debut), self.point(*fin), color=couleur, width=largeur, dashes=pointilles, oc=calque
        )

    def texte(
        self,
        position: tuple[float, float],
        contenu: str,
        taille: float = 8.0,
        angle: int = 0,
        couleur: tuple[float, float, float] = (0, 0, 0),
        calque: int = 0,
    ) -> None:
        self.page.insert_text(
            self.point(*position),
            contenu,
            fontsize=taille,
            rotate=(angle + self.rotation) % 360,
            color=couleur,
            oc=calque,
        )

    def rectangle(self, x0: float, y0: float, x1: float, y1: float, remplissage: tuple[float, float, float]) -> None:
        a, b = self.point(x0, y0), self.point(x1, y1)
        self.page.draw_rect(fitz.Rect(a, b), color=None, fill=remplissage)


def ajouter_planche(
    document: fitz.Document,
    *,
    numero: str | None = "EDL.02",
    titre: str = "Plan masse",
    echelle: str | None = "1:100",
    echelle_reelle: int = 100,
    libelle_echelle: str = "Echelle :",
    cote: str | None = "1000",
    longueur: float | None = None,
    remplissage: bool = False,
    tracer: bool = True,
    textes: bool = True,
    disposition: str = "bandeau",
    valeur: str = "dessous",
    format_page: tuple[float, float] = (A3_LARGEUR_PT, A3_HAUTEUR_PT),
    rotation: int = 0,
    identifiant: str | None = None,
    calques: bool = False,
    attributs: bool = False,
) -> fitz.Page:
    """Ajoute une page : cartouche, un trait de 10 m (échelle réelle) et sa cote.

    - disposition : « bandeau » (en bas, pleine largeur), « lateral » (panneau à droite) ou « aucune ».
    - valeur : « dessous » ou « droite » du libellé.
    - cote : texte de la cote posée au-dessus du trait (« 1000 » = 1000 cm = 10 m).
    - textes=False : page sans aucun texte (cas d'un export au texte vectorisé).
    - calques=True : calques PDF nommés « Annexes » (petits traits), « Murs » (trait de 10 m) et
      « Cotations » (texte de la cote) ; le cartouche reste sans calque.
    - attributs=True : trait épais de 2 pt (rouge), trait pointillé « [6 3] 0 » et deux traits superposés
      identiques sauf la couleur, plus un doublon strict.
    """
    if identifiant is not None:
        numero = identifiant or None
    largeur, hauteur = format_page
    canevas = _Page(document, largeur, hauteur, rotation)
    annexes = murs = cotations = 0
    if calques:
        annexes, murs, cotations = (document.add_ocg(nom) for nom in ("Annexes", "Murs", "Cotations"))
    if textes:
        _cartouche(canevas, largeur, hauteur, numero, titre, echelle, libelle_echelle, disposition, valeur)
    if tracer:
        # Quarante petits traits de remplissage : une vraie planche a bien plus que 30 tracés.
        for rang in range(40):
            canevas.ligne((500 + rang * 12, 600), (500 + rang * 12, 640), calque=annexes)
        metres = 10.0 if longueur is None else longueur
        taille = longueur_pt(metres, echelle_reelle)
        canevas.ligne((200, 300), (200 + taille, 300), calque=murs)
        if attributs:
            canevas.ligne((200, 330), (260, 330), largeur=2.0, couleur=(1, 0, 0), calque=murs)
            canevas.ligne((200, 350), (260, 350), pointilles="[6 3] 0", calque=murs)
            # Superposés : même géométrie et même calque, couleur différente ; le troisième est un doublon strict.
            canevas.ligne((200, 370), (260, 370), calque=murs)
            canevas.ligne((200, 370), (260, 370), couleur=(0, 0, 1), calque=murs)
            canevas.ligne((200, 370), (260, 370), calque=murs)
    if cote and textes:
        canevas.texte((300, 290), cote, couleur=(0, 0.5, 0) if attributs else (0, 0, 0), calque=cotations)
    if remplissage:
        canevas.rectangle(100, 100, 200, 150, (0, 0, 0))
        canevas.rectangle(400, 100, 500, 150, (1, 1, 1))
    return canevas.page


def _cartouche(
    canevas: _Page,
    largeur: float,
    hauteur: float,
    numero: str | None,
    titre: str,
    echelle: str | None,
    libelle_echelle: str,
    disposition: str,
    valeur: str,
) -> None:
    champs: list[tuple[str, str]] = []
    if numero:
        champs.append(("N° de plan :", numero))
    champs.append(("Titre :", titre))
    if echelle:
        champs.append((libelle_echelle, echelle))
    champs.append(("Date :", "27/11/2026"))
    if disposition == "bandeau":
        canevas.ligne((0, hauteur - 90), (largeur, hauteur - 90), 1.0)
        for rang, (libelle, contenu) in enumerate(champs):
            _champ(canevas, 80 + rang * 260, hauteur - 70, libelle, contenu, valeur)
    elif disposition == "lateral":
        canevas.ligne((largeur - 170, 0), (largeur - 170, hauteur), 1.0)
        for rang, (libelle, contenu) in enumerate(champs):
            _champ(canevas, largeur - 160, 80 + rang * 90, libelle, contenu, valeur)


def _champ(canevas: _Page, x: float, y: float, libelle: str, contenu: str, valeur: str) -> None:
    canevas.texte((x, y), libelle)
    if valeur == "droite":
        canevas.texte((x + 50, y), contenu)
    else:
        canevas.texte((x, y + 14), contenu)


def creer_pdf(chemin: Path, **options: object) -> Path:
    """PDF d'une page synthétique."""
    document = fitz.open()
    ajouter_planche(document, **options)  # type: ignore[arg-type]
    document.save(chemin)
    document.close()
    return chemin

