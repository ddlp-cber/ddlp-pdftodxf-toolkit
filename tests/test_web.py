# =====================================================
# Fichier : test_web.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.7.0
# Modifications :
# - 2026-11-29 : Lien NotebookLM sous l'introduction - CB
# - 2026-11-29 : Version 0.5.1 dans les assertions (adresse du code, historique) - CB
# - 2026-11-29 : Pied de page de la charte (signature et contact en liens, sans mention d'auteur) - CB
# - 2026-11-29 : Charte commune (variables.css, favicon) et nom public DDLP pdf2dxf Toolkit - CB
# - 2026-11-28 : Route /mise-a-jour (application seulement, échec en 503) - CB
# - 2026-11-28 : Catalogue de langues, avertissement traduit, texte DXF sans échelle - CB
# - 2026-11-27 : Le pied de page et les notices indiquent l'adresse du code source - CB
# - 2026-11-27 : Enregistrement natif (callback save_export), route /rapport, route /historique - CB
# - 2026-11-27 : Export sans échelle sur demande explicite - CB
# - 2026-11-27 : Routes /pdf et /ouvrir (visionneuse, lecteur PDF par défaut simulé) - CB
# - 2026-11-27 : Route /avertissement, source de l'échelle, unité et zone du cartouche dans l'audit - CB
# - 2026-11-27 : Comptage des grands traits (planches synthétiques à remplissage) - CB
# - 2026-11-27 : Tests du serveur local (origine, audit, export zip, erreurs, concurrence, purge) - CB
# =====================================================

"""Tests du serveur local sans PDF client."""

from collections.abc import Callable, Iterator
from functools import partial
from http.server import ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import re
import threading
import time
import urllib.error
import urllib.request
import zipfile

import ezdxf
import pymupdf as fitz
import pytest

from ddlp_pdftodxf import __version__, updates, web
from ddlp_pdftodxf.updates import VerificateurMiseAJour
from pdf_synthetiques import LONGUEUR_FILTRE_MM, ajouter_planche


def _grands_traits(document: ezdxf.document.Drawing) -> list[ezdxf.entities.Line]:
    return [
        ligne
        for ligne in document.modelspace().query("LINE")
        if ligne.dxf.layer == "GEO" and ligne.dxf.start.distance(ligne.dxf.end) > LONGUEUR_FILTRE_MM
    ]


@pytest.fixture
def serveur() -> Iterator[ThreadingHTTPServer]:
    instance = ThreadingHTTPServer(("127.0.0.1", 0), web.Handler)
    fil = threading.Thread(target=instance.serve_forever, daemon=True)
    fil.start()
    yield instance
    instance.shutdown()
    instance.server_close()
    web._fermer_sessions()


SaveExport = Callable[[Path, str], str | None]


@pytest.fixture
def serveur_natif() -> Iterator[Callable[[SaveExport], ThreadingHTTPServer]]:
    """Fabrique un serveur configuré comme l'application Windows (callback d'enregistrement)."""
    serveurs: list[ThreadingHTTPServer] = []

    def creer(save_export: SaveExport) -> ThreadingHTTPServer:
        instance = ThreadingHTTPServer(("127.0.0.1", 0), partial(web.Handler, save_export=save_export))
        threading.Thread(target=instance.serve_forever, daemon=True).start()
        serveurs.append(instance)
        return instance

    yield creer
    for instance in serveurs:
        instance.shutdown()
        instance.server_close()
    web._fermer_sessions()


def _requete(
    serveur: ThreadingHTTPServer,
    methode: str,
    chemin: str,
    corps: bytes | None = None,
    type_contenu: str = "application/json",
    origine: bool = True,
) -> tuple[int, bytes]:
    port = serveur.server_port
    entetes = {"Content-Type": type_contenu}
    if origine:
        entetes["Origin"] = f"http://127.0.0.1:{port}"
    requete = urllib.request.Request(f"http://127.0.0.1:{port}{chemin}", data=corps, headers=entetes, method=methode)
    try:
        with urllib.request.urlopen(requete) as reponse:
            return reponse.status, reponse.read()
    except urllib.error.HTTPError as erreur:
        return erreur.code, erreur.read()


def _json(serveur: ThreadingHTTPServer, chemin: str, donnees: dict[str, object]) -> tuple[int, bytes]:
    return _requete(serveur, "POST", chemin, json.dumps(donnees).encode())


def _pdf_deux_pages(chemin: Path) -> Path:
    document = fitz.open()
    ajouter_planche(document)
    # Page forcée sans aucun tracé : l'échelle est lue mais il n'y a rien à exporter.
    ajouter_planche(document, identifiant="", echelle="1:100", cote=None, tracer=False)
    document.save(chemin)
    document.close()
    return chemin


def _auditer(serveur: ThreadingHTTPServer, chemin: Path) -> dict[str, object]:
    code, corps = _requete(
        serveur, "POST", "/audit?name=essai.pdf", chemin.read_bytes(), type_contenu="application/octet-stream"
    )
    assert code == 200, corps
    return json.loads(corps)


def test_post_sans_origine_refuse(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    code, _ = _requete(serveur, "POST", "/audit?name=essai.pdf", b"x", "application/octet-stream", origine=False)
    assert code == 403


def test_audit_donne_le_verdict_d_echelle(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    premiere = donnees["pages"][0]  # type: ignore[index]
    assert premiere["decision"] == "garder"
    assert premiere["format_papier"] == "A3"
    assert premiere["verification_etat"] == "verifiee"
    assert premiere["echelle_source"] == "libellé"
    assert premiere["unite_cotes"] == "cm"
    assert premiere["cartouche"]["delimite"] is True
    x0, y0, x1, y1 = premiere["cartouche"]["zone"]
    assert 0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0


def test_export_zip_contient_un_dxf_a_l_echelle(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 200
    with zipfile.ZipFile(io.BytesIO(corps)) as archive:
        assert archive.namelist() == ["EDL.02_plan-masse.dxf"]
        archive.extract("EDL.02_plan-masse.dxf", tmp_path)
    lignes = _grands_traits(ezdxf.readfile(tmp_path / "EDL.02_plan-masse.dxf"))
    assert len(lignes) == 1
    assert abs(lignes[0].dxf.start.distance(lignes[0].dxf.end) - 10000.0) < 1.0


def test_export_refuse_une_page_sans_trace(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [2]})
    assert code == 400
    assert "aucun tracé vectoriel" in json.loads(corps)["error"]


def test_export_refuse_une_page_sans_echelle(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    document = fitz.open()
    ajouter_planche(document, echelle=None)
    chemin = tmp_path / "sans-echelle.pdf"
    document.save(chemin)
    document.close()
    donnees = _auditer(serveur, chemin)
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 400
    assert "échelle absente" in json.loads(corps)["error"]


def test_audit_d_un_fichier_qui_n_est_pas_un_pdf(serveur: ThreadingHTTPServer) -> None:
    code, corps = _requete(
        serveur, "POST", "/audit?name=faux.pdf", b"ceci n'est pas un pdf", type_contenu="application/octet-stream"
    )
    assert code == 400
    assert "Impossible de lire ce PDF" in json.loads(corps)["error"]


def test_session_inconnue(serveur: ThreadingHTTPServer) -> None:
    code, corps = _json(serveur, "/exporter", {"session": "inconnue", "pages": [1]})
    assert code == 400
    assert "Ouvrez à nouveau le PDF" in json.loads(corps)["error"]


def test_licence_et_notices_accessibles(serveur: ThreadingHTTPServer) -> None:
    code, corps = _requete(serveur, "GET", "/")
    assert code == 200
    assert b"https://github.com/ddlp-cber/ddlp-pdftodxf-toolkit/tree/v0.5.1" in corps
    assert "Code source (v0.5.1)".encode() in corps
    code, corps = _requete(serveur, "GET", "/licence")
    assert code == 200
    assert b"GNU AFFERO GENERAL PUBLIC LICENSE" in corps
    code, corps = _requete(serveur, "GET", "/notices")
    assert code == 200
    assert b"pymupdf" in corps.lower()
    assert b"https://github.com/ddlp-cber/ddlp-pdftodxf-toolkit/tree/v0.5.1" in corps
    code, corps = _requete(serveur, "GET", "/avertissement")
    assert code == 200
    assert "fourni sans garantie".encode() in corps


def test_charte_commune_embarquee_et_nom_public(serveur: ThreadingHTTPServer) -> None:
    code, accueil = _requete(serveur, "GET", "/")
    assert code == 200
    assert b'href="/variables.css"' in accueil
    assert accueil.index(b"/variables.css") < accueil.index(b"/style.css")
    assert b"<title>DDLP pdf2dxf Toolkit</title>" in accueil
    assert b'href="https://notebook.google.com/notebook/d5aea653-5e79-4888-8cef-041c258b9c2c"' in accueil
    assert "Aide et ressources · NotebookLM".encode() in accueil
    # Pied de page de la charte : signature et contact en liens, aucune mention d'auteur.
    assert b'<a href="https://ddlp.ovh/" target="_blank" rel="noopener noreferrer" data-i18n="credit.titre">' in accueil
    assert b'href="https://ddlp.ovh/contact/"' in accueil
    assert b"Cyril" not in accueil
    code, variables = _requete(serveur, "GET", "/variables.css")
    assert code == 200
    assert variables.startswith("/* Charte graphique DDLP — révision ".encode())
    assert b"--ddlp-brand-slash" in variables
    code, favicon = _requete(serveur, "GET", "/favicon.png")
    assert code == 200
    assert favicon.startswith(b"\x89PNG")


def test_controles_concurrents_ne_vident_pas_les_exports(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    session = donnees["session"]
    arret = threading.Event()
    erreurs: list[str] = []

    def controler() -> None:
        while not arret.is_set():
            code, _corps = _json(serveur, "/controle", {"session": session, "page": 1})
            if code != 200:
                erreurs.append(f"controle {code}")

    fils = [threading.Thread(target=controler) for _ in range(6)]
    for fil in fils:
        fil.start()
    try:
        for _ in range(8):
            code, corps = _json(serveur, "/exporter", {"session": session, "pages": [1]})
            if code != 200:
                erreurs.append(f"export {code}")
                continue
            with zipfile.ZipFile(io.BytesIO(corps)) as archive:
                archive.extract("EDL.02_plan-masse.dxf", tmp_path)
            if len(_grands_traits(ezdxf.readfile(tmp_path / "EDL.02_plan-masse.dxf"))) != 1:
                erreurs.append("DXF sans trait")
    finally:
        arret.set()
        for fil in fils:
            fil.join()
    assert erreurs == []


def test_purge_des_temporaires_anciens(tmp_path: Path) -> None:
    ancien = tmp_path / "pdftodxf-ancien"
    recent = tmp_path / "pdftodxf-recent"
    autre = tmp_path / "autre-dossier"
    for dossier in (ancien, recent, autre):
        dossier.mkdir()
        (dossier / "source.pdf").write_bytes(b"%PDF")
    vieux = time.time() - 24 * 3600
    os.utime(ancien, (vieux, vieux))
    os.utime(autre, (vieux, vieux))
    assert web.purger_temporaires(maximum_s=3600, racine=tmp_path) == 1
    assert not ancien.exists()
    assert recent.exists()
    assert autre.exists()


def test_pdf_servi_pour_la_visionneuse(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    chemin = _pdf_deux_pages(tmp_path / "essai.pdf")
    donnees = _auditer(serveur, chemin)
    port = serveur.server_port
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/pdf/{donnees['session']}.pdf") as reponse:
        assert reponse.headers["Content-Type"] == "application/pdf"
        assert reponse.headers["Content-Disposition"].startswith("inline")
        assert reponse.read() == chemin.read_bytes()
    with pytest.raises(urllib.error.HTTPError) as erreur:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/pdf/inconnue.pdf")
    assert erreur.value.code == 404


def test_ouvrir_extrait_la_page_et_lance_le_lecteur(
    serveur: ThreadingHTTPServer, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lances: list[Path] = []
    monkeypatch.setattr(web, "_lancer_lecteur", lances.append)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/ouvrir", {"session": donnees["session"], "page": 2})
    assert code == 200, corps
    assert len(lances) == 1
    assert lances[0].name == "essai_page02.pdf"
    extrait = fitz.open(lances[0])
    assert extrait.page_count == 1
    extrait.close()


def test_ouvrir_refuse_origine_page_et_session_invalides(
    serveur: ThreadingHTTPServer, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(web, "_lancer_lecteur", lambda _chemin: None)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, _ = _requete(serveur, "POST", "/ouvrir", b"{}", origine=False)
    assert code == 403
    code, corps = _json(serveur, "/ouvrir", {"session": donnees["session"], "page": 9})
    assert code == 400
    assert "absente" in json.loads(corps)["error"]
    code, _corps = _json(serveur, "/ouvrir", {"session": "inconnue", "page": 1})
    assert code == 400


def test_ouvrir_sans_application_pdf(
    serveur: ThreadingHTTPServer, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def echec(_chemin: Path) -> None:
        raise OSError("aucune association")

    monkeypatch.setattr(web, "_lancer_lecteur", echec)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/ouvrir", {"session": donnees["session"], "page": 1})
    assert code == 400
    assert "application PDF" in json.loads(corps)["error"]


def _pdf_texte_vectorise(chemin: Path) -> Path:
    document = fitz.open()
    ajouter_planche(document, textes=False)
    ajouter_planche(document, tracer=False, textes=False)
    document.save(chemin)
    document.close()
    return chemin


def test_audit_propose_l_export_sans_echelle(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_texte_vectorise(tmp_path / "essai.pdf"))
    premiere, seconde = donnees["pages"]  # type: ignore[misc]
    assert premiere["decision"] == "ecarter"
    assert premiere["sans_echelle_possible"] is True
    assert premiere["fichier_dxf"] == "essai_p01.dxf"
    assert premiere["fichier_dxf_sans_echelle"] == "essai_p01_SANS-ECHELLE.dxf"
    assert seconde["sans_echelle_possible"] is False
    assert seconde["fichier_dxf_sans_echelle"] == ""


def test_export_sans_echelle_demande_explicitement(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_texte_vectorise(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 400
    assert "échelle absente" in json.loads(corps)["error"]
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1], "sans_echelle": [1]})
    assert code == 200, corps
    with zipfile.ZipFile(io.BytesIO(corps)) as archive:
        assert archive.namelist() == ["essai_p01_SANS-ECHELLE.dxf"]
        archive.extract("essai_p01_SANS-ECHELLE.dxf", tmp_path)
    document = ezdxf.readfile(tmp_path / "essai_p01_SANS-ECHELLE.dxf")
    assert any(texte.dxf.layer == "AVERTISSEMENT" for texte in document.modelspace().query("TEXT"))
    # Le choix ne persiste pas : un export suivant sans demande explicite reste refusé.
    code, _corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 400
    assert _auditer(serveur, _pdf_texte_vectorise(tmp_path / "autre.pdf"))["pages"][0]["fichier_dxf"] == "essai_p01.dxf"


def test_export_sans_echelle_refuse_pour_une_page_non_eligible(serveur: ThreadingHTTPServer, tmp_path: Path) -> None:
    donnees = _auditer(serveur, _pdf_texte_vectorise(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [2], "sans_echelle": [2]})
    assert code == 400
    assert "impossible" in json.loads(corps)["error"]
    # Une page à échelle lue ne passe pas non plus par ce chemin.
    ok = _auditer(serveur, _pdf_deux_pages(tmp_path / "ok.pdf"))
    code, _corps = _json(serveur, "/exporter", {"session": ok["session"], "pages": [1], "sans_echelle": [1]})
    assert code == 400
    # Page absente de la liste exportée : demande invalide.
    code, _corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1], "sans_echelle": [2]})
    assert code == 400


def test_catalogue_et_avertissement_traduits(serveur: ThreadingHTTPServer) -> None:
    code, corps = _requete(serveur, "GET", "/textes.json")
    assert code == 200
    catalogue = json.loads(corps)
    assert catalogue["interface"]["garder"]["fr"] == "Garder"
    assert catalogue["interface"]["garder"]["pl"] == "Zachowaj"
    code, corps = _requete(serveur, "GET", "/avertissement?lang=en")
    assert code == 200
    assert b"without warranty" in corps
    assert "fourni sans garantie".encode() not in corps
    code, francais = _requete(serveur, "GET", "/avertissement?lang=zz")
    assert code == 200
    assert "fourni sans garantie".encode() in francais
    code, corps = _requete(serveur, "GET", "/historique?lang=de")
    assert code == 200
    assert b"0.5.1" in corps
    assert "Versionshistorie".encode() in corps
    code, corps = _requete(serveur, "GET", "/licence?lang=en")
    assert code == 200
    assert b"GNU AFFERO GENERAL PUBLIC LICENSE" in corps


def test_export_sans_echelle_ecrit_l_avertissement_dans_la_langue(
    serveur: ThreadingHTTPServer, tmp_path: Path
) -> None:
    donnees = _auditer(serveur, _pdf_texte_vectorise(tmp_path / "essai.pdf"))
    code, corps = _json(
        serveur, "/exporter", {"session": donnees["session"], "pages": [1], "sans_echelle": [1], "langue": "en"}
    )
    assert code == 200, corps
    with zipfile.ZipFile(io.BytesIO(corps)) as archive:
        archive.extract("essai_p01_SANS-ECHELLE.dxf", tmp_path)
    document = ezdxf.readfile(tmp_path / "essai_p01_SANS-ECHELLE.dxf")
    textes = [texte.dxf.text for texte in document.modelspace().query("TEXT") if texte.dxf.layer == "AVERTISSEMENT"]
    assert len(textes) == 1
    assert "NO SCALE" in textes[0]
    assert "SANS ÉCHELLE" not in textes[0]


def test_historique_accessible(serveur: ThreadingHTTPServer) -> None:
    code, corps = _requete(serveur, "GET", "/historique")
    assert code == 200
    # La première entrée de l'historique livré est la version du livrable.
    entrees = [ligne for ligne in corps.decode("utf-8").splitlines() if re.match(r"^\d+\.\d+\.\d+ - ", ligne)]
    assert entrees[0].startswith(f"{__version__} - ")
    assert "DDLP pdf2dxf Toolkit".encode() in corps


def test_page_d_accueil_signale_l_enregistrement_natif_seulement_dans_l_application(
    serveur: ThreadingHTTPServer, serveur_natif: Callable[[SaveExport], ThreadingHTTPServer]
) -> None:
    _code, navigateur = _requete(serveur, "GET", "/")
    assert b"data-native-export" not in navigateur
    _code, application = _requete(serveur_natif(lambda _source, _nom: None), "GET", "/")
    assert b"data-native-export" in application
    assert b'href="/historique"' in application


def test_export_natif_passe_par_le_callback(
    serveur_natif: Callable[[SaveExport], ThreadingHTTPServer], tmp_path: Path
) -> None:
    recus: list[tuple[str, bytes, Path]] = []

    def enregistrer(source: Path, nom: str) -> str | None:
        recus.append((nom, source.read_bytes(), source))
        return nom

    serveur = serveur_natif(enregistrer)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 200, corps
    assert json.loads(corps) == {"fichier": "essai-dxf.zip"}
    nom, contenu, source = recus[0]
    assert nom == "essai-dxf.zip"
    with zipfile.ZipFile(io.BytesIO(contenu)) as archive:
        assert archive.namelist() == ["EDL.02_plan-masse.dxf"]
    assert not source.exists()


def test_export_natif_annule_par_l_utilisateur(
    serveur_natif: Callable[[SaveExport], ThreadingHTTPServer], tmp_path: Path
) -> None:
    serveur = serveur_natif(lambda _source, _nom: None)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 200
    assert json.loads(corps) == {"annule": True}


def test_export_natif_destination_inaccessible(
    serveur_natif: Callable[[SaveExport], ThreadingHTTPServer], tmp_path: Path
) -> None:
    def echec(_source: Path, _nom: str) -> str | None:
        raise PermissionError("dossier protégé")

    serveur = serveur_natif(echec)
    donnees = _auditer(serveur, _pdf_deux_pages(tmp_path / "essai.pdf"))
    code, corps = _json(serveur, "/exporter", {"session": donnees["session"], "pages": [1]})
    assert code == 400
    assert "enregistrement a échoué" in json.loads(corps)["error"]


def test_rapport_natif(serveur_natif: Callable[[SaveExport], ThreadingHTTPServer]) -> None:
    recus: list[tuple[str, bytes]] = []

    def enregistrer(source: Path, nom: str) -> str | None:
        recus.append((nom, source.read_bytes()))
        return nom

    serveur = serveur_natif(enregistrer)
    contenu = "\ufefffichier;page\r\nessai.pdf;1".encode()
    code, corps = _requete(
        serveur, "POST", "/rapport?name=essai-rapport.csv", contenu, type_contenu="text/csv; charset=utf-8"
    )
    assert code == 200, corps
    assert json.loads(corps) == {"fichier": "essai-rapport.csv"}
    assert recus == [("essai-rapport.csv", contenu)]
    code, _ = _requete(serveur, "POST", "/rapport?name=essai.txt", contenu, type_contenu="text/csv")
    assert code == 400
    code, _ = _requete(serveur, "POST", "/rapport?name=essai.csv", contenu, type_contenu="application/json")
    assert code == 400
    code, _ = _requete(serveur, "POST", "/rapport?name=essai.csv", contenu, type_contenu="text/csv", origine=False)
    assert code == 403


def test_rapport_absent_du_mode_navigateur(serveur: ThreadingHTTPServer) -> None:
    code, _ = _requete(serveur, "POST", "/rapport?name=essai.csv", b"a;b", type_contenu="text/csv")
    assert code == 404


def test_mise_a_jour_seulement_dans_l_application(
    serveur: ThreadingHTTPServer, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _code, navigateur = _requete(serveur, "GET", "/")
    assert b"data-updates" not in navigateur
    code, _ = _requete(serveur, "POST", "/mise-a-jour", b"")
    assert code == 404

    appels: list[int] = []

    def publie() -> dict[str, str]:
        appels.append(1)
        return {"version": "99.0.0", "url": "https://ddlp.ovh/downloads/pdftodxf-toolkit/setup.exe"}

    monkeypatch.setattr(updates, "verifier_version", publie)
    verificateur = VerificateurMiseAJour(tmp_path / "updates.json")
    instance = ThreadingHTTPServer(("127.0.0.1", 0), partial(web.Handler, verificateur=verificateur))
    threading.Thread(target=instance.serve_forever, daemon=True).start()
    try:
        _code, application = _requete(instance, "GET", "/")
        assert b"data-updates" in application
        assert b'id="maj-bouton"' in application
        code, corps = _requete(instance, "POST", "/mise-a-jour?auto=1", b"")
        assert code == 200, corps
        assert json.loads(corps)["version"] == "99.0.0"
        code, _ = _requete(instance, "POST", "/mise-a-jour?auto=1", b"")
        assert code == 200
        assert len(appels) == 1
        code, _ = _requete(instance, "POST", "/mise-a-jour", b"")
        assert code == 200
        assert len(appels) == 2
        code, _ = _requete(instance, "POST", "/mise-a-jour", b"", origine=False)
        assert code == 403
    finally:
        instance.shutdown()
        instance.server_close()


def test_mise_a_jour_indisponible_repond_503(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def hors_ligne() -> dict[str, str]:
        raise OSError("hors ligne")

    monkeypatch.setattr(updates, "verifier_version", hors_ligne)
    verificateur = VerificateurMiseAJour(tmp_path / "updates.json")
    instance = ThreadingHTTPServer(("127.0.0.1", 0), partial(web.Handler, verificateur=verificateur))
    threading.Thread(target=instance.serve_forever, daemon=True).start()
    try:
        code, corps = _requete(instance, "POST", "/mise-a-jour", b"")
        assert code == 503
        assert "error" in json.loads(corps)
    finally:
        instance.shutdown()
        instance.server_close()
