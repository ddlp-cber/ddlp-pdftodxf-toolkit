# DDLP pdf2dxf Toolkit · Guide utilisateur · v0.5.1

Version de référence : **0.5.1**, outil interne DDLP, licence GNU AGPL-3.0.
Nom public : **DDLP pdf2dxf Toolkit**.
Date de rédaction : **2026-11-29**.
Langue des parcours décrits : **français**.

Ce document est la source des procédures de la version 0.5.1. Il est prêt à être importé dans le notebook d’aide. Cette préparation ne l’a pas importé.

La révision du code est le tag `v0.5.1`, qui comprend le lien « Aide et ressources · NotebookLM ». Le commit `0167210` ne le contenait pas. L’historique livré qualifie la 0.5.1 de « préparation locale, non distribuée ». L’installateur construit se nomme `DDLP-PDFtoDXF-Toolkit-0.5.1-Windows-x64-Setup.exe`. Le manifeste `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` a répondu HTTP 404 le 2026-11-29. Aucune release GitHub n’était publiée à cette date. Le canal de téléchargement est inactif.

Les règles de conversion, de refus, d’export sans échelle et de contrôle en CAO sont celles de la 0.5.1. Le moteur de lecture est le même depuis la 0.4.0. De la 0.5.0 à la 0.5.1, l’affichage du contrôle automatique de mise à jour change et le lien NotebookLM est ajouté sous l’introduction. Le détail est dans le corpus technique `docs/ia/corpus-pdftodxf.md`.

## 1. Rôle de la version 0.5.1

DDLP pdf2dxf Toolkit lit un PDF vectoriel non protégé sur l’ordinateur et produit un DXF par planche retenue, en millimètres. Il propose un tri. Vous gardez ou écartez chaque page, puis vous enregistrez une archive.

L’outil lit l’échelle. Il ne propose pas de champ pour saisir une échelle, une unité ou un calque. Une page dont l’échelle n’est pas certaine reste écartée, sauf l’export sans échelle de la section 6, demandé par le bouton prévu.

Sous le texte d’introduction, **Aide et ressources · NotebookLM** ouvre le notebook d’aide. Avant **Déposez un PDF de planches**, le bandeau commence par **Outil interne DDLP, partagé tel quel.** Il poursuit : « Il ne convertit que les planches dont l’échelle est certaine et refuse le reste. Vérifiez toujours une cote connue dans votre CAO avant d’utiliser un DXF. » **Lire l’avertissement complet (TXT)** ouvre le texte dans la langue choisie.

Le PDF source reste sur l’ordinateur. La lecture et l’export ne le modifient pas.

## 2. Installation et démarrage

L’installateur Windows vise une architecture x64, à partir de Windows 10 version 10.0.19045. Il s’installe sans droits d’administrateur. L’affichage utilise Microsoft Edge WebView2. S’il manque, l’installateur s’arrête et indique d’installer le runtime Microsoft, puis de relancer l’installation.

1. Lancez `DDLP-PDFtoDXF-Toolkit-0.5.1-Windows-x64-Setup.exe` lorsque vous disposez de ce fichier. Il n’est pas servi par le canal public tant que le manifeste répond 404.
2. Suivez les étapes. La licence affichée est le texte anglais de la GNU AGPL-3.0, dans les quatre langues de l’installateur : français, anglais, allemand, polonais.
3. Ouvrez **DDLP pdf2dxf Toolkit** depuis le menu Démarrer. Une nouvelle installation va dans `%LOCALAPPDATA%\Programs\DDLP pdf2dxf Toolkit`. Une mise à niveau garde le dossier déjà choisi.
4. En haut à droite, laissez **Français** dans le sélecteur **Langue** pour retrouver les libellés de ce guide.

Le sélecteur propose Français, English, Deutsch et Polski. Le choix est mémorisé sur le poste.

Depuis les sources du dépôt, avec Python 3.13 ou plus récent :

- `uv run pdftodxf` ouvre la même interface dans le navigateur. Cette entrée ne recherche pas de mise à jour.
- `uv run --group windows-build pdftodxf-app` ouvre la fenêtre Windows et active la recherche de mise à jour.

La fenêtre et le navigateur parlent à un serveur sur cet ordinateur, adresse `127.0.0.1`. Fermer l’application arrête ce serveur. Le journal de la fenêtre est dans `%LOCALAPPDATA%\DDLP\PDF 2 DXF Toolkit\journal.log`. Ce dossier garde l’ancien nom du produit.

L’en-tête affiche la version, sous la forme `v0.5.1`.

## 3. Préparer le PDF

Le fichier accepté est un PDF vectoriel, non protégé, de 200 Mo au plus, déposé un seul à la fois.

Échelles admises, écrites `1:n` ou, près du libellé « échelle », `1/n` : 1:1, 1:2, 1:5, 1:10, 1:20, 1:25, 1:50, 1:100, 1:200, 1:250, 1:500. Toute autre valeur, dont 1:1000 et 1:5000, n’est pas retenue. `1:1,54` n’est pas lu comme 1:1.

Les libellés de cartouche reconnus sont français. Une seule échelle écrite `1:n` avec deux-points suffit à convertir, même sans ces libellés. Dans ce cas, le numéro de plan et le titre ne servent pas à nommer le DXF.

L’échelle lue suppose un PDF imprimé à 100 % sur son format d’origine.

## 4. Convertir une planche

Parcours d’une planche dont l’échelle est certaine, par exemple une seule écriture `1:100`.

1. Déposez le PDF sur **Déposez un PDF de planches**, ou cliquez **Choisir un PDF**.
2. Attendez la fin de la lecture. L’état devient « Lecture terminée. Le PDF source n’a pas été modifié. »
3. Lisez la carte de la planche. Une page proposée en **Garder** affiche son échelle, par exemple `1:100`, puis un verdict de cotes.
4. Laissez **Garder** enfoncé pour cette page. **Écarter** la retire de l’export. **Revenir au tri proposé** rétablit la proposition.
5. **Voir** ouvre le PDF dans un nouvel onglet, à la page. **Ouvrir dans mon lecteur PDF** extrait une copie d’une page et l’ouvre avec le lecteur du poste. Le PDF source reste intact.
6. Cliquez **Enregistrer les DXF**, ou **Enregistrer N DXF** lorsque des planches sont retenues.
7. Dans la fenêtre **Enregistrer les DXF**, cliquez **Enregistrer**. **Annuler** n’écrit rien.

Dans le navigateur, le fichier téléchargé est une archive ZIP. Dans la fenêtre Windows, la boîte **Enregistrer sous** s’ouvre, avec le type « Archive ZIP de DXF (*.zip) ». Le nom d’archive est le nom du PDF suivi de `-dxf.zip`. Chaque DXF est un fichier R2010, unité millimètre. Le PDF source n’est pas modifié.

Critères pour que le tri propose **Garder**. Les conditions suivantes sont toutes réunies. Le détail et l’ordre des refus sont en section 5.

- Au moins 30 tracés vectoriels sur la page.
- Couverture des images inférieure à 25 % de la page.
- Le titre lu ne contient ni `photo`, ni `insertion`, ni `situation`.
- Au moins un texte lisible.
- Une seule échelle admise, entière, parmi la liste de la section 3.

Le DXF reprend les calques nommés du PDF lorsqu’ils existent. Sans calque nommé, les calques d’outil sont `GEO`, `REMPLI`, `CARTOUCHE`, `COTE`, `NIVEAU` et `TEXTE`. Le remplissage des formes n’est pas repris : seul le contour part. Les images ne sont pas converties.

**Rapport CSV** enregistre un tableau séparé par des points-virgules. Dans le navigateur, le fichier est téléchargé. Dans la fenêtre, il passe par **Enregistrer sous**.

## 5. Lire un refus et reprendre

Le tri s’arrête à la première condition vraie. La carte affiche la raison en français, traduite ensuite si la langue n’est pas le français.

| Ordre | Condition | Raison affichée |
| --- | --- | --- |
| 1 | Moins de 30 tracés | peu de tracés vectoriels : page de garde, photographies ou texte seul |
| 2 | Images sur 25 % de la page ou plus | fond cartographique ou image couvrant une grande part de la page, hors dessin vectoriel |
| 3 | Le titre contient `photo` ou `insertion` | photographies, pas de géométrie à vectoriser |
| 4 | Le titre contient `situation` | plan de situation : fond cartographique, hors modèle bâtiment |
| 5 | Aucun texte lisible | aucun texte lisible (texte vectorisé ou export sans cartouche) : échelle impossible à lire, page non convertie |
| 6 | Plusieurs échelles admises | plusieurs échelles sur la page (liste) : échelle non certaine, page non convertie |
| 7 | Échelle absente, décimale ou hors liste | échelle absente ou illisible : page non convertie |

Exemple de refus : une page qui porte à la fois `1:100` et `1:20`. Les deux valeurs sont admises et différentes. La raison est « plusieurs échelles sur la page (1:100, 1:20) : échelle non certaine, page non convertie ». La décision proposée est **Écarter**. L’outil ne choisit pas l’une des deux échelles.

Pour obtenir un DXF à l’échelle du bâtiment, ne laissez qu’une échelle admise, écrite `1:n`, puis rouvrez le PDF. Le bouton **Convertir sans échelle (à régler dans la CAO)** peut être proposé : il n’arbitre pas entre 1:100 et 1:20. Il produit le DXF papier de la section 6.

Les quatre premiers refus ne proposent pas ce bouton. Une page de photos, d’image ou de situation reste hors de l’export sans échelle. Si vous forcez **Garder** sur une page qui a déjà une échelle lue, l’export peut avoir lieu. Si vous forcez **Garder** sans échelle retenue et sans le bouton activé, la page est comptée à part et n’est pas écrite. Le message est « Échelle absente du cartouche. Cette page n’est pas exportée pour l’instant. » La suite est « Aucune échelle n’est inventée. » lorsque le bouton sans échelle n’est pas disponible.

## 6. Exporter sans échelle

Le bouton **Convertir sans échelle (à régler dans la CAO)** apparaît seulement si toutes les conditions suivantes sont vraies.

- Au moins 30 tracés.
- Couverture des images inférieure à 25 %.
- Le titre ne contient ni `photo`, ni `insertion`, ni `situation`.
- Soit aucun texte lisible, soit aucune échelle retenue (absente, décimale, hors liste ou ambiguë).

La proposition reste **Écarter** tant que vous n’activez pas le bouton. Le texte d’accompagnement est : « Page vectorielle dont l’échelle n’a pas pu être lue (texte vectorisé, échelle absente ou ambiguë). Vous pouvez la convertir à l’échelle du papier et régler le facteur dans votre CAO. »

Activer le bouton passe la page en **Garder** et affiche : « Sans échelle. Le DXF sera à l’échelle du papier (1:1, en mm) : mesurez une cote connue dans votre CAO et mettez le dessin à l’échelle avant tout usage. Aucun contrôle des cotes n’est possible. »

À l’enregistrement, la fenêtre précise : « N planche est exportée sans échelle, à l’échelle du papier (1:1, en mm). Mesurez une cote connue dans votre CAO et mettez ce dessin à l’échelle avant tout usage. » Le pluriel est « N planches sont exportées sans échelle ».

Sortie de cet export :

- facteur 1, donc les millimètres du papier, pas les millimètres du bâtiment ;
- nom de fichier terminé par `_SANS-ECHELLE` ;
- texte sur le calque `AVERTISSEMENT`. En français, il commence par « SANS ÉCHELLE : dessin à l'échelle du papier (1:1, mm). »

Exemple attesté par les essais synthétiques, pas par un plan réel : un trait de 10 m dessiné au 1:100 mesure 100 mm sur le papier. Le DXF sans échelle conserve 100 mm. Il ne contient pas 10 000 mm.

## 7. Contrôler une cote connue dans la CAO

Avant toute utilisation d’un DXF, y compris une planche annoncée vérifiée, mesurez dans votre logiciel de CAO une dimension connue de la planche et comparez-la au plan d’origine. L’avertissement d’usage, section 5, vise l’étude, le métré, la fabrication et le plan d’exécution. **Lire l’avertissement complet (TXT)** ouvre ce texte. Les fichiers livrés sont `AVERTISSEMENT.txt` et, selon la langue, `AVERTISSEMENT.en.txt`, `AVERTISSEMENT.de.txt`, `AVERTISSEMENT.pl.txt`.

Le verdict affiché sur une planche gardée avec une échelle lue :

| État affiché | Sens |
| --- | --- |
| Échelle vérifiée | Toutes les cotes chiffrées lues correspondent à un trait. |
| Échelle partiellement vérifiée | Au moins la moitié des cotes correspondent, pas toutes. |
| Échelle suspecte | Moins de la moitié correspondent, ou aucune. L’échelle ou l’unité peut être fausse. |
| Échelle non vérifiée | Aucune cote contrôlable, ou unité indéterminée. La planche n’est pas déclarée fausse : elle n’a pas pu être contrôlée. |

Dans la liste de la fenêtre **Enregistrer les DXF**, une planche dont l’état n’est ni « Échelle vérifiée » ni « Échelle partiellement vérifiée » est suivie de « échelle non vérifiée ». Le bandeau affiche alors : « N planche n’a aucune cote contrôlée sur un trait. Mesurez une dimension connue dans la CAO avant d’utiliser ce DXF. » Ce texte couvre aussi l’état « Échelle suspecte ».

Un export sans échelle ne reçoit pas ce contrôle de cotes. Le contrôle à faire est celui de la section 6 : mesurer une cote connue, puis mettre le dessin à l’échelle dans la CAO.

L’unité des cotes (mm, cm ou m) est déduite des traits voisins. Elle n’est retenue que si elle domine, au moins trois fois le score suivant. Sinon l’état est non vérifié.

Une alerte de format rappelle qu’un PDF réduit ou agrandi après coup peut donner une échelle fausse. Le format hors A0, A1, A2 et A3 est signalé.

## 8. Résoudre un problème

| Message ou symptôme | Action à effectuer |
| --- | --- |
| Lecture terminée. Le PDF source n’a pas été modifié. | La lecture est finie. Passez au tri, section 4. |
| Ce PDF est protégé et ne peut pas être lu. | Enregistrez une copie sans protection, puis rouvrez-la. |
| Ce PDF dépasse la taille acceptée (200 Mo). | Fournissez un PDF de 200 Mo au plus. |
| Choisissez un fichier PDF non vide. | Choisissez un fichier PDF qui contient des données. |
| Impossible de lire ce PDF. | Le fichier n’est pas un PDF lisible par l’outil. |
| Ce PDF ne contient aucune page. | Fournissez un PDF d’au moins une page. |
| Déposez un seul PDF à la fois. | Relancez avec un seul fichier. |
| plusieurs échelles sur la page (…) : échelle non certaine, page non convertie | Section 5. Une seule échelle admise, puis rouvrir. L’export sans échelle ne choisit pas entre elles. |
| échelle absente ou illisible : page non convertie | Section 5. Rétablissez une échelle admise, ou la section 6 si le bouton est proposé. |
| Échelle absente du cartouche. Cette page n’est pas exportée pour l’instant. | La page est gardée sans échelle utilisable. Activez le bouton de la section 6 s’il est affiché, ou écartez la page. |
| Cette lecture n'est plus disponible. Ouvrez à nouveau le PDF. | Déposez de nouveau le PDF. |
| Aucune application PDF par défaut n'est installée sur cet ordinateur. | Installez un lecteur PDF, ou utilisez **Voir**. |
| Vérification indisponible pour le moment. | Le manifeste public n’est pas publié. La conversion reste disponible. |
| Aucun DXF à enregistrer. | Aucune page n’est à la fois gardée et exportable. Revenez aux sections 5 et 6. |

## 9. Langues, aide et mises à jour

Hors français, un bandeau rappelle que les libellés du cartouche sont lus en français seulement, qu’une seule échelle écrite `1:100` avec deux-points suffit à convertir, que le numéro de plan et le titre ne nomment pas le fichier, et qu’il faut mesurer une cote connue dans la CAO.

Sous le texte d’introduction, **Aide et ressources · NotebookLM** ouvre le [notebook d’aide](https://notebook.google.com/notebook/d5aea653-5e79-4888-8cef-041c258b9c2c). Cet accès utilise Internet et ouvre un service Google externe. Le lien ne transmet pas le PDF au notebook. Une connexion Google ou des droits d’accès peuvent être demandés selon le partage du notebook. Le lien ne modifie pas le notebook et ne synchronise pas son contenu avec ce guide. Ses droits de partage et son contenu n’ont pas été vérifiés lors de cette intégration.

La recherche de mise à jour existe dans la fenêtre Windows. Le bouton est **Rechercher une mise à jour**. Depuis la 0.5.1, le contrôle automatique au démarrage affiche aussi son résultat. Les états sont « Vérification en cours… », « Cette version est à jour. », « Version X disponible » et « Vérification indisponible pour le moment. » Tant que le manifeste répond 404, l’état obtenu est « Vérification indisponible pour le moment. » Rien n’est téléchargé ni installé. Le mode navigateur lancé par `pdftodxf` n’a pas ce bouton.

Le pied de page donne aussi **Avertissement d’usage (TXT)**, **Historique des versions (TXT)**, **Licence AGPL-3.0 (TXT)**, **Code source** et **Composants open source et remerciements (TXT)**.

## 10. Historique, licence et remerciements

- **Historique des versions** — lien **Historique des versions (TXT)**, fichier `CHANGELOG.txt`. La première entrée de la 0.5.1 est « préparation locale, non distribuée ».
- **Licence du toolkit** — GNU AGPL-3.0, lien **Licence AGPL-3.0 (TXT)**.
- **Composants open source et remerciements** — lien du même nom, fichier `NOTICES.txt`.
- **Code source de cette version** — `https://github.com/ddlp-cber/ddlp-pdftodxf-toolkit/tree/v0.5.1`.
