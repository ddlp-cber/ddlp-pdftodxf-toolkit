# ddlp-pdftodxf

**DDLP pdf2dxf Toolkit** : conversion de planches PDF architecte vers DXF en millimètres bâtiment. Le paquet Python, les commandes (`pdftodxf`, `pdftodxf-essai`, `pdftodxf-app`) et l'exécutable gardent leurs noms techniques d'origine.

L'interface embarque une copie identifiée de la charte graphique commune (`src/ddlp_pdftodxf/web_assets/variables.css`, révision indiquée sur sa première ligne et relevée dans `CHECKLIST_LIVRAISON.md`).

```text
uv sync
uv run pytest
uv run pdftodxf
uv run pdftodxf-essai
uv run python outils/generer_notices.py
```

Le dossier `src/ddlp_pdftodxf/legal/` contient aussi `CHANGELOG.txt` (historique des versions, accessible depuis l'interface).

## Application Windows (fenêtre WebView2)

```text
powershell -NoProfile -ExecutionPolicy Bypass -File packaging/windows/build.ps1
```

Le script construit, avec PyInstaller, le dossier `dist/windows/DDLP-PDFtoDXF-Toolkit/` (exécutable `DDLP-PDFtoDXF-Toolkit.exe`) dans un environnement isolé `build/venv-windows` ; le `.venv` de développement n'est pas touché. Il régénère d'abord `src/ddlp_pdftodxf/legal/NOTICES.txt` avec `--livrable` (pywebview, Python, outils de construction et Inno Setup compris) et recopie licence, notices, historique et avertissement à la racine du dossier. Il compile ensuite l'installateur `dist/windows/DDLP-PDFtoDXF-Toolkit-<version>-Windows-x64-Setup.exe` avec `packaging/windows/setup.iss` (installation sans droits administrateur dans `%LOCALAPPDATA%\Programs`, licence AGPL affichée, contrôle de WebView2, quatre langues d'installateur : français, anglais, allemand, polonais). L'interface propose les mêmes quatre langues, français par défaut. Les libellés du cartouche restent lus en français ; une échelle unique écrite `1:n` est reconnue quelle que soit la langue du plan.

Options : `-BundleOnly` s'arrête au dossier (Inno Setup n'est alors pas nécessaire) ; `-IsccPath` indique un autre `ISCC.exe` (par défaut `C:\Program Files\Inno Setup 7\ISCC.exe`). Prérequis : `uv`, Inno Setup 7 et, pour exécuter l'application, Microsoft Edge WebView2. La version vient de `__version__` (`src/ddlp_pdftodxf/__init__.py`).

Dans cette fenêtre, l'archive des DXF et le rapport CSV s'enregistrent par la boîte « Enregistrer sous » de Windows. Le journal est écrit dans `%LOCALAPPDATA%\DDLP\PDF 2 DXF Toolkit\journal.log` (le dossier de données garde l'ancien nom du produit, pour que la mise à niveau retrouve le journal et l'état des mises à jour). Le pied de page propose « Rechercher une mise à jour » : l'application lit `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` (contrôle automatique au plus une fois par 24 h, résultat gardé dans `updates.json` du même dossier). Le manifeste est un fichier `{"version": "X.Y.Z", "url": "https://ddlp.ovh/..."}` à publier à chaque livraison ; seul un lien `https` vers `ddlp.ovh` est accepté, rien n'est téléchargé ni installé automatiquement. Tant que le manifeste n'est pas publié, la recherche répond « Vérification indisponible pour le moment ». Pour lancer la fenêtre sans construire : `uv run --group windows-build pdftodxf-app`. Pour régénérer l'icône : `uv run python packaging/windows/generer_icone.py`.

## Navigateur et recette

`pdftodxf` ouvre l'interface dans le navigateur. Le PDF reste sur la machine ; les DXF sont téléchargés dans une archive. `pdftodxf-essai` reste l'outil de recette : le rapport est écrit dans `tmp/essais/rapport.csv` (séparateur point-virgule).

## Regarder une planche avant de décider

Chaque carte propose deux boutons à côté de Garder et Écarter :

- **Voir** ouvre le PDF dans un nouvel onglet du navigateur, à la page de la planche ;
- **Ouvrir dans mon lecteur PDF** extrait la page en PDF d'une page (copie temporaire, le PDF source reste intact) et l'ouvre avec l'application PDF par défaut du poste.

## Principe : refuser plutôt que deviner

Outil interne DDLP partagé tel quel (voir `src/ddlp_pdftodxf/legal/AVERTISSEMENT.txt`, aussi accessible depuis l'interface). Il vise des PDF vectoriels « bien faits » et préfère ne rien convertir plutôt que produire un DXF faux :

- l'échelle se lit dans le cartouche (libellé « Echelle »), repéré automatiquement, bandeau ou panneau latéral ; à défaut une échelle unique écrite `1:n` dans le dessin, signalée ;
- seules les échelles de bâtiment sont admises (1:1, 1:2, 1:5, 1:10, 1:20, 1:25, 1:50, 1:100, 1:200, 1:250, 1:500) ; `1:1,54` n'est jamais lu comme 1:1 ;
- plusieurs échelles différentes sur la page, aucune échelle ou aucun texte lisible (texte vectorisé) : la page n'est pas convertie ;
- aucune échelle ni unité ne se saisit à la main ; une page vectorielle dont seule l'échelle manque peut, sur demande explicite (bouton « Convertir sans échelle »), être exportée à l'échelle du papier (1:1, mm) : fichier suffixé `_SANS-ECHELLE`, texte d'avertissement sur le calque `AVERTISSEMENT`, échelle à régler dans la CAO ;
- le contenu du cartouche est conservé dans le DXF (calque `CARTOUCHE` si le PDF n'a pas de calques nommés) ; les pages tournées (rotation 90 ou 270) sont gérées.

## Calques et attributs : le DXF reste fidèle au PDF

L'outil transforme le PDF en DXF sans modifier la géométrie et sans trier à la place de l'auteur du PDF :

- **PDF avec calques nommés** (Archicad, Revit...) : le DXF reprend ces calques à l'identique (`Structure - Dalles`, `Annotations - Plan masse`...). Aucun calque n'est ajouté par l'outil. Les éléments que le PDF ne rattache à aucun calque (souvent le cartouche) vont sur le calque `0`. Les caractères interdits en DXF (`<>/\":;?*|=`) sont remplacés par `_` (`Annotations - 1/100` devient `Annotations - 1_100`).
- **PDF sans calque nommé** : calques de l'outil `GEO`, `REMPLI` (contours des formes remplies), `CARTOUCHE`, `COTE`, `NIVEAU` et `TEXTE`.
- **Attributs conservés** : couleur de chaque trait, épaisseur de trait (épaisseur de ligne DXF, valeur normalisée la plus proche), pointillés (types de ligne `PDF_...`), couleur de chaque texte.
- **Aucune fusion abusive** : deux traits superposés ne sont fusionnés que s'ils sont identiques par le calque, la couleur, l'épaisseur et les pointillés.
- **Non repris** : le remplissage des formes (seul le contour est exporté), la police des textes, les opacités, la phase des pointillés. Tous les calques du PDF sont exportés, y compris ceux qui seraient masqués à l'écran (rien n'est écarté silencieusement).

## Vérifier un DXF avant de s'en servir

Chaque planche gardée reçoit un verdict d'échelle :

L'unité des cotes (mm, cm ou m) n'est pas supposée : elle est déduite des cotes qui retrouvent un trait voisin de la bonne longueur, et n'est retenue que si elle domine nettement (au moins trois fois la suivante). Sinon la planche est « non vérifiée ».

- **Vérifiée** : toutes les cotes chiffrées lues correspondent à un trait du DXF.
- **Partiellement vérifiée** : au moins la moitié des cotes correspondent (cotes chaînées possibles).
- **Suspecte** : moins de la moitié des cotes correspondent ; l'échelle ou l'unité est peut-être fausse.
- **Non vérifiée** : aucune cote lue, ou unité des cotes indéterminée. Mesurez une dimension connue dans la CAO.

L'échelle du cartouche suppose un PDF imprimé à 100 %. Un format de page hors A0 à A3 est signalé.

Les formes remplies sans contour sont exportées en contour (calque `REMPLI`, ou calque du PDF quand il existe). Le remplissage lui-même n'est pas repris.

## Licence

Ce logiciel est publié sous licence GNU Affero General Public License v3.0 (voir `LICENSE`), car il utilise PyMuPDF, lui-même sous AGPL-3.0. Le code source de la version 0.5.0 est disponible à l'adresse https://github.com/ddlp-cber/ddlp-pdftodxf-toolkit/tree/v0.5.0. Les composants tiers et leurs licences sont listés dans `src/ddlp_pdftodxf/legal/NOTICES.txt` (régénéré par `outils/generer_notices.py`) et accessibles depuis l'interface.

Les PDF d'essai de `samples/` proviennent d'une affaire cliente et ne sont pas publiés.
