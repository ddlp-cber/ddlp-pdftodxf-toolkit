# =====================================================
# Fichier : test_web.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-27
# Modifié par : Cyril Bertez
# Version : 1.1.0
# Modifications :
# - 2026-11-27 : Export sans échelle sur demande explicite - CB
# - 2026-11-27 : Routes /pdf et /ouvrir (visionneuse, lecteur PDF par défaut simulé) - CB
# - 2026-11-27 : Route /avertissement, source de l'échelle, unité et zone du cartouche dans l'audit - CB
# - 2026-11-27 : Comptage des grands traits (planches synthétiques à remplissage) - CB
# - 2026-11-27 : Tests du serveur local (origine, audit, export zip, erreurs, concurrence, purge) - CB
# =====================================================

"""Tests du serveur local sans PDF client."""

from collections.abc import Iterator
from http.server import ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import threading
import time
import urllib.error
import urllib.request
import zipfile

import ezdxf
import pymupdf as fitz
import pytest

from ddlp_pdftodxf import web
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
    code, corps = _requete(serveur, "GET", "/licence")
    assert code == 200
    assert b"GNU AFFERO GENERAL PUBLIC LICENSE" in corps
    code, corps = _requete(serveur, "GET", "/notices")
    assert code == 200
    assert b"pymupdf" in corps.lower()
    code, corps = _requete(serveur, "GET", "/avertissement")
    assert code == 200
    assert "fourni sans garantie".encode() in corps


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
