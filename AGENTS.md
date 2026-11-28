# Consignes pour les agents

Ce dépôt est public (AGPL-3.0). Le README décrit le produit. Ici, seulement ce qu'il ne faut pas deviner.

## Fichiers à ne jamais ajouter

`samples/`, `tmp/`, `dist/`, `build/`, `tests/test_samples.py`, `tests/test_thones.py`, et `docs/` sauf `docs/ia/`.

`docs/ia/` est le corpus technique public. Le reste de `docs/` cite des PDF d'affaires et reste hors dépôt. Les tests qui tournent sans ces PDF sont `tests/test_web.py`, `tests/test_synthetique.py`, `tests/test_langues.py`, `tests/test_updates.py` et `tests/pdf_synthetiques.py`.

## Licence

Ne pas ajouter d'interdiction de copie ou de redistribution. L'adresse du code est `SOURCE_URL` dans `src/ddlp_pdftodxf/__init__.py`, dérivée de `__version__`. À chaque version livrée, le tag `vX.Y.Z` doit exister et les notices doivent porter cette adresse.

## Moteur

Refuser plutôt qu'inventer. Pas d'échelle, d'unité ou de calque devinés.

## Code

- Python : en-tête de fichier à chaque création ou modification. `logging`, pas `print`.
- CSV : séparateur `;`.
- Textes de l'interface : français par défaut, avec anglais, allemand et polonais (`langues.py`, sélecteur). Le moteur (familles de cartouche, mots photo, situation, façade) reste français.
- Si les dépendances changent, régénérer `src/ddlp_pdftodxf/legal/NOTICES.txt` avec `uv run python outils/generer_notices.py`, pas à la main.
