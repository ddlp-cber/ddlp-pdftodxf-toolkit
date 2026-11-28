# =====================================================
# Fichier : test_updates.py
# Créé le : 2026-11-28
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-28
# Modifié par : Cyril Bertez
# Version : 1.0.0
# Modifications :
# - 2026-11-28 : Tests de la vérification de version (manifeste, cache de 24 h, échecs) - CB
# =====================================================

"""La vérification de version n'accepte qu'un lien https vers ddlp.ovh et ne bloque jamais l'application."""

from pathlib import Path

import pytest

from ddlp_pdftodxf import __version__, updates


def _suivante() -> str:
    majeur, mineur, correctif = map(int, __version__.split("."))
    return f"{majeur}.{mineur}.{correctif + 1}"


def test_version_plus_recente_signalee() -> None:
    manifeste = {"version": _suivante(), "url": "https://ddlp.ovh/downloads/pdftodxf-toolkit/setup.exe"}
    assert updates.lire_manifeste(manifeste) == manifeste


def test_meme_version_ou_plus_ancienne_donne_un_resultat_vide() -> None:
    assert updates.lire_manifeste({"version": __version__, "url": "https://ddlp.ovh/x"}) == {}
    assert updates.lire_manifeste({"version": "0.0.1", "url": "https://ddlp.ovh/x"}) == {}


@pytest.mark.parametrize(
    "manifeste",
    [
        None,
        [],
        {"version": "1.0", "url": "https://ddlp.ovh/x"},
        {"version": "99.0.0"},
        {"version": "99.0.0", "url": "http://ddlp.ovh/x"},
        {"version": "99.0.0", "url": "https://autre.example/x"},
        {"version": "99.0.0", "url": "https://ddlp.ovh.autre.example/x"},
    ],
)
def test_manifeste_invalide_refuse(manifeste: object) -> None:
    with pytest.raises(ValueError):
        updates.lire_manifeste(manifeste)


def test_controle_automatique_reutilise_le_resultat_du_jour(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    appels: list[int] = []

    def publie() -> dict[str, str]:
        appels.append(1)
        return {}

    monkeypatch.setattr(updates, "verifier_version", publie)
    verificateur = updates.VerificateurMiseAJour(tmp_path / "updates.json")
    assert verificateur.verifier(automatique=True) == {}
    assert verificateur.verifier(automatique=True) == {}
    assert len(appels) == 1
    assert verificateur.verifier() == {}
    assert len(appels) == 2


def test_etat_garde_d_une_session_a_l_autre(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    resultat = {"version": _suivante(), "url": "https://ddlp.ovh/x"}
    monkeypatch.setattr(updates, "verifier_version", lambda: resultat)
    updates.VerificateurMiseAJour(tmp_path / "updates.json").verifier(automatique=True)
    monkeypatch.setattr(updates, "verifier_version", lambda: pytest.fail("pas de nouvel appel réseau"))
    assert updates.VerificateurMiseAJour(tmp_path / "updates.json").verifier(automatique=True) == resultat


def test_echec_memorise_pour_les_controles_automatiques(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def hors_ligne() -> dict[str, str]:
        raise OSError("hors ligne")

    monkeypatch.setattr(updates, "verifier_version", hors_ligne)
    verificateur = updates.VerificateurMiseAJour(tmp_path / "updates.json")
    with pytest.raises(OSError):
        verificateur.verifier(automatique=True)
    monkeypatch.setattr(updates, "verifier_version", lambda: pytest.fail("pas de nouvel appel réseau"))
    with pytest.raises(OSError):
        verificateur.verifier(automatique=True)


def test_etat_corrompu_ignore(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    chemin = tmp_path / "updates.json"
    chemin.write_text("pas du json", encoding="utf-8")
    monkeypatch.setattr(updates, "verifier_version", lambda: {})
    assert updates.VerificateurMiseAJour(chemin).verifier(automatique=True) == {}
