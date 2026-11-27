# ddlp-pdftodxf

Conversion de planches PDF architecte vers DXF en millimètres bâtiment.

```text
uv sync
uv run pytest
uv run pdftodxf
uv run pdftodxf-essai
uv run python outils/generer_notices.py
```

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

Ce logiciel est publié sous licence GNU Affero General Public License v3.0 (voir `LICENSE`), car il utilise PyMuPDF, lui-même sous AGPL-3.0. Quiconque reçoit le logiciel peut obtenir son code source. Les composants tiers et leurs licences sont listés dans `src/ddlp_pdftodxf/legal/NOTICES.txt` (régénéré par `outils/generer_notices.py`) et accessibles depuis l'interface.

Les PDF d'essai de `samples/` proviennent d'une affaire cliente et ne sont pas publiés.
