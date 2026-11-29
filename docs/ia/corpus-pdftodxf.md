# DDLP pdf2dxf Toolkit · Corpus technique · v0.5.1

Outil : DDLP pdf2dxf Toolkit (ancien nom : PDF 2 DXF Toolkit, repris tel quel dans le dossier de données `%LOCALAPPDATA%\DDLP\PDF 2 DXF Toolkit`). Paquet Python : `ddlp-pdftodxf`. Version du produit : `0.5.1` (`__version__` dans `src/ddlp_pdftodxf/__init__.py`). Édition : outil interne DDLP, licence GNU AGPL-3.0. Révision du code : tag `v0.5.1`. Le commit `0167210` (2026-11-29) ne contenait pas le lien NotebookLM. Ce corpus décrit la 0.5.1 avec ce lien. Tags distants : `v0.3.0`, `v0.4.0`, `v0.5.0` et `v0.5.1`. Statut de distribution : `CHANGELOG.txt` qualifie la 0.5.1 de « préparation locale, non distribuée ». Le manifeste `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` a répondu HTTP 404 le 2026-11-29. Aucune release GitHub n’était publiée à cette date. L’installateur construit pour cette version se nomme `DDLP-PDFtoDXF-Toolkit-0.5.1-Windows-x64-Setup.exe`. Le canal de téléchargement est inactif. Adresse de code dérivée : `SOURCE_URL` = `https://github.com/ddlp-cber/ddlp-pdftodxf-toolkit/tree/v0.5.1`. Charte graphique embarquée : révision `1.2.0` (`web_assets/variables.css`, copie identique à celle du Global Toolkit).

Alias attestés : `pdftodxf` (script navigateur), `pdftodxf-essai` (recette), `pdftodxf-app` (fenêtre Windows), titre de fenêtre `DDLP pdf2dxf Toolkit`, exécutable `DDLP-PDFtoDXF-Toolkit.exe`.

Sigles : DXF, format de dessin ; PDF, document source ; CAO, logiciel de dessin destinataire ; AGPL-3.0, licence du paquet (GNU Affero General Public License v3.0), retenue parce que PyMuPDF est sous AGPL-3.0 (`README.md`). CSV : fichier de rapport, séparateur `;`.

Sources croisées : `docs/ia/guide-utilisateur.md`, `README.md`, `AGENTS.md`, `pyproject.toml`, `src/ddlp_pdftodxf/` (`planches.py`, `cartouche.py`, `cotes.py`, `export_dxf.py`, `web.py`, `desktop.py`, `essai.py`, `langues.py`, `updates.py`), `src/ddlp_pdftodxf/web_assets/` (`app.js`, `index.html`, `style.css`, `variables.css`, `favicon.png`), `src/ddlp_pdftodxf/legal/` (`AVERTISSEMENT*.txt`, `CHANGELOG*.txt`), `packaging/windows/build.ps1`, `packaging/windows/setup.iss`, `tests/test_synthetique.py`, `tests/test_web.py`, `tests/test_langues.py`, `tests/test_updates.py`, `tests/pdf_synthetiques.py`. Exécution de ces quatre fichiers de test avec `uv run pytest -q` le 2026-11-29 : 94 réussis.

Divergences et points à confirmer :

- `CHANGELOG.txt` (et ses traductions) qualifie encore les versions 0.2.0 à 0.5.1 de « préparation locale, non distribuée », alors que les tags `v0.3.0` et `v0.4.0` existent sur le dépôt distant. Les tags de code existent, y compris `v0.5.1`. Le canal de téléchargement reste inactif : manifeste HTTP 404 le 2026-11-29, aucune release GitHub. La 0.5.1 garde le statut « préparation locale, non distribuée ».
- Choix assumés, hors règle « pas de valeur devinée » prise au sens strict : l'unité des cotes est déduite des traits voisins (section 9, refus si elle ne domine pas d'au moins trois fois) ; les calques d'outil `GEO`, `REMPLI`, `CARTOUCHE`, `COTE`, `NIVEAU`, `TEXTE` sont attribués par analyse quand le PDF n'a aucun calque nommé (section 8). Ces deux comportements sont acceptés par le propriétaire du produit (2026-11-29) et ne changent pas dans la 0.5.x.
- Le manifeste de mise à jour `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` a répondu HTTP 404 le 2026-11-29. `README.md` indique que la recherche répond « Vérification indisponible pour le moment » tant qu’il n’est pas publié.

Changements de la 0.5.0 à la 0.5.1 : le contrôle automatique de mise à jour affiche son résultat (`app.js`, `verifierMiseAJour`). Rien d'autre.

Changements de la 0.4.0 à la 0.5.0 (`CHANGELOG.txt`, diff des sources) : nom public `DDLP pdf2dxf Toolkit` (interface, fenêtre, installateur, raccourcis, documents ; `AppId`, commandes, nom de l'exécutable et dossier de données inchangés), charte graphique commune 1.2.0 embarquée (`variables.css`, aliases locaux dans `style.css`, trait de marque orange incliné à −60°, liséré d'avertissement `--ddlp-warning`, bordure des champs, favicon, pied de page de la charte : « Un outil DDLP Lab » et « Parler d'un besoin d'automatisation » en liens vers `ddlp.ovh`, clé `credit.contact` ; la mention « Développé par … » (`credit.auteur`) est supprimée), propriétés Windows de l'exécutable (`--version-file` de PyInstaller : produit, éditeur DDLP Lab, version). `setup.iss` retire les anciens raccourcis `PDF 2 DXF Toolkit` à la mise à niveau. Le moteur de lecture n'a pas changé.

Changements de la 0.3.0 à la 0.4.0 (`CHANGELOG.txt`, diff des sources) : interface en quatre langues (section 12), recherche de mise à jour (section 13), avertissement d’usage et historique traduits, texte d’avertissement du DXF sans échelle dans la langue choisie, libellé de la boîte « Enregistrer sous » dans la langue choisie. Le moteur de lecture (`planches.py`, `cartouche.py`, `cotes.py`) n’a pas changé entre ces deux versions.

## 1. Rôle et refus

DDLP pdf2dxf Toolkit lit un PDF vectoriel non protégé sur la machine de l’utilisateur et produit des DXF en millimètres. Il ne saisit pas d’échelle, d’unité ni de calque à la main. Si l’échelle n’est pas certaine, la page n’est pas convertie, sauf l’export sans échelle décrit plus bas (`planches._decider`, `AVERTISSEMENT.txt`).

Entrée : un PDF. Sortie d’une page gardée : un DXF R2010, unité millimètre (`export_dxf.ecrire_dxf`). Sortie d’une page écartée : aucun DXF, une raison textuelle sur la planche.

Langues de l’interface : français (défaut), anglais, allemand, polonais. Le moteur de lecture reste français : familles de libellés du cartouche, mots `photo`, `insertion`, `situation`, `façade` (`AGENTS.md`).

Non repris, attesté par `README.md` et le code : remplissage des formes (seul le contour part), police des textes, opacités, phase des pointillés, images. Les courbes de Bézier sont aplaties en polylignes (`planches._aplatir_bezier`, pas de 8). Tous les calques nommés du PDF sont exportés, y compris ceux masqués à l’écran (`README.md`).

## 2. Points d’entrée

| Entrée | Symbole | Effet |
| --- | --- | --- |
| `uv run pdftodxf` | `web.main` | Serveur HTTP sur `127.0.0.1`, port choisi par le système, navigateur ouvert. Pas de recherche de mise à jour |
| `uv run pdftodxf-essai` | `essai.main` | Audit des PDF et DXF des planches dont la décision automatique est `garder` |
| `uv run --group windows-build pdftodxf-app` | `desktop.main` | Même serveur, fenêtre WebView2, enregistrement par boîte « Enregistrer sous », recherche de mise à jour |
| `packaging/windows/build.ps1` | script PowerShell | Dossier PyInstaller puis installateur Inno Setup 7 |

Python exigé : `>=3.13` (`pyproject.toml`). Dépendances d’exécution : `ezdxf>=1.4.5`, `pymupdf>=1.25.3,<2`. Groupe `dev` : `pytest>=9.2.0`. Groupe `windows-build`, seulement `win32` : `pyinstaller>=6.20,<7`, `pywebview>=6.2,<7`.

Le PDF n’est pas envoyé sur Internet et n’est pas modifié (`AVERTISSEMENT.txt`, message d’interface « Le PDF source n’a pas été modifié »). Seule la recherche de mise à jour de l’application Windows contacte un serveur, et sans envoyer de PDF (section 13).

## 3. Enchaînement d’une page

`auditer_pdf` ouvre le PDF avec PyMuPDF (`fitz`) et appelle `_auditer_page` pour chaque page. La géométrie exportable n’est chargée que si `_decider` renvoie `garder`. `charger_dessin` recharge ensuite une page précise, y compris si le tri automatique l’avait écartée.

```mermaid
flowchart TD
  pdf[PDF] --> auditer[auditer_pdf]
  auditer --> page[_auditer_page]
  page --> textes[_textes_bruts]
  page --> dessins[get_drawings]
  dessins --> traits[_traits_longs]
  textes --> cartouche[lire_cartouche]
  traits --> cartouche
  textes --> echelle[lire_echelle]
  page --> images[_images]
  cartouche --> decider[_decider]
  echelle --> decider
  images --> decider
  decider -->|garder| geometrie[_geometrie et _textes_dessin]
  decider -->|ecarter| vide[Planche sans segments]
  geometrie --> planche[Planche]
  vide --> planche
```

Relations : `auditer_pdf` transmet le chemin du PDF à `_auditer_page`, une fois par page. `_auditer_page` transmet les lignes de texte et les traits longs à `lire_cartouche`, et les lignes de texte à `lire_echelle`. `_decider` reçoit le nombre de tracés, la couverture d’image, le titre du cartouche, le résultat d’échelle et le nombre de textes. Branche `garder` : `_geometrie` et `_textes_dessin` remplissent `Planche.segments`, `polylignes` et `textes`. Branche `ecarter` : ces listes restent vides ; `echelle`, `raison` et `sans_echelle_possible` sont quand même renseignés.

Repère interne : origine en haut à gauche de la page affichée, Y vers le bas (`cartouche.py`). La rotation de page est appliquée par `page.rotation_matrix` avant lecture des textes et des traits. L’export inverse Y : `vers_mm` calcule `x_mm = x_pt * PT_VERS_MM * echelle` et `y_mm = (hauteur_pt - y_pt) * PT_VERS_MM * echelle`. `PT_VERS_MM` = `25.4 / 72` (`cotes.py`).

## 4. Décision garder ou écarter

`_decider` s’arrête à la première condition vraie. Les seuils sont des constantes de `planches.py`.

| Ordre | Condition | Décision | Raison |
| --- | --- | --- | --- |
| 1 | `nb_traits` < `TRACES_MIN` (30) | `ecarter` | peu de tracés vectoriels : page de garde, photographies ou texte seul |
| 2 | couverture d’image ≥ `COUVERTURE_IMAGE_MAX` (0,25) | `ecarter` | fond cartographique ou image couvrant une grande part de la page, hors dessin vectoriel |
| 3 | le titre en minuscules contient `photo` ou `insertion` | `ecarter` | photographies, pas de géométrie à vectoriser |
| 4 | le titre en minuscules contient `situation` | `ecarter` | plan de situation : fond cartographique, hors modèle bâtiment |
| 5 | `nb_textes` = 0 | `ecarter` | aucun texte lisible (texte vectorisé ou export sans cartouche) : échelle impossible à lire, page non convertie |
| 6 | `echelle.valeur` vide et `echelle.motif` = `ambigue` | `ecarter` | plusieurs échelles sur la page (jetons lus) : échelle non certaine, page non convertie |
| 7 | `echelle.valeur` vide | `ecarter` | échelle absente ou illisible, avec « (lu : …) » si des jetons ont été lus : page non convertie |
| 8 | `echelle.valeur` entier admis | `garder` | planche vectorielle au 1:n (échelle lue près du libellé du cartouche, ou dans le dessin) |

```mermaid
flowchart TD
  debut[Page] --> traces{moins de 30 traces}
  traces -->|oui| e1[ecarter peu de traces]
  traces -->|non| image{couverture image au moins 0,25}
  image -->|oui| e2[ecarter image]
  image -->|non| photo{titre photo ou insertion}
  photo -->|oui| e3[ecarter photographies]
  photo -->|non| situation{titre situation}
  situation -->|oui| e4[ecarter situation]
  situation -->|non| textes{zero texte}
  textes -->|oui| e5[ecarter texte illisible]
  textes -->|non| echelle{valeur d echelle}
  echelle -->|vide et ambigue| e6[ecarter plusieurs echelles]
  echelle -->|vide| e7[ecarter echelle absente]
  echelle -->|entier| garder[garder]
```

La couverture d’image est la somme des aires des boîtes d’images divisée par l’aire de la page (`_images`). Le nombre de tracés est `len(page.get_drawings())`, pas le nombre de segments exportés.

`limite`, renseignée seulement si la décision automatique est `garder` (`_auditer_page`) : si le titre contient ` et `, texte « deux vues sur la meme planche, exportees ensemble » ; si le titre contient `façade` ou `facade`, texte « plusieurs facades sur la meme planche, exportees ensemble ». Ces limites n’empêchent pas l’export. Les accents manquent dans ces deux chaînes du code.

Le tri affiché est une proposition. L’interface peut passer une page de `ecarter` à `garder` (`app.js`, `choisir`). L’export HTTP ne rappelle pas `_decider`. Il exige `Planche.echelle_export` et au moins un segment ou une polyligne (`web._exporter`). Une page « situation » qui possède déjà une échelle lue peut donc être exportée si l’utilisateur la garde. Une page gardée sans échelle retenue, et sans export sans échelle activé, n’est pas exportée : l’interface affiche « Échelle absente du cartouche. Cette page n’est pas exportée pour l’instant. » Si le bouton sans échelle est proposé, la suite est « Pour l’exporter malgré tout, cliquez sur « Convertir sans échelle » ci-dessus ; sinon elle sera ignorée. » Sinon la suite est « Aucune échelle n’est inventée. »

## 5. Cartouche

`lire_cartouche` (`cartouche.py`) ne connaît pas de gabarit de cabinet. Un libellé est reconnu après `normaliser` : minuscules, sans accent, sans espace ni ponctuation. Au moins trois familles distinctes sont exigées, dans le groupe de libellés le plus riche. Sinon `Cartouche()` vide : pas de zone, pas de titre, pas d’identifiant. Les formes reconnues sont françaises : un plan dont les libellés sont dans une autre langue n’a pas de cartouche lu (section 12).

Familles et formes normalisées (`_FAMILLES`) :

| Famille | Formes reconnues |
| --- | --- |
| echelle | echelle, ech, echelles |
| titre | titre, titredeplan, titreduplan, intitule |
| plan | ndeplan, nodeplan, numerodeplan, nplan, numeroduplan, ndeplanche, nodeplanche, planchen, planche, nrdeplan, plann, noplan |
| projet | ndeprojet, nduprojet, nrduprojet, nrdeprojet, numeroduprojet, nodeprojet, noduprojet |
| date | date, datedeplan |
| objet | objet |
| maitre_ouvrage | maitredouvrage, maitredelouvrage, maitreduvrage, moa |
| architecte | architecte, architectes |
| phase | phasedeprojet, phaseduprojet, phase |
| adresse | adresseduprojet, adressedeprojet |
| signatures | signatures, signature |
| modifications | modifications, modification, indice, indices, revision, revisions |
| administration | administration |
| references | referencescadastrales |
| telephone | telephone, tel |
| dessine | dessine, dessinepar, dessinateur |
| format | format |

Regroupement (`_meilleur_groupe`) : deux libellés sont liés si leur distance est ≤ `0,12` fois le plus grand côté de la page, ou s’ils sont alignés. Alignement : même bas de boîte à 3 pt près et distance ≤ `ALIGNEMENT_MAX` (0,4) fois la largeur, ou même gauche à 3 pt près et distance ≤ 0,4 fois la hauteur. Le groupe retenu maximise le nombre de familles, puis le nombre de libellés.

Zone (`_zone`) : bande collée à un bord. Le bord candidat est le plus proche de l’union des libellés, et seulement si cet écart est ≤ 15 % de la dimension perpendiculaire. Surface maximale `SURFACE_MAX` = 0,45 de la page. Au moins 80 % des boîtes de libellés doivent avoir leur centre dans la zone. Parmi les candidates, priorité au cartouche délimité par des traits, puis à la plus petite surface. Aucune candidate : zone vide, `delimite` faux.

Traits de bord (`_traits_longs`, `LONGUEUR_TRAIT_LONG` = 0,4) : segment horizontal ou vertical (écart ≤ 0,5 pt) dont la longueur atteint 40 % du côté correspondant. Chaîne de bords : le premier trait est à au plus `DISTANCE_BORD_MAX` (0,08) de la dimension, les suivants à au plus `ECART_BORDS_MAX` (0,025), dans une épaisseur maximale `EPAISSEUR_MAX` (0,35). Sans cette chaîne, la zone existe quand même, avec `delimite` faux et un pad de 2 % du plus grand côté.

Titre : valeur associée au libellé `titre`, refusée si c’est une date `jj.mm.aaaa` (séparateurs `.`, `/` ou `-`), si elle contient un jeton d’échelle, ou si elle a moins de 2 caractères. Identifiant : valeur associée au libellé `plan`, motif `^[A-Za-z0-9][A-Za-z0-9 ._\-/]{0,23}$`, même refus date et échelle. Association (`_valeur_associee`, `DISTANCE_VALEUR_MAX` = 0,04 du plus grand côté) : d’abord le texte sous le libellé dans la même colonne, sinon le texte à droite sur la même ligne.

Dans le DXF, un élément dont le centre est dans `cartouche_zone` reçoit la couche d’analyse `CARTOUCHE` (`dans_zone`). Cette couche n’est le calque DXF que si la page n’a pas de calques PDF nommés (section 8).

## 6. Échelle

`lire_echelle` cherche le motif `(?<![\d.,])1\s*([:/])\s*(\d[\d.,]*)`. La valeur n’est entière que si les chiffres après le séparateur, une fois les virgules et points finaux retirés, sont uniquement des chiffres. `1:1,54` donne les chiffres `1,54`, donc aucune valeur entière : ce n’est pas lu comme 1:1 (`test_echelle_decimale_n_est_jamais_lue_comme_un_rapport`).

`ECHELLES_ADMISES` = 1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500. Toute autre valeur, dont 1:1000 ou 1:5000, n’est pas retenue (`test_echelle_hors_liste_blanche_refusee`).

```mermaid
flowchart TD
  jetons[Jetons 1:n ou 1/n] --> filtre{entier dans ECHELLES_ADMISES}
  filtre -->|non| ignore[ignore pour la decision]
  filtre -->|oui| pres{valeurs admises pres du libelle echelle}
  pres -->|plusieurs| ambigue[valeur vide motif ambigue]
  pres -->|une| libelle[source libelle]
  pres -->|aucune| unique{une seule valeur admise ecrite avec deux-points}
  unique -->|plusieurs| ambigue
  unique -->|aucune| absente[valeur vide motif absente]
  unique -->|une| dessin[source dessin]
  libelle --> conflit{une autre echelle admise differente existe sur la page}
  dessin --> conflit
  conflit -->|oui| ambigue
  conflit -->|non| ok[valeur retenue motif ok]
```

Relations : les jetons non admis restent dans `ResultatEchelle.lues` (au plus 6 chaînes distinctes) mais ne deviennent pas `valeur`. La proximité au libellé `echelle` utilise la même distance maximale que la valeur de cartouche. Sans libellé exploitable, seul le séparateur `:` est accepté ; un `1/100` isolé ne suffit pas. S’il existe une autre échelle admise différente de celle retenue, le motif redevient `ambigue` et `valeur` est vide, même si une valeur était proche du libellé. Deux échelles admises sur la page, par exemple 1:100 et 1:20, écartent la planche (`test_deux_echelles_sur_la_page_bloquent_la_planche`).

`echelle_source` vaut `libellé` ou `dessin`. La source `dessin` ajoute une alerte au verdict : échelle lue sans libellé « échelle » à côté.

`Planche.echelle_export` : l’échelle lue si elle existe ; sinon `1` seulement si `sans_echelle` et `sans_echelle_possible` sont vrais ; sinon `None`. Poser `sans_echelle` sur une page qui a déjà une échelle ne remplace pas cette échelle (`test_page_avec_echelle_lue_n_est_pas_concernee` : l’export reste à 100).

## 7. Export sans échelle

`_sans_echelle_possible` est vrai seulement si la page a au moins 30 tracés, une couverture d’image < 0,25, un titre sans `photo`, `insertion` ni `situation`, et soit aucun texte, soit `echelle.valeur` vide. La décision automatique reste `ecarter`.

L’interface affiche le bouton « Convertir sans échelle (à régler dans la CAO) » lorsque `sans_echelle_possible` est vrai et que la page n’a pas d’échelle retenue (`app.js`, `blocSansEchelle`). Avant activation, le texte est « Page vectorielle dont l’échelle n’a pas pu être lue (texte vectorisé, échelle absente ou ambiguë). Vous pouvez la convertir à l’échelle du papier et régler le facteur dans votre CAO. » L’activer force la décision locale à `garder` et affiche « Sans échelle. Le DXF sera à l’échelle du papier (1:1, en mm) : mesurez une cote connue dans votre CAO et mettez le dessin à l’échelle avant tout usage. Aucun contrôle des cotes n’est possible. » Le désactiver rétablit la proposition. Les quatre premiers refus (moins de 30 tracés, image, photo ou insertion, situation) ne proposent pas ce bouton.

À l’export, `web._exporter` n’applique ce mode que si le numéro de page est dans le champ JSON `sans_echelle`, lui-même sous-ensemble de `pages`. Sinon `ValueError` « Demande invalide ». Page non éligible : « export sans échelle impossible ». Page sans `echelle_export` : « échelle absente, export refusé ». `ecrire_dxf` lève `ValueError` « échelle absente » si on l’appelle sans ce drapeau (`test_export_sans_echelle_a_l_echelle_papier_avec_avertissement`).

Sortie : facteur 1, donc millimètres papier. Nom de fichier suffixé `_SANS-ECHELLE` (`nom_dxf`). Texte de hauteur 4 mm sur le calque `AVERTISSEMENT` (couleur DXF 6), placé en `(0, hauteur_papier_mm + 8)`. Le contenu du texte dépend de la langue demandée (`langues.texte_sans_echelle`, section 12) ; en français il commence par « SANS ÉCHELLE : dessin à l'échelle du papier (1:1, mm) », en anglais par « NO SCALE: drawing at paper scale (1:1, mm) ». `analyser` ne contrôle pas les cotes quand `echelle` est `None`. Le drapeau `sans_echelle` est remis à faux sur toutes les planches de la session à la fin de l’export, y compris en cas d’erreur.

Cas limite attesté : un trait de 10 m dessiné au 1:100 mesure 100 mm sur le papier ; le DXF sans échelle conserve cette longueur de 100 mm, pas 10 000 mm.

## 8. Géométrie, calques et attributs

`_geometrie` parcourt les items PyMuPDF. `l` et `re` et `qu` deviennent des segments. `c` (Bézier cubique) devient une polyligne de 9 points. Un segment plus court que `LONGUEUR_TRAIT_MIN_PT` (0,4 pt) n’est pas exporté. Hors cartouche, il incrémente `traits_courts_ignores`. Dans le cartouche, il est omis sans être compté.

Le cadre de page n’est pas exporté (`_est_cadre`) : longueur ≥ 35 % du petit côté, et les deux extrémités dans la marge. Marge = max(`MARGE_CADRE_MIN_PT` 18 pt, `MARGE_CADRE_RELATIVE` 0,02 fois le grand côté).

Fusion : deux segments ne sont dédoublonnés que si la clé est identique : couche d’analyse, extrémités arrondies au dixième de point (ordre canonique), couleur, et `Attributs` (calque PDF, épaisseur, pointillés). Même géométrie et couleur différente : les deux restent (`test_epaisseurs_pointilles_couleurs_et_traits_superposes`).

Forme sans couleur de trait : ignorée, sauf remplissage visible. Le blanc (trois composantes ≥ 0,999) n’est pas un remplissage visible. Le contour va sur la couche `REMPLI`, ou `CARTOUCHE` si la boîte est dans la zone. Un contour de remplissage n’a ni épaisseur ni pointillés. Les cotes ne sont comparées qu’aux segments de couche `GEO`, pas aux contours `REMPLI`.

Textes (`_textes_dessin`) : origine et corps du premier span visible, pas la boîte englobante. Hauteur minimale exportée : 1 pt. Rotation = `degrees(atan2(-dy, dx))` après rotation de page. Couche d’analyse : `CARTOUCHE` si le centre est dans la zone ; sinon `NIVEAU` si le texte vaut `TN`, `TN = TAT`, ou correspond à `(?:±|\+|-)?\d+,\d+` ; sinon `COTE` si, espaces insécables et espaces retirés, il correspond à `^\d{2,5}$` ; sinon `TEXTE`.

Calques PDF (`_noms_calques`) : noms non vides des tracés (`layer`) puis des textes, ordre de première apparition. `avec_calques_pdf` est vrai si cette liste n’est pas vide.

`export_dxf.ecrire_dxf(planche, chemin, langue="fr")` crée un document ezdxf `R2010`, `units = MM`, `$LWDISPLAY = 1`. L’argument `langue` ne change que le texte d’avertissement d’un export sans échelle. `essai.py` l’appelle sans cet argument : texte français.

| Situation | Calque DXF |
| --- | --- |
| Page avec au moins un calque PDF nommé | nom PDF assaini, ou `0` si le nom est vide. Couleur de calque 7 à la création. Les calques d’outil `GEO`, `REMPLI`, `CARTOUCHE`, `COTE`, `NIVEAU`, `TEXTE` ne sont pas créés |
| Page sans calque PDF nommé | calque d’outil selon la couche d’analyse |
| Export sans échelle | calque `AVERTISSEMENT` ajouté en plus |

Couleurs d’outil : GEO 7, REMPLI 8, CARTOUCHE 9, COTE 1, NIVEAU 3, TEXTE 4.

`nom_calque` (`export_dxf.py`, constante `CARACTERES_INTERDITS`) remplace par `_` ces caractères : inférieur, supérieur, barre oblique, barre oblique inverse, guillemet, deux-points, point-virgule, point d’interrogation, astérisque, barre verticale, égal, accent grave, ainsi que tout caractère de code inférieur à 32. Le nom est tronqué à 255 caractères après trim. Nom vide : calque `0`. Exemple attesté : `Annotations - 1/100` devient `Annotations - 1_100`.

Épaisseur : `poids_trait` convertit les points PDF en centièmes de millimètre (`epaisseur_pt * PT_VERS_MM * 100`) et choisit la valeur strictement positive la plus proche de `VALID_DXF_LINEWEIGHTS`. Épaisseur ≤ 0 : pas de lineweight (le DXF reste `BYLAYER` dans le test). Valeurs attestées : 0,72 pt → 25 ; 0,24 pt → 9 ; 2,0 pt → 70.

Pointillés : le motif entre crochets du PDF, nombres ≥ 0 dont la somme est > 0. Une longueur impaire est répétée deux fois. La phase après le crochet n’est pas lue. Longueurs DXF = valeur en points × `PT_VERS_MM` × échelle d’export. Nom `PDF_` plus les longueurs arrondies à 0,01, ou `PDF_MOTIF_n` si le descriptif dépasse 100 caractères. Exemple attesté au 1:100 pour un motif `[6 3]` pt : type `PDF_211.67_105.83`.

Couleur d’entité : `true_color` ezdxf depuis les composantes 0 à 1 du PDF, arrondies sur 0–255. Couleur de texte inconnue (`color` non entier) : pas de `true_color`.

Hauteur de texte DXF = `hauteur_pt * PT_VERS_MM * echelle`, alignement gauche sur l’origine.

## 9. Unité des cotes et verdict

`analyser` ne produit rien si `planche.echelle` est `None`. Sinon il ne retient que les textes de couche `COTE` ou `NIVEAU`. Une cote entière (`^\d{2,5}$`) a `decimale` faux. Une cote `^\d{1,3},\d{1,3}$` a `decimale` vrai. Les autres textes sont ignorés.

`analyser_cotes` (`cotes.py`) essaie trois unités, facteurs vers le millimètre : mm = 1, cm = 10, m = 1000. Une cote décimale n’est candidate que pour `m`. Une cote entière n’est candidate que pour `mm` et `cm`. La longueur attendue en points doit être ≥ `LONGUEUR_MIN_PT` (20). `mm_par_pt` = `PT_VERS_MM * echelle`.

Un trait ne compte que s’il est horizontal ou vertical à 0,5 pt près. Le texte doit être parallèle : angle du texte modulo 180 à ± `TOLERANCE_ANGLE` (12°) de l’horizontale ou de la verticale. Rayon de recherche = max(`RAYON_MIN_PT` 48 pt, 6 fois la taille du texte). Les traits alignés qui se touchent à `JONCTION_PT` (1,2 pt) sont aussi mesurés en chaîne (`_fusionner`), ce qui couvre une cote chaînée (`test_cote_decoupee_par_son_texte_reste_retrouvee`). Tolérance = demi-résolution du dernier chiffre plus `BRUIT_PT` (0,15 pt). Pour un entier, la résolution est le facteur d’unité (1 mm, 10 mm ou 1000 mm). Pour une décimale, c’est le facteur fois 10 puissance moins le nombre de chiffres après la virgule.

Choix d’unité : l’unité qui a le plus de correspondances. Elle n’est retenue que si ce score est ≥ `RATIO_UNITE` (3) fois le score de la suivante, ou si la suivante a 0. Sinon `unite` vide et `indeterminee` vrai. Score maximal 0 : `unite` vide, `indeterminee` faux, chaque cote concernée marquée `sans trait`.

```mermaid
flowchart TD
  cotes[Cotes COTE et NIVEAU] --> scores[Scores mm cm m]
  scores --> nul{meilleur score 0}
  nul -->|oui| sans[unite vide indeterminee faux]
  nul -->|non| ratio{score strictement inferieur a 3 fois le second et second positif}
  ratio -->|oui| flou[unite vide indeterminee vrai]
  ratio -->|non| retenue[unite du meilleur score]
  sans --> verdict[evaluer_verification]
  flou --> verdict
  retenue --> verdict
  verdict --> nv[non_verifiee si echelle absente ou indeterminee ou zero cote]
  verdict --> sus[suspecte si aucune correspondance ou ok sur lues inferieur a 0,5]
  verdict --> par[partielle si au moins la moitie mais pas toutes]
  verdict --> ok[verifiee si ok egal lues]
```

Relations : `analyser` transmet les cotes et les segments `GEO` à `analyser_cotes`, avec l’échelle de la planche. `evaluer_verification` lit `AnalyseCotes` et les champs de `Planche`. Branche `indeterminee` : état `non_verifiee`, message sur plusieurs unités. Branche zéro cote lue : `non_verifiee`, consigne de mesurer dans la CAO. Branche unité vide et cotes lues > 0 : `suspecte`. Branche `ok / lues` < `SEUIL_COTES_SUSPECT` (0,5) : `suspecte`. Branche `ok` égal à `lues` : `verifiee`. Branche intermédiaire : `partielle`. Une planche sans cote n’est pas déclarée vérifiée (`test_sans_cote_l_echelle_n_est_pas_declaree_verifiee`). Une cote 2000 sur un trait de 10 m donne `suspecte` (`test_cote_incoherente_donne_une_echelle_suspecte`). Une cote sur deux donne `partielle` (`test_cotes_partielles`). Les trois écritures d’une longueur de 10 m, `1000`, `10000` et `10,00`, donnent les unités `cm`, `mm` et `m` (`test_unite_des_cotes_deduite`).

Contrôle demandé pour tout DXF produit par DDLP pdf2dxf Toolkit, y compris une planche à l’état `verifiee` : le bandeau (`avis.corps`) dit « Vérifiez toujours une cote connue dans votre CAO avant d’utiliser un DXF. » L’avertissement d’usage, section 5, demande de mesurer dans le logiciel de CAO une dimension connue de la planche et de la comparer au plan d’origine avant une étude, un métré, une fabrication ou un plan d’exécution. Une planche `non_verifiee` n’est pas déclarée fausse : elle n’a pas pu être contrôlée.

Alertes ajoutées quel que soit l’état : format de page hors A0, A1, A2, A3 ; cartouche non repéré ; cartouche repéré sans bordure ; échelle de source `dessin`. Le format ISO (`format_papier`) compare les côtés en millimètres papier à A0–A4, tolérance `TOLERANCE_FORMAT_MM` = 3 mm. A4 et un format vide déclenchent l’alerte de réduction possible. L’alerte rappelle que l’échelle du cartouche suppose une impression à 100 %.

Informations : nombre de formes remplies exportées en contour ; nombre de calques PDF repris ; nombre de traits < 0,4 pt ignorés.

Toutes ces phrases (raisons, limites, alertes, messages de verdict) sont écrites en français par le moteur. L’interface les rend dans la langue choisie (section 12).

`emprise_m` : largeur et hauteur, en mètres, de la boîte des segments hors couche `CARTOUCHE`, après `vers_mm` avec `planche.echelle`. `None` si l’échelle lue est absente ou s’il n’y a aucun de ces segments. L’interface arrondit au dixième.

## 10. Noms de fichiers DXF

`nom_dxf` : si `identifiant` existe, il est réduit aux caractères `A-Za-z0-9._-` ; sinon `{slug du PDF}_p{page sur deux chiffres}`. Si un titre existe, `_{slug du titre}` est ajouté. L’export sans échelle ajoute `_SANS-ECHELLE` avant `.dxf`. `slug` retire les accents et met en minuscules. Sans texte exploitable, le radical est `planche`.

Dans l’archive ZIP, un second fichier du même nom devient `{radical}-{compte}.dxf` (`web._archive`). Le nom d’archive est `{radical du PDF}-dxf.zip`.

Conséquence pour un plan sans cartouche lu (libellés non français) : `identifiant` et `titre` sont vides, le fichier se nomme d’après le PDF et le numéro de page (`AVERTISSEMENT.txt`, bandeau d’interface).

## 11. Interface HTTP

`web.main` et `desktop.main` lient `ThreadingHTTPServer` à `127.0.0.1` et au port 0. Chaque POST est refusé en 403 si l’en-tête `Origin` n’est pas exactement `http://127.0.0.1:{port}` (`_origine_locale`).

Constantes : `MAX_PDF` = 200 × 1024 × 1024 octets ; `MAX_SESSIONS` = 4 ; préfixe des dossiers temporaires `pdftodxf-` ; `AGE_PURGE_S` = 6 heures. Au démarrage, `purger_temporaires` supprime les dossiers de ce préfixe plus vieux que cette durée. Une nouvelle session au-delà de 4 évince la plus ancienne et supprime son dossier. L’arrêt ferme les sessions. Sous Windows, la fermeture de la console (événements 2, 5, 6) appelle le même nettoyage.

Le corps JSON est limité à 1 Mio, le rapport CSV à 5 Mio. Le message d’erreur de dépassement est fixe : « Ce PDF dépasse la taille acceptée (200 Mo). », même quand la limite appelante est plus basse.

Langue de la requête (`Handler._langue`) : paramètre d’adresse `lang`, sinon en-tête `X-Langue`, sinon français. Toute valeur hors `fr`, `en`, `de`, `pl` vaut français (`langues.langue_code`).

Le serveur sert `index.html` avec `__VERSION__` et `__SOURCE_URL__` remplacés. La balise `<html lang="fr">` reçoit en plus l’attribut `data-native-export` si un callback `save_export` est branché, et `data-updates` si un vérificateur de mise à jour est branché. Sous l’introduction, le lien « Aide et ressources · NotebookLM » (clé `lien.notebook`) ouvre `https://notebook.google.com/notebook/d5aea653-5e79-4888-8cef-041c258b9c2c` dans un nouvel onglet. Il ne transmet pas le PDF.

| Route | Méthode | Entrée | Sortie | Refus |
| --- | --- | --- | --- | --- |
| `/`, `/app.js`, `/style.css`, `/variables.css`, `/favicon.png` | GET | aucun | fichiers de `web_assets` | 404 |
| `/textes.json` | GET | aucun | JSON du catalogue de langues : `interface`, `exact`, `motifs`, `cartes` | aucun |
| `/avertissement`, `/historique` | GET | `?lang=` facultatif | texte dans la langue demandée, repli sur le fichier français | 404 si le fichier manque |
| `/licence`, `/notices` | GET | `?lang=` ignoré | texte unique | 404 si le fichier manque |
| `/audit` | POST | PDF brut, nom dans `?name=`, suffixe `.pdf` | JSON `session`, `fichier`, `pages` | vide, trop gros, protégé (`needs_pass`), illisible, origine |
| `/controle` | POST | JSON `session`, `page` entier ≥ 1 | mesures et verdict | échelle `None`, session inconnue, page absente |
| `/exporter` | POST | JSON `session`, `pages` non vide, `sans_echelle` et `langue` facultatifs | ZIP, ou JSON `{fichier}` / `{annule}` si enregistrement natif | liste vide, échelle absente, page non éligible au sans-échelle, aucun tracé |
| `/ouvrir` | POST | JSON `session`, `page` | JSON `{ouvert: nom}` | page absente, pas d’application PDF |
| `/pdf/{session}.pdf` | GET | identifiant de session | PDF source, `Content-Disposition` inline | session inconnue |
| `/vignette/{session}/{page}.png` | GET | session et page | PNG, matrice d’échelle 0,3, mis en cache `{page}.png` | page absente |
| `/rapport` | POST | CSV, `?name=` se terminant par `.csv`, `Content-Type` `text/csv` | JSON d’enregistrement natif | 404 si pas de `save_export` ; nom non CSV |
| `/mise-a-jour` | POST | `?auto=1` facultatif, corps vide | JSON `{}` (à jour) ou `{version, url}` | 404 si pas de vérificateur ; 503 si indisponible ; 403 origine |

```mermaid
sequenceDiagram
  participant nav as Navigateur
  participant web as Handler
  participant moteur as planches
  participant dxf as ecrire_dxf
  nav->>web: POST /audit PDF
  web->>moteur: auditer_pdf
  moteur-->>web: liste de Planche
  web-->>nav: session et resumes
  nav->>web: POST /controle
  web->>moteur: charger_dessin puis analyser
  web-->>nav: verdict
  nav->>web: POST /exporter avec langue
  web->>moteur: charger_dessin
  web->>dxf: ecrire_dxf avec langue
  dxf-->>web: fichier DXF
  web-->>nav: ZIP ou JSON natif
```

Relations : le navigateur envoie le PDF à `Handler._audit`, qui écrit `source.pdf` dans un dossier temporaire et transmet le chemin à `auditer_pdf`. La réponse ne contient pas la géométrie : `_vider_dessin` vide segments, polylignes et textes après le résumé. `POST /controle` ne part du navigateur que si la décision locale est `garder` et qu’une échelle est présente (`assurerControle`). Il recharge le dessin, calcule les mesures, puis revide le dessin. `POST /exporter` recharge chaque page demandée, écrit les DXF avec la langue de l’export (champ JSON `langue`, sinon en-tête `X-Langue`, sinon français), les range dans un ZIP déflaté, puis revide. Les numéros de page en double dans `pages` ne sont exportés qu’une fois, ordre conservé. Le verrou de session (`Session.verrou`) sérialise contrôle et export sur les listes de la planche.

Numéro de page : type Python exactement `int` (un booléen est refusé) et ≥ 1.

Session inconnue : « Cette lecture n'est plus disponible. Ouvrez à nouveau le PDF. »

`/ouvrir` extrait une page dans `{dossier}/lecteur/{slug}_page{nn}.pdf` sans modifier la source, puis `os.startfile` sous Windows, `open` sous macOS, `xdg-open` ailleurs. Échec : « Aucune application PDF par défaut n'est installée sur cet ordinateur. »

Le lien « Voir » ouvre `/pdf/{session}.pdf#page={n}` dans un nouvel onglet. L’ancre de page est interprétée par le lecteur du navigateur, pas par le serveur.

Rapport de l’interface (`app.js`, `csv`) : séparateur `;`, BOM UTF-8, fins de ligne CRLF. Colonnes, dont les noms restent français quelle que soit la langue : fichier, page, planche, titre, echelle, format_papier, echelle_source, unite_cotes, couverture_image, decision, raison, limite, cotes_ok, cotes_lues, verification, alertes, emprise, dxf. Les valeurs de `decision` (`garder`, `ecarter`) et de `verification` (`verifiee`, `partielle`, `suspecte`, `non_verifiee`, `sans_echelle`) ne sont pas traduites. Les colonnes `raison`, `limite` et `alertes` sont traduites par `traduireMoteur` hors français, et la colonne `echelle` d’un export sans échelle vaut le texte de la clé `csv.sans` (« sans échelle (papier 1:1) » en français, « no scale (paper 1:1) » en anglais). Ce rapport n’a pas les colonnes `cartouche`, `calques_pdf`, `segments` ni `textes` du rapport de `essai.py`. En mode navigateur, le navigateur télécharge le CSV. En mode fenêtre, `POST /rapport` passe par la boîte d’enregistrement.

## 12. Langues de l’interface

Langues : `LANGUES` = `fr`, `en`, `de`, `pl` (`langues.py`). Français par défaut. `langue_code` accepte une valeur de type `en-GB` ou `pl_PL` (préfixe avant `-`, tiret bas converti), met en minuscules, et renvoie `fr` pour toute valeur inconnue ou vide.

Le moteur écrit toujours ses phrases en français. La traduction se fait après coup, sur la phrase déjà produite :

- côté Python, `langues.traduire(texte, langue)` ;
- côté navigateur, `traduireMoteur(texte)` dans `app.js`, qui applique le même catalogue servi par `/textes.json`. Les motifs Python `(?P<nom>...)` sont convertis en `(?<nom>...)` pour JavaScript.

```mermaid
flowchart TD
  phrase[Phrase francaise du moteur] --> fr{langue fr ou texte vide}
  fr -->|oui| intact[renvoyee telle quelle]
  fr -->|non| exact{phrase presente dans _EXACT}
  exact -->|oui| rendu1[traduction exacte]
  exact -->|non| motif{un motif de _MOTIFS correspond en entier}
  motif -->|oui| rendu2[modele rempli avec les groupes]
  motif -->|non| inconnue[renvoyee en francais]
```

Relations : `_EXACT` associe une phrase française complète à ses trois traductions (`en`, `de`, `pl`). `_MOTIFS` est une liste ordonnée de couples (expression régulière, modèles par langue) ; le premier motif qui correspond à toute la phrase gagne. Un modèle est une chaîne avec des champs `{nom}`, ou un objet `_Formes` à pluriels. Les groupes `origine`, `ou` et `fmt` sont eux-mêmes traduits par `_CARTES` avant insertion (`près du libellé du cartouche`, `dans le dessin`, `sur leur calque du PDF`, `sur le calque REMPLI`, préfixe `non standard `). Phrase inconnue : elle reste en français (`test_phrase_inconnue_reste_en_francais`). Le français n’est jamais réécrit (`test_le_francais_nest_pas_reecrit`).

Pluriels (`_variante`, identique en JavaScript) : en français, anglais et allemand, `one` si la valeur absolue vaut 1, sinon `other`. En polonais : `one` si `n % 10 == 1` et `n % 100 != 11` ; `few` si `n % 10` vaut 2, 3 ou 4 et `n % 100` n’est ni 12, ni 13, ni 14 ; sinon `many`. Une forme vide se replie sur `other`. Exemple attesté : 1, 2 et 5 calques donnent `warstwa`, `warstwy`, `warstw` en polonais.

Catalogue d’interface : `INTERFACE` associe une clé (`garder`, `confirm.titre.n`, `maj.bouton`...) à un texte par langue. Les clés à pluriel portent le suffixe `.one`, `.other`, `.few`, `.many` ; `.few` et `.many` n’existent que pour le polonais (`test_cles_d_interface`). Toutes les autres clés ont les quatre langues. Le texte français de `index.html` doit être identique au catalogue (`test_html_francais_correspond_au_catalogue`, sauf la clé `lien.source`). Les éléments HTML portent `data-i18n` (texte), `data-i18n-aria` (attribut `aria-label`) et `data-lien-legal` (lien vers `/avertissement` ou `/historique`).

Choix et application de la langue dans le navigateur (`app.js`) :

- la langue est lue dans `localStorage`, clé `pdftodxf-langue`, valeur parmi `fr`, `en`, `de`, `pl`, sinon `fr` ; le sélecteur `#langue` l’enregistre à chaque changement ;
- `/textes.json` est chargé au démarrage. Tant que le catalogue n’est pas chargé, la page garde les textes français de son HTML, et le sélecteur enregistre le choix sans rien appliquer. Si le chargement échoue, `catalogue` reste nul et `appliquer` n’est jamais appelé ;
- `appliquer` met à jour `<html lang>`, tous les textes `data-i18n`, les `aria-label`, les liens légaux (suffixe `?lang=` hors français), le bandeau, le texte d’aide de confirmation, la ligne d’état, le bloc de mise à jour et les cartes de planches ;
- les messages d’état gardent leur clé ou leur phrase moteur (`ligneStatut`, `ligneExport`) pour être repeints dans la nouvelle langue si l’utilisateur change de langue en cours de route ;
- les nombres suivent la langue : `fr-FR`, `en-GB`, `de-DE`, `pl-PL` ;
- les messages d’erreur renvoyés par le serveur (en français) sont traduits avec `traduireMoteur` ;
- hors français, un bandeau `#bandeau-langue` (clé `bandeau`) rappelle que les libellés du cartouche sont lus en français seulement, qu’une seule échelle écrite `1:100` avec deux-points suffit à convertir, que le numéro de plan et le titre ne nomment pas le fichier, et qu’il faut mesurer une cote connue dans la CAO.

Requêtes qui portent la langue : les appels `fetch` vers `/audit`, `/ouvrir`, `/controle`, `/exporter`, `/rapport` et `/mise-a-jour` ajoutent l’en-tête `X-Langue`. L’export ajoute aussi le champ JSON `langue`. Les liens légaux ouverts dans un nouvel onglet portent `?lang=`.

Documents traduits : seuls `AVERTISSEMENT` et `CHANGELOG` existent en `AVERTISSEMENT.{en,de,pl}.txt` et `CHANGELOG.{en,de,pl}.txt` dans `src/ddlp_pdftodxf/legal/`, en plus du français `AVERTISSEMENT.txt` et `CHANGELOG.txt` (`web._fichier_legal`). Si le fichier traduit manque, le serveur sert le français. `LICENSE.txt` et `NOTICES.txt` n’ont qu’une version. Le texte de licence est celui de la GNU AGPL-3.0 en anglais, affiché quelle que soit la langue (`setup.iss`).

Texte écrit dans le DXF : `texte_sans_echelle(langue)` renvoie l’avertissement du calque `AVERTISSEMENT` d’un export sans échelle. Le calque et le suffixe `_SANS-ECHELLE` restent identiques dans toutes les langues. Exemples : `SANS ÉCHELLE` (fr), `NO SCALE` (en), `OHNE MASSSTAB` (de), `BEZ SKALI` (pl).

Boîte « Enregistrer sous » de Windows : `filtre_fichier(langue, archive)` donne le libellé du type de fichier, par exemple `Archive ZIP de DXF (*.zip)` ou `Rapport CSV (*.csv)` en français, `DXF ZIP archive (*.zip)` ou `CSV report (*.csv)` en anglais. La langue est transmise au callback par une variable locale au fil (`web._langue_fil`, lue par `web.langue_du_fil`), posée pendant `save_export` puis remise à vide.

Ce qui reste français quelle que soit la langue (`AGENTS.md`, `AVERTISSEMENT.txt`, `README.md`) : les familles de libellés du cartouche, les mots `photo`, `insertion`, `situation`, `façade` du titre, les noms de colonnes du CSV, les valeurs `garder`, `ecarter` et les états de vérification. Une échelle unique écrite `1:n` (deux-points) est lue quelle que soit la langue du plan ; le numéro de plan et le titre, eux, ne nomment alors pas le fichier DXF.

## 13. Recherche de mise à jour

Périmètre : seulement l’application Windows. `desktop.main` crée `VerificateurMiseAJour(dossier_donnees() / "updates.json")` et le passe au `Handler`. `web.main` (mode navigateur) n’en crée pas : la route `/mise-a-jour` y répond 404 et `data-updates` n’est pas posé (`test_mise_a_jour_seulement_dans_l_application`).

Constantes (`updates.py`) : `MANIFEST_URL` = `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json`, `HOTE_AUTORISE` = `ddlp.ovh`, `MANIFESTE_MAX_OCTETS` = 4096, `INTERVALLE_AUTO_S` = 86400 (24 h). Délai réseau de lecture : 5 s.

Manifeste attendu : objet JSON `{"version": "X.Y.Z", "url": "https://ddlp.ovh/..."}`. `lire_manifeste` refuse avec `ValueError` : un manifeste qui n’est pas un objet ; une version qui ne correspond pas à `[0-9]{1,6}(\.[0-9]{1,6}){2}` (donc `1.0` est refusé) ; un lien absent ou qui n’est pas une chaîne ; un lien dont le schéma n’est pas `https`, ou dont l’hôte n’est pas exactement `ddlp.ovh` (donc `ddlp.ovh.autre.example` est refusé), ou dont le chemin ne commence pas par `/`. Les versions sont comparées en tuples d’entiers. Résultat : `{version, url}` si la version publiée est strictement plus récente que `__version__`, sinon `{}`.

Rien n’est téléchargé ni installé : l’interface propose seulement un lien vers le site (`updates.py`, `README.md`).

```mermaid
flowchart TD
  appel[VerificateurMiseAJour.verifier] --> auto{automatique et meme version_app et dernier controle de moins de 24 h}
  auto -->|non| reseau[verifier_version]
  auto -->|oui| echec{echec memorise}
  echec -->|oui| erreur[leve OSError]
  echec -->|non| memo{resultat memorise}
  memo -->|vide| vide[renvoie vide]
  memo -->|valide| rendu[renvoie lire_manifeste du resultat memorise]
  memo -->|invalide ou absent| reseau
  reseau -->|succes| ecrit[etat enregistre echec faux]
  reseau -->|exception| ecrit2[etat enregistre echec vrai]
  ecrit2 --> propage[exception propagee]
```

Relations : un contrôle manuel (`automatique` faux) appelle toujours `verifier_version`. Avant l’appel réseau, l’état en mémoire est remplacé par `{version_app, controle: maintenant, echec: True}` ; il passe à `echec: False` avec `resultat` en cas de succès. Dans les deux cas, `updates.json` est réécrit (bloc `finally`). Si l’écriture échoue (profil en lecture seule), un avertissement est journalisé et le résultat reste renvoyé. Un fichier d’état illisible ou non objet est ignoré. Un résultat mémorisé invalide ne fournit jamais de lien non vérifié. Un verrou (`threading.Lock`) sérialise les contrôles. Un échec mémorisé fait lever `OSError` aux contrôles automatiques des 24 h suivantes, sans nouvel appel réseau (`test_echec_memorise_pour_les_controles_automatiques`).

Route `/mise-a-jour` (`web.Handler._mise_a_jour`) : lit un corps de 1024 octets au plus pour garder la connexion saine, appelle `verifier(automatique=?auto=1)`, répond 200 avec `{}` ou `{version, url}`. Sur `OSError` ou `ValueError`, elle répond 503 `{"error": "Vérification indisponible."}` sans détail et journalise la cause.

Côté interface (`app.js`) : le bloc `#maj` du pied de page n’apparaît que si `data-updates` est posé. Le contrôle automatique part une fois, après le chargement du catalogue de langues. Depuis la 0.5.1, le contrôle automatique affiche son résultat comme le bouton (avant : échec et « à jour » n’affichaient rien). Le contrôle automatique et le bouton « Rechercher une mise à jour » affichent un résultat parmi `maj.cours`, `maj.a_jour`, `maj.disponible` (lien « Version X disponible ») et `maj.indisponible`. Le navigateur revérifie le lien reçu avec l’expression `^https://ddlp\.ovh/` avant de l’afficher ; sinon l’état est « indisponible ».

## 14. Fenêtre Windows et construction

`desktop.main` journalise dans `%LOCALAPPDATA%\DDLP\PDF 2 DXF Toolkit\journal.log` (`RotatingFileHandler`, 512 Kio, 2 archives, UTF-8). Sans `LOCALAPPDATA`, le dossier est sous le répertoire utilisateur. Le même dossier contient `updates.json`. Niveau INFO, `ezdxf` en WARNING. Échec de démarrage : `MessageBoxW` et code de retour 1.

Fenêtre pywebview : titre `DDLP pdf2dxf Toolkit`, 1180 × 820, minimum 480 × 520, fond `#F3F0E7`, `gui` `edgechromium`, `ALLOW_FILE_URLS` faux. Le serveur tourne dans un fil démon. La boîte « Enregistrer sous » est invoquée sur le fil de l’interface, avec le libellé de type de fichier dans la langue de l’interface (section 12). `enregistrer_copie` copie d’abord dans un dossier temporaire voisin, puis `replace`, pour ne pas laisser un fichier à moitié écrit.

`build.ps1` utilise un environnement `build/venv-windows`, pas le `.venv` de développement. Il régénère `NOTICES.txt` avec `outils/generer_notices.py --livrable`, lance PyInstaller `--onedir --windowed`, copie licence, notices, historique et avertissement à la racine du dossier `dist/windows/DDLP-PDFtoDXF-Toolkit/`. `-BundleOnly` s’arrête là. Sinon Inno Setup 7 (`ISCC.exe`, par défaut dans le dossier `Inno Setup 7` de `%ProgramFiles%`, remplaçable par `-IsccPath`) produit `dist/windows/DDLP-PDFtoDXF-Toolkit-<version>-Windows-x64-Setup.exe`.

`setup.iss` : `PrivilegesRequired=lowest`, architectures `x64os`, `MinVersion` `10.0.19045`, dossier `{localappdata}\Programs\DDLP pdf2dxf Toolkit` pour une nouvelle installation (une mise à niveau garde le dossier déjà choisi, même `AppId`). L’identifiant d’application effectif est `{929D8D67-E12A-4D15-B1F3-4F76A563D1D1}`, écrit dans le script par la ligne `AppId` à doubles accolades ouvrantes. Langues d’installateur : français, anglais, allemand, polonais. Le fichier de licence affiché est `LICENSE.txt` dans toutes les langues. L’installation s’arrête si WebView2 n’est pas détecté dans HKLM ou HKCU.

## 15. Recette en ligne de commande

`essai.main` : arguments positionnels, PDF ; par défaut les fichiers `*.pdf` du dossier `samples/` du répertoire courant (dossier non fourni avec le dépôt). Sortie `-o` / `--sortie`, défaut `tmp/essais`. Aucun PDF : message « Aucun PDF à essayer. », code 2. Chaque page passe par `auditer_pdf` puis `analyser`. Un DXF n’est écrit que si `decision` vaut `garder` (pas d’export sans échelle dans cet outil, avertissement français par défaut). Rapport `rapport.csv`, UTF-8, séparateur `;`, colonnes : fichier, page, planche, titre, echelle, format_papier, echelle_source, cartouche, unite_cotes, calques_pdf, verification, alertes, couverture_image, decision, raison, limite, segments, textes, cotes_ok, cotes_lues, emprise, dxf. `cartouche` vaut `non repere`, `delimite` ou `repere sans bordure`.

## 16. Contrôles qui établissent ces règles

`tests/test_synthetique.py` et `tests/pdf_synthetiques.py` construisent des PDF synthétiques. Ils fixent notamment : gabarits bandeau et panneau latéral, valeur sous le libellé ou à droite, rotations 0, 90 et 270, format A1 au 1:50, calque `CARTOUCHE`, échelle décimale, échelle hors liste, deux échelles, page sans texte, unité mm/cm/m, cote chaînée, remplissage, calques PDF sans calque d’outil inventé, pointillés, couleurs, traits superposés, export sans échelle à 100 mm pour un trait de 10 m au 1:100.

`tests/test_web.py` fixe le refus d’origine, le ZIP à l’échelle (trait de 10 000 mm), le refus d’une page sans tracé, le refus d’une page sans échelle, la session inconnue, la visionneuse, l’extraction pour le lecteur PDF, l’export sans échelle explicite, l’enregistrement natif, l’annulation, l’absence de `/rapport` en mode navigateur, le catalogue `/textes.json`, l’avertissement et l’historique traduits (`/avertissement?lang=en`, `/historique?lang=de`, repli français pour `lang=zz`), le texte `NO SCALE` écrit dans le DXF quand l’export demande `langue` = `en`, et la route `/mise-a-jour` (absente du mode navigateur, cache de 24 h, 403 sans origine, 503 hors ligne).

`tests/test_langues.py` fixe : le français non réécrit, les phrases connues traduites dans les trois autres langues, les pluriels polonais, la phrase inconnue qui reste française, les codes de langue, le texte du DXF sans échelle, le libellé de la boîte Windows, la présence des quatre langues pour chaque clé d’interface, la correspondance entre le HTML français et le catalogue, et la traduction de la raison d’une planche synthétique (`1:100` conservé, mot « échelle » absent en anglais).

`tests/test_updates.py` fixe : une version plus récente est signalée, une version égale ou plus ancienne donne `{}`, les manifestes invalides sont refusés (non objet, version `1.0`, lien absent, `http`, hôte étranger, hôte qui commence par `ddlp.ovh.`), le contrôle automatique réutilise le résultat du jour, l’état survit d’une session à l’autre, l’échec est mémorisé, un état corrompu est ignoré.
