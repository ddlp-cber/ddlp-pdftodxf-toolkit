# =====================================================
# Fichier : test_synthetique.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 2.1.0
# Modifications :
# - 2026-11-27 : Calques du PDF, épaisseurs, pointillés, couleurs et traits superposés - CB
# - 2026-11-27 : Contrôles du moteur sur PDF synthétiques (format, verdict d'échelle, textes tournés) - CB
# - 2026-11-27 : Page exportable sans échelle (éligibilité, échelle papier, avertissement, nom du fichier) - CB
# - 2026-11-27 : Gabarits variés (bandeau, panneau latéral, page tournée, A1), échelles refusées,
#   unités des cotes, page sans texte, calque CARTOUCHE - CB
# =====================================================

"""Contrôles du moteur sans PDF client : le gabarit de la planche ne doit pas changer le résultat."""

from pathlib import Path

import ezdxf
from ezdxf.colors import int2rgb
import pymupdf as fitz
import pytest

from ddlp_pdftodxf.export_dxf import ecrire_dxf, nom_calque, poids_trait
from ddlp_pdftodxf.planches import (
    _textes_bruts,
    _textes_dessin,
    analyser,
    auditer_pdf,
    charger_dessin,
    evaluer_verification,
    format_papier,
    verifier_cotes,
)
from pdf_synthetiques import (
    A1_HAUTEUR_PT,
    A1_LARGEUR_PT,
    A3_HAUTEUR_PT,
    A3_LARGEUR_PT,
    LONGUEUR_FILTRE_MM,
    ajouter_planche,
    creer_pdf,
    longueur_pt,
)


def _grands_traits(document: ezdxf.document.Drawing) -> list[ezdxf.entities.Line]:
    return [
        ligne
        for ligne in document.modelspace().query("LINE")
        if ligne.dxf.layer == "GEO" and ligne.dxf.start.distance(ligne.dxf.end) > LONGUEUR_FILTRE_MM
    ]


def test_format_papier() -> None:
    assert format_papier(A3_LARGEUR_PT, A3_HAUTEUR_PT) == "A3"
    assert format_papier(A3_HAUTEUR_PT, A3_LARGEUR_PT) == "A3"
    assert format_papier(595.28, 841.89) == "A4"
    assert format_papier(700.0, 900.0) == ""


@pytest.mark.parametrize("disposition", ["bandeau", "lateral"])
@pytest.mark.parametrize("valeur", ["dessous", "droite"])
@pytest.mark.parametrize("rotation", [0, 90, 270])
def test_gabarits_de_cartouche_et_rotation(tmp_path: Path, disposition: str, valeur: str, rotation: int) -> None:
    chemin = creer_pdf(tmp_path / "g.pdf", disposition=disposition, valeur=valeur, rotation=rotation)
    planche = auditer_pdf(chemin)[0]
    assert planche.decision == "garder", planche.raison
    assert planche.echelle == 100
    assert planche.echelle_source == "libellé"
    assert planche.identifiant == "EDL.02"
    assert planche.titre == "Plan masse"
    assert planche.cartouche_zone is not None and planche.cartouche_delimite
    assert planche.format_papier == "A3"
    assert evaluer_verification(planche, analyser(planche)).etat == "verifiee"
    destination = tmp_path / "g.dxf"
    ecrire_dxf(planche, destination)
    traits = _grands_traits(ezdxf.readfile(destination))
    assert len(traits) == 1
    assert abs(traits[0].dxf.start.distance(traits[0].dxf.end) - 10000.0) < 1.0


def test_format_a1_au_1_50(tmp_path: Path) -> None:
    chemin = creer_pdf(
        tmp_path / "a1.pdf", format_page=(A1_LARGEUR_PT, A1_HAUTEUR_PT), echelle="1:50", echelle_reelle=50
    )
    planche = auditer_pdf(chemin)[0]
    assert (planche.decision, planche.echelle, planche.format_papier) == ("garder", 50, "A1")
    destination = tmp_path / "a1.dxf"
    ecrire_dxf(planche, destination)
    traits = _grands_traits(ezdxf.readfile(destination))
    assert abs(traits[0].dxf.start.distance(traits[0].dxf.end) - 10000.0) < 1.0


def test_contenu_du_cartouche_sur_le_calque_cartouche(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "c.pdf"))[0]
    destination = tmp_path / "c.dxf"
    ecrire_dxf(planche, destination)
    modele = ezdxf.readfile(destination).modelspace()
    cartouche = {texte.dxf.text for texte in modele.query("TEXT") if texte.dxf.layer == "CARTOUCHE"}
    assert {"Titre :", "Plan masse", "EDL.02", "Echelle :", "1:100"} <= cartouche
    texte_dessin = {texte.dxf.text for texte in modele.query("TEXT") if texte.dxf.layer != "CARTOUCHE"}
    assert "Plan masse" not in texte_dessin


def test_sans_cote_l_echelle_n_est_pas_declaree_verifiee(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "sans.pdf", cote=None))[0]
    assert verifier_cotes(planche) == []
    verdict = evaluer_verification(planche)
    assert verdict.etat == "non_verifiee"
    assert "n'est pas vérifiée" in verdict.message


def test_cote_incoherente_donne_une_echelle_suspecte(tmp_path: Path) -> None:
    # Cote de 20 m sur un trait de 10 m : l'échelle ou l'unité est fausse.
    planche = auditer_pdf(creer_pdf(tmp_path / "faux.pdf", cote="2000"))[0]
    assert evaluer_verification(planche, analyser(planche)).etat == "suspecte"


def test_cotes_partielles(tmp_path: Path) -> None:
    document = fitz.open()
    page = ajouter_planche(document, cote="1000")
    # Seconde cote sans trait de 15 m : une cote sur deux est retrouvée.
    page.insert_text((220, 390), "1500", fontsize=8)
    chemin = tmp_path / "partiel.pdf"
    document.save(chemin)
    document.close()
    planche = auditer_pdf(chemin)[0]
    assert evaluer_verification(planche, analyser(planche)).etat == "partielle"


@pytest.mark.parametrize(
    ("cote", "unite"),
    [("1000", "cm"), ("10000", "mm"), ("10,00", "m")],
)
def test_unite_des_cotes_deduite(tmp_path: Path, cote: str, unite: str) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "u.pdf", cote=cote))[0]
    analyse = analyser(planche)
    assert analyse.unite == unite
    assert planche.unite_cotes == unite
    verdict = evaluer_verification(planche, analyse)
    assert verdict.etat == "verifiee"
    assert f"unité des cotes : {unite}" in verdict.message


def test_cote_decoupee_par_son_texte_reste_retrouvee(tmp_path: Path) -> None:
    # Cote chaînée : deux traits de 4 m et 6 m bout à bout pour une cote de 10 m.
    document = fitz.open()
    page = ajouter_planche(document, cote=None, tracer=False)
    page.draw_line((200, 300), (200 + longueur_pt(4.0, 100), 300), color=(0, 0, 0), width=0.5)
    page.draw_line((200 + longueur_pt(4.0, 100), 300), (200 + longueur_pt(10.0, 100), 300), color=(0, 0, 0), width=0.5)
    for rang in range(40):
        page.draw_line((500 + rang * 12, 600), (500 + rang * 12, 640), color=(0, 0, 0), width=0.5)
    page.insert_text((300, 290), "1000", fontsize=8)
    chemin = tmp_path / "chaine.pdf"
    document.save(chemin)
    document.close()
    planche = auditer_pdf(chemin)[0]
    assert analyser(planche).ok == 1


def test_format_inhabituel_est_signale(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "ok.pdf"))[0]
    planche.format_papier = "A4"
    verdict = evaluer_verification(planche)
    assert any("A4" in alerte and "réduit" in alerte for alerte in verdict.alertes)


def test_echelle_absente_non_verifiee(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "sans-echelle.pdf", echelle=None))[0]
    assert planche.decision == "ecarter"
    assert evaluer_verification(planche).etat == "non_verifiee"


def test_echelle_decimale_n_est_jamais_lue_comme_un_rapport(tmp_path: Path) -> None:
    # « 1:1,54 » (rapport de zoom d'une carte) ne doit pas devenir « 1:1 ».
    planche = auditer_pdf(creer_pdf(tmp_path / "decimale.pdf", echelle="1:1,54"))[0]
    assert planche.decision == "ecarter"
    assert planche.echelle is None
    assert "1:1,54" in planche.raison


def test_echelle_hors_liste_blanche_refusee(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "carte.pdf", echelle="1:5000"))[0]
    assert planche.decision == "ecarter"
    assert planche.echelle is None


def test_deux_echelles_sur_la_page_bloquent_la_planche(tmp_path: Path) -> None:
    document = fitz.open()
    page = ajouter_planche(document, echelle="1:100")
    page.insert_text((300, 500), "Détail 1:20", fontsize=8)
    chemin = tmp_path / "deux.pdf"
    document.save(chemin)
    document.close()
    planche = auditer_pdf(chemin)[0]
    assert planche.decision == "ecarter"
    assert "plusieurs échelles" in planche.raison


def test_page_sans_aucun_texte_refusee(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "vectorise.pdf", textes=False))[0]
    assert planche.decision == "ecarter"
    assert "aucun texte lisible" in planche.raison


def test_echelle_lue_dans_le_dessin_sans_cartouche_est_signalee(tmp_path: Path) -> None:
    document = fitz.open()
    page = ajouter_planche(document, disposition="aucune", echelle=None, cote="1000")
    page.insert_text((200, 700), "Echelle 1:100", fontsize=8)
    chemin = tmp_path / "libre.pdf"
    document.save(chemin)
    document.close()
    planche = auditer_pdf(chemin)[0]
    assert planche.decision == "garder", planche.raison
    assert planche.echelle == 100
    assert planche.echelle_source in ("libellé", "dessin")
    assert planche.cartouche_zone is None
    verdict = evaluer_verification(planche, analyser(planche))
    assert any("cartouche" in alerte.lower() for alerte in verdict.alertes)


def test_texte_tourne_garde_la_taille_de_police_et_son_origine() -> None:
    document = fitz.open()
    page = document.new_page(width=A3_LARGEUR_PT, height=A3_HAUTEUR_PT)
    page.insert_text((500, 500), "360", fontsize=8)
    page.insert_text((600, 400), "398", fontsize=8, rotate=90)
    page.insert_text((700, 400), "1 234 567", fontsize=8, rotate=90)
    textes = {texte.contenu: texte for texte in _textes_dessin(_textes_bruts(page), None)}
    document.close()
    for contenu in ("360", "398", "1 234 567"):
        assert abs(textes[contenu].hauteur - 8.0) < 0.1, contenu
    assert abs(textes["398"].rotation - 90.0) < 0.5
    assert abs(textes["360"].rotation) < 0.5
    assert abs(textes["398"].x - 600) < 1.0
    assert abs(textes["398"].y - 400) < 1.0


def test_formes_remplies_exportees_en_contour_sur_le_calque_rempli(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "rempli.pdf", remplissage=True))[0]
    # Le fond blanc n'est pas compté, la forme noire oui.
    assert planche.remplissages == 1
    assert {segment.couche for segment in planche.segments} >= {"GEO", "REMPLI"}
    # La cote n'est contrôlée que sur les vrais traits, pas sur les contours de remplissage.
    assert evaluer_verification(planche, analyser(planche)).etat == "verifiee"
    destination = tmp_path / "rempli.dxf"
    ecrire_dxf(planche, destination)
    couches = {ligne.dxf.layer for ligne in ezdxf.readfile(destination).modelspace().query("LINE")}
    assert {"GEO", "REMPLI"} <= couches
    informations = evaluer_verification(planche, analyser(planche)).informations
    assert any("REMPLI" in info for info in informations)


@pytest.mark.parametrize(
    "options",
    [{"textes": False}, {"echelle": "1:1,54"}, {"echelle": None}],
    ids=["texte-vectorise", "echelle-decimale", "echelle-absente"],
)
def test_page_sans_echelle_est_proposee_a_l_export_sans_echelle(tmp_path: Path, options: dict[str, object]) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "se.pdf", **options))[0]
    assert planche.decision == "ecarter"
    assert planche.sans_echelle_possible
    assert planche.echelle is None
    assert planche.echelle_export is None


def test_page_sans_vecteur_ou_sur_image_n_est_pas_proposee(tmp_path: Path) -> None:
    sans_trace = auditer_pdf(creer_pdf(tmp_path / "vide.pdf", textes=False, tracer=False))[0]
    assert not sans_trace.sans_echelle_possible
    document = fitz.open()
    page = ajouter_planche(document, textes=False)
    pixmap = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 40, 40), False)
    pixmap.clear_with(200)
    page.insert_image(fitz.Rect(0, 0, A3_LARGEUR_PT, A3_HAUTEUR_PT), pixmap=pixmap)
    chemin = tmp_path / "image.pdf"
    document.save(chemin)
    document.close()
    sur_image = auditer_pdf(chemin)[0]
    assert sur_image.couverture_image > 0.25
    assert not sur_image.sans_echelle_possible


def test_page_avec_echelle_lue_n_est_pas_concernee(tmp_path: Path) -> None:
    planche = auditer_pdf(creer_pdf(tmp_path / "ok.pdf"))[0]
    assert planche.decision == "garder"
    assert not planche.sans_echelle_possible
    planche.sans_echelle = True
    assert planche.echelle_export == 100


def test_export_sans_echelle_a_l_echelle_papier_avec_avertissement(tmp_path: Path) -> None:
    chemin = creer_pdf(tmp_path / "se.pdf", textes=False)
    planche = auditer_pdf(chemin)[0]
    charger_dessin(chemin, planche)
    destination = tmp_path / "se.dxf"
    # Sans demande explicite, l'export reste refusé.
    with pytest.raises(ValueError, match="échelle absente"):
        ecrire_dxf(planche, destination)
    planche.sans_echelle = True
    ecrire_dxf(planche, destination)
    document = ezdxf.readfile(destination)
    longs = [
        ligne
        for ligne in document.modelspace().query("LINE")
        if ligne.dxf.start.distance(ligne.dxf.end) > 50.0
    ]
    assert len(longs) == 1
    # Le trait de 10 m au 1:100 mesure 100 mm sur le papier : c'est sa longueur dans le DXF.
    assert abs(longs[0].dxf.start.distance(longs[0].dxf.end) - 10000.0 / 100.0) < 0.1
    textes = [texte.dxf.text for texte in document.modelspace().query("TEXT") if texte.dxf.layer == "AVERTISSEMENT"]
    assert len(textes) == 1 and "SANS ÉCHELLE" in textes[0]


def test_nom_du_dxf_sans_echelle_porte_un_suffixe(tmp_path: Path) -> None:
    from ddlp_pdftodxf.planches import nom_dxf

    planche = auditer_pdf(creer_pdf(tmp_path / "se.pdf", textes=False))[0]
    assert nom_dxf(planche).endswith("_p01.dxf")
    assert nom_dxf(planche, True).endswith("_p01_SANS-ECHELLE.dxf")


# ---- Calques et attributs du PDF repris dans le DXF -------------------------------------------------


def _export(tmp_path: Path, nom: str, **options: object) -> tuple[object, ezdxf.document.Drawing]:
    planche = auditer_pdf(creer_pdf(tmp_path / f"{nom}.pdf", **options))[0]
    destination = tmp_path / f"{nom}.dxf"
    ecrire_dxf(planche, destination)
    return planche, ezdxf.readfile(destination)


def test_noms_de_calque_et_epaisseurs() -> None:
    assert nom_calque("Annotations - 1/100") == "Annotations - 1_100"
    assert nom_calque("  a:b|c ") == "a_b_c"
    assert nom_calque("") == "0"
    assert nom_calque("x" * 400) == "x" * 255
    assert poids_trait(0) is None
    assert poids_trait(0.72) == 25
    assert poids_trait(0.24) == 9
    assert poids_trait(2.0) == 70


def test_calques_du_pdf_repris_sans_calque_invente(tmp_path: Path) -> None:
    planche, document = _export(tmp_path, "calques", calques=True)
    assert set(planche.calques_pdf) == {"Annexes", "Murs", "Cotations"}
    assert planche.avec_calques_pdf
    noms = {couche.dxf.name for couche in document.layers}
    assert {"Annexes", "Murs", "Cotations", "0"} <= noms
    assert not noms & {"GEO", "REMPLI", "CARTOUCHE", "COTE", "NIVEAU", "TEXTE"}
    modele = document.modelspace()
    grands = [
        ligne for ligne in modele.query("LINE") if ligne.dxf.start.distance(ligne.dxf.end) > LONGUEUR_FILTRE_MM
    ]
    assert [ligne.dxf.layer for ligne in grands] == ["Murs"]
    textes = {texte.dxf.text: texte.dxf.layer for texte in modele.query("TEXT")}
    assert textes["1000"] == "Cotations"
    # Le cartouche n'appartient à aucun calque dans ce PDF : il va sur le calque 0.
    assert textes["Plan masse"] == "0" and textes["EDL.02"] == "0"
    assert {ligne.dxf.layer for ligne in modele.query("LINE")} == {"Annexes", "Murs"}
    # L'analyse des cotes n'en dépend pas.
    assert evaluer_verification(planche, analyser(planche)).etat == "verifiee"
    informations = evaluer_verification(planche, analyser(planche)).informations
    assert any("3 calque(s) du PDF" in info for info in informations)


def test_page_sans_calque_nomme_garde_les_calques_de_l_outil(tmp_path: Path) -> None:
    planche, document = _export(tmp_path, "plat")
    assert planche.calques_pdf == () and not planche.avec_calques_pdf
    noms = {couche.dxf.name for couche in document.layers}
    assert {"GEO", "REMPLI", "CARTOUCHE", "COTE", "NIVEAU", "TEXTE"} <= noms


def test_epaisseurs_pointilles_couleurs_et_traits_superposes(tmp_path: Path) -> None:
    planche, document = _export(tmp_path, "attributs", calques=True, attributs=True)
    modele = document.modelspace()
    papier_mm = 25.4 / 72.0
    hauteur_mm = planche.hauteur_pt * papier_mm * 100

    def a_la_hauteur(y_pt: float) -> list[ezdxf.entities.Line]:
        y_mm = hauteur_mm - y_pt * papier_mm * 100
        return [ligne for ligne in modele.query("LINE") if abs(ligne.dxf.start.y - y_mm) < 0.01]

    epais = a_la_hauteur(330.0)
    assert len(epais) == 1
    assert epais[0].dxf.lineweight == 70
    assert int2rgb(epais[0].dxf.true_color) == (255, 0, 0)
    pointille = a_la_hauteur(350.0)
    assert len(pointille) == 1
    type_ligne = pointille[0].dxf.linetype
    # Motif [6 3] pt au 1:100 : 211,67 mm de trait puis 105,83 mm de blanc en unités du dessin.
    assert type_ligne == "PDF_211.67_105.83"
    assert document.linetypes.has_entry(type_ligne)
    # Même géométrie, même calque, couleur différente : les deux sont conservés ; le doublon strict est fusionné.
    superposes = a_la_hauteur(370.0)
    assert sorted(int2rgb(ligne.dxf.true_color) for ligne in superposes) == [(0, 0, 0), (0, 0, 255)]
    # Un trait sans épaisseur propre ou un trait continu n'ajoute ni lineweight, ni type de ligne.
    simple = a_la_hauteur(300.0)[0]
    assert simple.dxf.linetype == "BYLAYER"
    texte = next(texte for texte in modele.query("TEXT") if texte.dxf.text == "1000")
    rouge, vert, bleu = int2rgb(texte.dxf.true_color)
    assert rouge == 0 and bleu == 0 and 125 <= vert <= 130
