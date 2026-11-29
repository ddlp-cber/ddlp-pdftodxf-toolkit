# Consignes pour les agents

Ce dépôt est public (AGPL-3.0). Le README décrit le produit. Ici, seulement ce qu'il ne faut pas deviner.

## Règles communes DDLP

Consulter le [Global Toolkit](../ddlp-global-toolkit/README.md) en lecture seule.
Selon le changement, lire et appliquer les documents suivants avant de modifier
le code ou de préparer une livraison.

- Interface ou parcours utilisateur — [Charte graphique](../ddlp-global-toolkit/standards/charte-graphique.md)
- Architecture ou traitement à chaîner — [Cadre de développement](../ddlp-global-toolkit/standards/cadre-developpement.md)
- Construction ou distribution — [Guide de stack technique](../ddlp-global-toolkit/standards/stack-technique.md) et [Standard de livraison](../ddlp-global-toolkit/standards/livraison.md)
- Recette — [Checklist de livraison](../ddlp-global-toolkit/modeles/socle-documentaire/CHECKLIST_LIVRAISON.md)

Pour une interface, intégrer une copie identifiée des [variables CSS communes](../ddlp-global-toolkit/ressources/interface/variables.css)
aux ressources du projet et relever sa révision dans la checklist de livraison.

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
