# =====================================================
# Fichier : web.py
# Créé le : 2026-11-27
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.9.0
# Modifications :
# - 2026-11-29 : Routes /variables.css (charte commune embarquée) et /favicon.png, nom public DDLP pdf2dxf Toolkit - CB
# - 2026-11-28 : Route /mise-a-jour (recherche de version, application Windows) - CB
# - 2026-11-28 : Catalogue de langues, avertissement et historique traduits, langue du DXF sans échelle - CB
# - 2026-11-27 : Lien vers le code source de la version affichée, à côté de la licence - CB
# - 2026-11-27 : Enregistrement natif (callback save_export), route /rapport, route /historique - CB
# - 2026-11-27 : Calques du PDF listés dans le résumé de chaque planche - CB
# - 2026-11-27 : Export sans échelle sur demande explicite (champ sans_echelle de /exporter) - CB
# - 2026-11-27 : Routes /pdf/<session>.pdf (visionneuse) et /ouvrir (lecteur PDF par défaut, page extraite) - CB
# - 2026-11-27 : API générique (analyse des cotes, unité, source de l'échelle, zone du cartouche), route /avertissement - CB
# - 2026-11-27 : Verrou par session, purge des temporaires, verdict d'échelle, licence et notices - CB
# - 2026-11-27 : Interface locale de tri et de téléchargement DXF - CB
# - 2026-11-27 : Titre PDF 2 DXF, sans la ligne d'introduction - CB
# =====================================================

"""Interface locale : tri des planches et téléchargement des DXF.

Le PDF reste sur la machine. Le navigateur reçoit une archive des fichiers
produits ; le choix d'un dossier Windows viendra avec l'application installée.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import parse_qs, quote, urlsplit
import uuid
import webbrowser
import zipfile

import pymupdf as fitz

from ddlp_pdftodxf import SOURCE_URL, __version__
from ddlp_pdftodxf.export_dxf import ecrire_dxf
from ddlp_pdftodxf.langues import catalogue, langue_code
from ddlp_pdftodxf.planches import (
    Planche,
    analyser,
    auditer_pdf,
    charger_dessin,
    emprise_m,
    evaluer_verification,
    nom_dxf,
    slug,
)
from ddlp_pdftodxf.updates import VerificateurMiseAJour

ASSETS = Path(__file__).parent / "web_assets"
LEGAL = Path(__file__).parent / "legal"
MAX_PDF = 200 * 1024 * 1024
MAX_SESSIONS = 4
PREFIXE_TEMP = "pdftodxf-"
# Les dossiers temporaires laissés par une fermeture brutale sont purgés au démarrage suivant.
AGE_PURGE_S = 6 * 3600
logger = logging.getLogger("ddlp_pdftodxf.web")
# Langue de la requête en cours, lue par la boîte « Enregistrer sous » de l'application Windows.
_langue_fil = threading.local()

_SESSIONS: OrderedDict[str, Session] = OrderedDict()
_VERROU = threading.Lock()
_GESTIONNAIRES_CONSOLE: list[object] = []


@dataclass
class Session:
    nom: str
    chemin: Path
    dossier: Path
    planches: list[Planche]
    # Une seule opération à la fois sur le dessin d'une session : contrôle et export partagent les listes de la planche.
    verrou: threading.RLock = field(default_factory=threading.RLock)  # type: ignore[valid-type]


def purger_temporaires(maximum_s: float = AGE_PURGE_S, racine: Path | None = None) -> int:
    """Supprime les dossiers temporaires de l'application plus vieux que maximum_s secondes."""
    base = racine or Path(tempfile.gettempdir())
    limite = time.time() - maximum_s
    supprimes = 0
    try:
        candidats = list(base.glob(f"{PREFIXE_TEMP}*"))
    except OSError:
        return 0
    for dossier in candidats:
        try:
            if dossier.is_dir() and dossier.stat().st_mtime < limite:
                shutil.rmtree(dossier, ignore_errors=True)
                supprimes += 1
        except OSError:
            continue
    return supprimes


def _installer_arret_console() -> None:
    """Nettoie les copies de PDF aussi quand la fenêtre de console est fermée (Windows)."""
    if os.name != "nt":
        return
    try:
        import ctypes

        @ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_uint)
        def gestionnaire(evenement: int) -> int:
            # 2 = fermeture de la console, 5 = fermeture de session, 6 = arrêt de Windows.
            if evenement in (2, 5, 6):
                _fermer_sessions()
            return 0

        ctypes.windll.kernel32.SetConsoleCtrlHandler(gestionnaire, True)  # type: ignore[attr-defined]
        _GESTIONNAIRES_CONSOLE.append(gestionnaire)
    except (AttributeError, OSError):
        logger.warning("Nettoyage à la fermeture de la console indisponible.")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("ezdxf").setLevel(logging.WARNING)
    anciens = purger_temporaires()
    if anciens:
        logger.info("%s dossier(s) temporaire(s) ancien(s) supprimé(s).", anciens)
    _installer_arret_console()
    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{serveur.server_port}/"
    logger.info("DDLP pdf2dxf Toolkit : %s", url)
    logger.info("Fermez cette fenêtre pour arrêter l'application.")
    webbrowser.open(url)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        logger.info("Arrêt.")
    finally:
        serveur.server_close()
        _fermer_sessions()


class Handler(BaseHTTPRequestHandler):
    server: ThreadingHTTPServer

    def __init__(
        self,
        *args: object,
        save_export: Callable[[Path, str], str | None] | None = None,
        verificateur: VerificateurMiseAJour | None = None,
    ) -> None:
        # save_export(source, nom) ouvre « Enregistrer sous » (application Windows) et renvoie le nom
        # enregistré, ou None si l'utilisateur annule. Sans callback, le navigateur télécharge les fichiers.
        # verificateur active la recherche de mise à jour du pied de page (application Windows).
        # Les attributs sont posés avant super().__init__, qui traite la requête.
        self.save_export = save_export
        self.verificateur = verificateur
        super().__init__(*args)  # type: ignore[arg-type]

    def log_message(self, format: str, *args: object) -> None:
        logger.info(format, *args)

    def do_GET(self) -> None:
        chemin = urlsplit(self.path).path
        fichiers = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
            "/style.css": ("style.css", "text/css; charset=utf-8"),
            "/variables.css": ("variables.css", "text/css; charset=utf-8"),
            "/favicon.png": ("favicon.png", "image/png"),
        }
        ressource = fichiers.get(chemin)
        if ressource:
            contenu = (ASSETS / ressource[0]).read_bytes()
            if ressource[0] == "index.html":
                contenu = contenu.replace(b"__SOURCE_URL__", SOURCE_URL.encode())
                contenu = contenu.replace(b"__VERSION__", __version__.encode())
                attributs = b""
                if self.save_export is not None:
                    attributs += b" data-native-export"
                if self.verificateur is not None:
                    attributs += b" data-updates"
                if attributs:
                    contenu = contenu.replace(b'<html lang="fr">', b'<html lang="fr"' + attributs + b">")
            self._envoyer(200, contenu, ressource[1])
            return
        if chemin.startswith("/vignette/"):
            self._vignette(chemin)
            return
        if chemin.startswith("/pdf/"):
            self._pdf(chemin)
            return
        if chemin == "/textes.json":
            self._envoyer(200, json.dumps(catalogue(), ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return
        documents = {
            "/licence": "LICENSE",
            "/notices": "NOTICES",
            "/avertissement": "AVERTISSEMENT",
            "/historique": "CHANGELOG",
        }
        document = documents.get(chemin)
        if document:
            fichier = _fichier_legal(document, self._langue())
            if fichier.is_file():
                self._envoyer(200, fichier.read_bytes(), "text/plain; charset=utf-8")
                return
        self.send_error(404)

    def do_POST(self) -> None:
        if not self._origine_locale():
            self.send_error(403)
            return
        chemin = urlsplit(self.path).path
        try:
            if chemin == "/audit":
                self._audit()
            elif chemin == "/controle":
                self._controle()
            elif chemin == "/exporter":
                self._exporter()
            elif chemin == "/ouvrir":
                self._ouvrir()
            elif chemin == "/rapport" and self.save_export is not None:
                self._rapport()
            elif chemin == "/mise-a-jour" and self.verificateur is not None:
                self._mise_a_jour()
            else:
                self.send_error(404)
        except ValueError as exc:
            self._envoyer(400, _json({"error": str(exc)}), "application/json; charset=utf-8")
        except Exception:
            logger.exception("Traitement impossible (%s)", chemin)
            if chemin == "/audit":
                message = "Impossible de lire ce PDF. Vérifiez que le fichier n'est pas protégé."
            elif chemin == "/exporter":
                message = "L'enregistrement a échoué. Le détail est dans la fenêtre de l'application."
            elif chemin == "/ouvrir":
                message = "Impossible d'ouvrir cette page dans votre lecteur PDF. Utilisez « Voir » à la place."
            elif chemin == "/rapport":
                message = "L'enregistrement du rapport a échoué. Le détail est dans le journal de l'application."
            else:
                message = "Le contrôle de la page a échoué. Le détail est dans la fenêtre de l'application."
            self._envoyer(400, _json({"error": message}), "application/json; charset=utf-8")

    def _origine_locale(self) -> bool:
        return self.headers.get("Origin") == f"http://127.0.0.1:{self.server.server_port}"

    def _langue(self) -> str:
        """Langue demandée par l'interface : paramètre lang, sinon l'en-tête X-Langue."""
        brut = parse_qs(urlsplit(self.path).query).get("lang", [""])[0]
        return langue_code(brut or self.headers.get("X-Langue"))

    def _langue_export(self, demande: dict[str, object]) -> str:
        """Langue du texte écrit dans un DXF sans échelle. Sans champ, l'en-tête, sinon le français."""
        return langue_code(demande.get("langue") or self.headers.get("X-Langue"))

    def _audit(self) -> None:
        nom = _nom_pdf(self)
        contenu = self._lire_corps(MAX_PDF)
        if not contenu:
            raise ValueError("Le PDF est vide.")
        dossier = Path(tempfile.mkdtemp(prefix=PREFIXE_TEMP))
        chemin = dossier / "source.pdf"
        chemin.write_bytes(contenu)
        try:
            document = fitz.open(chemin)
            try:
                if document.needs_pass:
                    raise ValueError("Ce PDF est protégé et ne peut pas être lu.")
            finally:
                document.close()
            planches = auditer_pdf(chemin, nom)
        except Exception:
            shutil.rmtree(dossier, ignore_errors=True)
            raise
        pages = []
        for planche in planches:
            pages.append(_resume(planche, avec_controle=planche.decision == "garder"))
            _vider_dessin(planche)
        session = _ouvrir_session(nom, chemin, dossier, planches)
        logger.info("Audit %s : %s page(s)", nom, len(planches))
        self._envoyer(200, _json({"session": session, "fichier": nom, "pages": pages}), "application/json; charset=utf-8")

    def _controle(self) -> None:
        demande = _lire_json(self)
        session = _session(str(demande.get("session", "")))
        planche = _planche(session, _numero(demande.get("page")))
        if planche.echelle is None:
            raise ValueError("Échelle absente du cartouche. Cette page ne peut pas être exportée.")
        self._envoyer(200, _json(_controler(session, planche)), "application/json; charset=utf-8")

    def _exporter(self) -> None:
        demande = _lire_json(self)
        session = _session(str(demande.get("session", "")))
        numeros = demande.get("pages")
        if not isinstance(numeros, list) or not numeros:
            raise ValueError("Aucune planche à enregistrer.")
        vus: list[int] = []
        for brut in numeros:
            numero = _numero(brut)
            if numero not in vus:
                vus.append(numero)
        sans_echelle = _pages_sans_echelle(demande.get("sans_echelle"), vus)
        with session.verrou:
            retenues: list[Planche] = []
            try:
                for numero in vus:
                    planche = _planche(session, numero)
                    nom_planche = planche.identifiant or f"Page {planche.page}"
                    if numero in sans_echelle:
                        if not planche.sans_echelle_possible:
                            raise ValueError(f"{nom_planche} : export sans échelle impossible pour cette page.")
                        planche.sans_echelle = True
                    if planche.echelle_export is None:
                        raise ValueError(f"{nom_planche} : échelle absente, export refusé.")
                    charger_dessin(session.chemin, planche)
                    retenues.append(planche)
                    if not planche.segments and not planche.polylignes:
                        raise ValueError(f"{nom_planche} : aucun tracé vectoriel lu, export refusé.")
                archive, noms = _archive(retenues, self._langue_export(demande))
            finally:
                for planche in session.planches:
                    planche.sans_echelle = False
                for planche in retenues:
                    _vider_dessin(planche)
        radical = Path(session.nom).stem or "planches"
        nom_archive = f"{radical}-dxf.zip"
        logger.info("Export %s : %s", nom_archive, ", ".join(noms))
        if self.save_export is not None:
            self._enregistrer_natif(archive, nom_archive)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Length", str(len(archive)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Disposition", _disposition(nom_archive))
        self.end_headers()
        self.wfile.write(archive)

    def _rapport(self) -> None:
        """Enregistre le rapport CSV (application Windows : boîte « Enregistrer sous »)."""
        brut = parse_qs(urlsplit(self.path).query).get("name", ["rapport.csv"])[0]
        nom = Path(brut.replace("\\", "/")).name
        if not nom.lower().endswith(".csv"):
            raise ValueError("Un nom de rapport CSV est attendu.")
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "text/csv":
            raise ValueError("Demande invalide.")
        contenu = self._lire_corps(5 * 1024 * 1024)
        self._enregistrer_natif(contenu, nom)

    def _mise_a_jour(self) -> None:
        """Répond {} (à jour) ou {version, url}. Échec réseau ou manifeste invalide : 503, sans détail."""
        assert self.verificateur is not None
        automatique = parse_qs(urlsplit(self.path).query).get("auto") == ["1"]
        # Le corps de la requête, vide, est lu pour garder la connexion saine.
        try:
            taille = int(self.headers.get("Content-Length", "0") or 0)
        except ValueError:
            taille = 0
        if 0 < taille <= 1024:
            self.rfile.read(taille)
        try:
            resultat = self.verificateur.verifier(automatique=automatique)
        except (OSError, ValueError) as exc:
            logger.info("Vérification de version indisponible : %s", exc)
            self._envoyer(503, _json({"error": "Vérification indisponible."}), "application/json; charset=utf-8")
            return
        self._envoyer(200, _json(dict(resultat)), "application/json; charset=utf-8")

    def _enregistrer_natif(self, contenu: bytes, nom: str) -> None:
        """Passe le fichier au callback d'enregistrement et répond {fichier} ou {annule}."""
        assert self.save_export is not None
        dossier = Path(tempfile.mkdtemp(prefix=PREFIXE_TEMP))
        try:
            source = dossier / nom
            source.write_bytes(contenu)
            try:
                _langue_fil.code = self._langue()
                try:
                    enregistre = self.save_export(source, nom)
                finally:
                    _langue_fil.code = ""
            except OSError as exc:
                logger.exception("Enregistrement impossible (%s)", nom)
                raise ValueError("L'enregistrement a échoué. Vérifiez le dossier choisi, puis réessayez.") from exc
        finally:
            shutil.rmtree(dossier, ignore_errors=True)
        if enregistre is None:
            logger.info("Enregistrement annulé : %s", nom)
            reponse: dict[str, object] = {"annule": True}
        else:
            logger.info("Enregistré : %s", enregistre)
            reponse = {"fichier": enregistre}
        self._envoyer(200, _json(reponse), "application/json; charset=utf-8")

    def _pdf(self, chemin: str) -> None:
        """Sert le PDF de la session pour la visionneuse du navigateur (ancre #page=N côté client)."""
        morceaux = [morceau for morceau in chemin.split("/") if morceau]
        if len(morceaux) != 2 or not morceaux[1].endswith(".pdf"):
            self.send_error(404)
            return
        try:
            session = _session(morceaux[1][:-4])
            contenu = session.chemin.read_bytes()
        except (ValueError, OSError):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Disposition", f"inline; filename*=UTF-8''{quote(session.nom)}")
        self.end_headers()
        self.wfile.write(contenu)

    def _ouvrir(self) -> None:
        """Ouvre la page demandée, extraite en PDF d'une page, dans le lecteur PDF par défaut."""
        demande = _lire_json(self)
        session = _session(str(demande.get("session", "")))
        fichier = _extraire_page(session, _numero(demande.get("page")))
        try:
            _lancer_lecteur(fichier)
        except OSError as exc:
            raise ValueError("Aucune application PDF par défaut n'est installée sur cet ordinateur.") from exc
        logger.info("Ouverture dans le lecteur PDF : %s", fichier.name)
        self._envoyer(200, _json({"ouvert": fichier.name}), "application/json; charset=utf-8")

    def _vignette(self, chemin: str) -> None:
        morceaux = [morceau for morceau in chemin.split("/") if morceau]
        if len(morceaux) != 3 or morceaux[0] != "vignette" or not morceaux[2].endswith(".png"):
            self.send_error(404)
            return
        try:
            session = _session(morceaux[1])
            numero = int(morceaux[2][:-4])
            contenu = _png(session, numero)
        except (KeyError, ValueError):
            self.send_error(404)
            return
        self._envoyer(200, contenu, "image/png")

    def _lire_corps(self, maximum: int) -> bytes:
        try:
            taille = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Transfert incomplet.") from exc
        if taille <= 0:
            raise ValueError("Le PDF est vide.")
        if taille > maximum:
            raise ValueError("Ce PDF dépasse la taille acceptée (200 Mo).")
        morceaux: list[bytes] = []
        reste = taille
        while reste:
            bloc = self.rfile.read(min(1024 * 1024, reste))
            if not bloc:
                raise ValueError("Transfert du PDF incomplet.")
            morceaux.append(bloc)
            reste -= len(bloc)
        return b"".join(morceaux)

    def _envoyer(self, code: int, contenu: bytes, genre: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", genre)
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenu)


def _nom_pdf(handler: BaseHTTPRequestHandler) -> str:
    brut = parse_qs(urlsplit(handler.path).query).get("name", ["planches.pdf"])[0]
    nom = Path(brut.replace("\\", "/")).name
    if not nom.lower().endswith(".pdf"):
        raise ValueError("Un fichier PDF est attendu.")
    return nom


def _lire_json(handler: Handler) -> dict[str, object]:
    if handler.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
        raise ValueError("Demande invalide.")
    contenu = handler._lire_corps(1024 * 1024)
    try:
        demande = json.loads(contenu)
    except json.JSONDecodeError as exc:
        raise ValueError("Demande invalide.") from exc
    if not isinstance(demande, dict):
        raise ValueError("Demande invalide.")
    return demande


def _ouvrir_session(nom: str, chemin: Path, dossier: Path, planches: list[Planche]) -> str:
    with _VERROU:
        while len(_SESSIONS) >= MAX_SESSIONS:
            _ancienne, session = _SESSIONS.popitem(last=False)
            shutil.rmtree(session.dossier, ignore_errors=True)
        identifiant = uuid.uuid4().hex
        _SESSIONS[identifiant] = Session(nom=nom, chemin=chemin, dossier=dossier, planches=planches)
        return identifiant


def _fermer_sessions() -> None:
    with _VERROU:
        sessions = list(_SESSIONS.values())
        _SESSIONS.clear()
    for session in sessions:
        shutil.rmtree(session.dossier, ignore_errors=True)


def _session(identifiant: str) -> Session:
    with _VERROU:
        try:
            return _SESSIONS[identifiant]
        except KeyError as exc:
            raise ValueError("Cette lecture n'est plus disponible. Ouvrez à nouveau le PDF.") from exc


def _planche(session: Session, page: int) -> Planche:
    for planche in session.planches:
        if planche.page == page:
            return planche
    raise ValueError(f"Page {page} absente du PDF.")


def _pages_sans_echelle(brut: object, demandees: list[int]) -> set[int]:
    """Pages dont l'utilisateur a explicitement demandé l'export sans échelle (parmi celles exportées)."""
    if brut is None:
        return set()
    if not isinstance(brut, list):
        raise ValueError("Demande invalide.")
    pages = {_numero(valeur) for valeur in brut}
    if not pages <= set(demandees):
        raise ValueError("Demande invalide.")
    return pages


def _numero(valeur: object) -> int:
    if type(valeur) is not int or valeur < 1:
        raise ValueError("Numéro de page invalide.")
    return valeur


def _resume(planche: Planche, *, avec_controle: bool) -> dict[str, object]:
    resume: dict[str, object] = {
        "page": planche.page,
        "identifiant": planche.identifiant,
        "titre": planche.titre,
        "echelle": planche.echelle,
        "echelles_lues": list(planche.echelles_lues),
        "couverture_image": round(planche.couverture_image, 4),
        "decision": planche.decision,
        "raison": planche.raison,
        "limite": planche.limite if avec_controle else "",
        "fichier_dxf": nom_dxf(planche, False),
        "sans_echelle_possible": planche.sans_echelle_possible,
        "fichier_dxf_sans_echelle": nom_dxf(planche, True) if planche.sans_echelle_possible else "",
        "format_papier": planche.format_papier,
        "echelle_source": planche.echelle_source,
        "cartouche": _cartouche_json(planche),
        "calques_pdf": list(planche.calques_pdf),
        "unite_cotes": None,
        "cotes_ok": None,
        "cotes_lues": None,
        "cotes_sans_trait": None,
        "emprise_m": None,
        "verification_etat": None,
        "verification_message": "",
        "alertes": [],
        "informations": [],
    }
    if avec_controle and planche.echelle is not None:
        resume.update(_mesures(planche))
    return resume


def _cartouche_json(planche: Planche) -> dict[str, object] | None:
    """Zone du cartouche en part de la page (0 à 1), pour la surimpression sur la miniature."""
    if planche.cartouche_zone is None:
        return None
    x0, y0, x1, y1 = planche.cartouche_zone
    return {
        "zone": [
            round(x0 / planche.largeur_pt, 4),
            round(y0 / planche.hauteur_pt, 4),
            round(x1 / planche.largeur_pt, 4),
            round(y1 / planche.hauteur_pt, 4),
        ],
        "delimite": planche.cartouche_delimite,
    }


def _controler(session: Session, planche: Planche) -> dict[str, object]:
    with session.verrou:
        try:
            charger_dessin(session.chemin, planche)
            mesures = _mesures(planche)
        finally:
            _vider_dessin(planche)
    return {"page": planche.page, **mesures}


def _mesures(planche: Planche) -> dict[str, object]:
    analyse = analyser(planche)
    emprise = emprise_m(planche)
    verdict = evaluer_verification(planche, analyse)
    return {
        "limite": planche.limite,
        "cotes_ok": analyse.ok,
        "cotes_lues": analyse.lues,
        "cotes_sans_trait": [valeur for _contenu, valeur, etat in analyse.resultats if etat != "ok"],
        "unite_cotes": analyse.unite,
        "emprise_m": None if emprise is None else [round(emprise[0], 1), round(emprise[1], 1)],
        "verification_etat": verdict.etat,
        "verification_message": verdict.message,
        "alertes": list(verdict.alertes),
        "informations": list(verdict.informations),
    }


def _vider_dessin(planche: Planche) -> None:
    planche.segments.clear()
    planche.polylignes.clear()
    planche.textes.clear()


def _extraire_page(session: Session, numero: int) -> Path:
    """PDF d'une seule page, nommé d'après le fichier source, pour l'ouvrir à la bonne planche."""
    _planche(session, numero)
    dossier = session.dossier / "lecteur"
    dossier.mkdir(exist_ok=True)
    radical = slug(Path(session.nom).stem)
    destination = dossier / f"{radical}_page{numero:02d}.pdf"
    if not destination.is_file():
        source = fitz.open(session.chemin)
        try:
            extrait = fitz.open()
            try:
                extrait.insert_pdf(source, from_page=numero - 1, to_page=numero - 1)
                extrait.save(destination)
            finally:
                extrait.close()
        finally:
            source.close()
    return destination


def _lancer_lecteur(chemin: Path) -> None:
    """Ouvre le fichier avec l'application associée aux PDF du système."""
    if os.name == "nt":
        os.startfile(chemin)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(chemin)])
    else:
        subprocess.Popen(["xdg-open", str(chemin)])


def _png(session: Session, page: int) -> bytes:
    cache = session.dossier / f"{page}.png"
    if cache.is_file():
        return cache.read_bytes()
    document = fitz.open(session.chemin)
    try:
        if document.needs_pass or page < 1 or page > document.page_count:
            raise ValueError("Page absente.")
        pixmap = document[page - 1].get_pixmap(matrix=fitz.Matrix(0.3, 0.3), alpha=False)
        contenu = pixmap.tobytes("png")
    finally:
        document.close()
    cache.write_bytes(contenu)
    return contenu


def langue_du_fil() -> str:
    """Langue de la requête qui enregistre, pour le libellé de la boîte de dialogue Windows."""
    return langue_code(getattr(_langue_fil, "code", ""))


def _fichier_legal(nom: str, langue: str) -> Path:
    """Avertissement et historique existent en quatre langues. Licence et notices restent uniques."""
    if langue != "fr" and nom in {"AVERTISSEMENT", "CHANGELOG"}:
        traduit = LEGAL / f"{nom}.{langue}.txt"
        if traduit.is_file():
            return traduit
    return LEGAL / f"{nom}.txt"


def _archive(planches: list[Planche], langue: str = "fr") -> tuple[bytes, list[str]]:
    tampon = io.BytesIO()
    noms: list[str] = []
    vus: dict[str, int] = {}
    with zipfile.ZipFile(tampon, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for planche in planches:
            nom = nom_dxf(planche)
            compte = vus.get(nom, 0) + 1
            vus[nom] = compte
            if compte > 1:
                radical, extension = nom.rsplit(".", 1)
                nom = f"{radical}-{compte}.{extension}"
            destination = Path(tempfile.mkdtemp(prefix="pdftodxf-dxf-")) / nom
            try:
                ecrire_dxf(planche, destination, langue)
                archive.write(destination, nom)
            finally:
                shutil.rmtree(destination.parent, ignore_errors=True)
            noms.append(nom)
    return tampon.getvalue(), noms


def _disposition(nom: str) -> str:
    secours = "planches-dxf.zip"
    return f"attachment; filename=\"{secours}\"; filename*=UTF-8''{quote(nom)}"


def _json(valeur: dict[str, object]) -> bytes:
    return json.dumps(valeur, ensure_ascii=False).encode("utf-8")


if __name__ == "__main__":
    main()
