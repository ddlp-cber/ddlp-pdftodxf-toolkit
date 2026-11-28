# =====================================================
# Fichier : test_langues.py
# Créé le : 2026-11-28
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-28
# Modifié par : Cyril Bertez
# Version : 1.0.0
# Modifications :
# - 2026-11-28 : Catalogue d'interface et phrases du moteur en quatre langues - CB
# =====================================================

"""Le français reste inchangé. Les autres langues couvrent les phrases connues."""

from pathlib import Path
import re

import pymupdf as fitz

from ddlp_pdftodxf.langues import INTERFACE, LANGUES, filtre_fichier, langue_code, texte_sans_echelle, traduire
from ddlp_pdftodxf.planches import auditer_pdf
from pdf_synthetiques import ajouter_planche

_RACINE = Path(__file__).parents[1]

_EXEMPLES = (
    "peu de tracés vectoriels : page de garde, photographies ou texte seul",
    "plusieurs échelles sur la page (1:100, 1:50) : échelle non certaine, page non convertie",
    "échelle absente ou illisible : page non convertie",
    "échelle absente ou illisible (lu : 1:1000) : page non convertie",
    "planche vectorielle au 1:100 (échelle lue près du libellé du cartouche)",
    "planche vectorielle au 1:50 (échelle lue dans le dessin)",
    "Format de page A4 inhabituel pour une planche à l'échelle : vérifiez que le PDF n'a pas été réduit à l'impression.",
    "Format de page non standard (200 x 300 mm) inhabituel pour une planche à l'échelle : "
    "vérifiez que le PDF n'a pas été réduit à l'impression.",
    "1 forme(s) remplie(s) exportée(s) en contour sur le calque REMPLI (le remplissage lui-même n'est pas repris).",
    "3 forme(s) remplie(s) exportée(s) en contour sur leur calque du PDF (le remplissage lui-même n'est pas repris).",
    "1 calque(s) du PDF repris tels quels dans le DXF (aucun calque ajouté par l'outil).",
    "4 calque(s) du PDF repris tels quels dans le DXF (aucun calque ajouté par l'outil).",
    "2 trait(s) de moins de 0.4 pt ignoré(s).",
    "Aucune des 3 cotes ne correspond à un trait voisin, ni en mm, ni en cm, ni en m : "
    "l'échelle ou la lecture des cotes est peut-être fausse.",
    "Seulement 1 cote sur 4 retrouvée sur un trait (unité des cotes : cm) : "
    "l'échelle ou l'unité des cotes est peut-être fausse.",
    "Seulement 2 cotes sur 5 retrouvées sur un trait (unité des cotes : mm) : "
    "l'échelle ou l'unité des cotes est peut-être fausse.",
    "1 cote contrôlée sur un trait (unité des cotes : cm).",
    "3 cotes contrôlées sur un trait (unité des cotes : m).",
    "2 cotes sur 3 contrôlées sur un trait (unité des cotes : cm).",
    "EDL.02 : export sans échelle impossible pour cette page.",
    "Page 3 : échelle absente, export refusé.",
    "Page 2 : aucun tracé vectoriel lu, export refusé.",
    "Page 4 absente du PDF.",
    "Échelle lue dans le dessin, sans libellé « échelle » repéré à côté : vérifiez-la.",
    "Impossible de lire ce PDF. Vérifiez que le fichier n'est pas protégé.",
    "Cette lecture n'est plus disponible. Ouvrez à nouveau le PDF.",
)


def test_le_francais_nest_pas_reecrit() -> None:
    for exemple in _EXEMPLES:
        assert traduire(exemple, "fr") == exemple
        assert traduire(exemple, "") == exemple
        assert traduire(exemple, "zz") == exemple


def test_les_phrases_connues_sont_traduites() -> None:
    for exemple in _EXEMPLES:
        for code in ("en", "de", "pl"):
            rendu = traduire(exemple, code)
            assert rendu != exemple
            assert rendu.strip()
            assert "page non convertie" not in rendu
            assert "inhabituel pour une planche" not in rendu


def test_pluriel_polonais_des_calques() -> None:
    un = "1 calque(s) du PDF repris tels quels dans le DXF (aucun calque ajouté par l'outil)."
    deux = "2 calque(s) du PDF repris tels quels dans le DXF (aucun calque ajouté par l'outil)."
    cinq = "5 calque(s) du PDF repris tels quels dans le DXF (aucun calque ajouté par l'outil)."
    assert "warstwa " in traduire(un, "pl")
    assert "warstwy " in traduire(deux, "pl")
    assert "warstw " in traduire(cinq, "pl")


def test_phrase_inconnue_reste_en_francais() -> None:
    assert traduire("phrase inconnue du moteur", "de") == "phrase inconnue du moteur"


def test_codes_de_langue() -> None:
    assert langue_code("EN-gb") == "en"
    assert langue_code("pl_PL") == "pl"
    assert langue_code(None) == "fr"
    assert set(LANGUES) == {"fr", "en", "de", "pl"}


def test_texte_dxf_sans_echelle() -> None:
    francais = texte_sans_echelle("fr")
    assert francais.startswith("SANS ÉCHELLE : dessin à l'échelle du papier (1:1, mm). ")
    assert "NO SCALE" in texte_sans_echelle("en")
    assert "SANS ÉCHELLE" not in texte_sans_echelle("en")
    assert texte_sans_echelle("xx") == francais


def test_filtre_de_la_boite_windows() -> None:
    assert filtre_fichier("fr", True) == "Archive ZIP de DXF (*.zip)"
    assert filtre_fichier("fr", False) == "Rapport CSV (*.csv)"
    assert filtre_fichier("de", True) != filtre_fichier("fr", True)


def test_cles_d_interface() -> None:
    for cle, textes in INTERFACE.items():
        if cle.endswith(".few") or cle.endswith(".many"):
            assert textes.get("pl")
            continue
        for code in LANGUES:
            assert textes.get(code), cle


def test_html_francais_correspond_au_catalogue() -> None:
    html = (_RACINE / "src/ddlp_pdftodxf/web_assets/index.html").read_text(encoding="utf-8")
    for cle, contenu in re.findall(r'data-i18n="([^"]+)">([^<]*)<', html):
        if cle == "lien.source":
            continue
        assert contenu == INTERFACE[cle]["fr"], cle


def test_raison_d_une_planche_synthetique(tmp_path: Path) -> None:
    document = fitz.open()
    ajouter_planche(document)
    chemin = tmp_path / "planche.pdf"
    document.save(chemin)
    document.close()
    raison = auditer_pdf(chemin)[0].raison
    anglais = traduire(raison, "en")
    assert traduire(raison, "fr") == raison
    assert "1:100" in anglais
    assert "échelle" not in anglais
