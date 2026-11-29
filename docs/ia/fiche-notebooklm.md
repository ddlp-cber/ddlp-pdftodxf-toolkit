# Fiche NotebookLM de DDLP pdf2dxf Toolkit

**Version et édition** — 0.5.1, outil interne DDLP, licence GNU AGPL-3.0, nom public « DDLP pdf2dxf Toolkit ». Statut porté par l’historique du livrable : « préparation locale, non distribuée ».
**Révision vérifiée** — Tag `v0.5.1`. Le commit `0167210` (2026-11-29, 14:46 +0100) ne contenait pas le lien NotebookLM. Le tag pointe ensuite sur le commit qui l’ajoute, avec l’historique et les sources du notebook. Tags distants aussi présents : `v0.3.0`, `v0.4.0`, `v0.5.0`.
**Livrable de référence** — `dist/windows/DDLP-PDFtoDXF-Toolkit-0.5.1-Windows-x64-Setup.exe`, fichier du 2026-11-29 à 17:44. Exécutable du dossier construit : version de fichier 0.5.1, produit « DDLP pdf2dxf Toolkit », éditeur « DDLP Lab ». Historique embarqué : première entrée « 0.5.1 - préparation locale, non distribuée », avec le lien NotebookLM. Manifeste `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` : HTTP 404 le 2026-11-29. `gh release list` n’a renvoyé aucune release. Installateur non publié.
**Notebook et accès** — Titre prévu « DDLP pdf2dxf Toolkit — Guide interactif ». Lien présent dans l’application : `https://notebook.google.com/notebook/d5aea653-5e79-4888-8cef-041c258b9c2c`. Droits, contenu actuel et compte lecteur non vérifiés. Import non effectué.
**Bannière** — `../ddlp-global-toolkit/ressources/bannieres-notebooklm/banniere-notebooklm-pdf2dxf-1280x720.png`. Lecture du 2026-11-29 : le visuel affiche « GUIDE UTILISATEUR » et « DDLP pdf2dxf Toolkit ». Cadrage dans NotebookLM non contrôlé.

## Sources approuvées pour l’import

| Source | Fichier ou URL publiable | Version ou révision | Contrôle après import |
| --- | --- | --- | --- |
| Guide utilisateur | `docs/ia/guide-utilisateur.md` | 0.5.1, rédaction du 2026-11-29 | Titre « DDLP pdf2dxf Toolkit · Guide utilisateur · v0.5.1 ». Sections 1 à 10. Statut « préparation locale, non distribuée ». |
| Corpus technique | `docs/ia/corpus-pdftodxf.md` | 0.5.1, constat du 2026-11-29 | Titre « DDLP pdf2dxf Toolkit · Corpus technique · v0.5.1 ». Sections 1 à 16. Critères, refus, export sans échelle, contrôle en CAO. |
| Avertissement d’usage | `src/ddlp_pdftodxf/legal/AVERTISSEMENT.txt` | 0.5.1 | Première ligne « DDLP pdf2dxf Toolkit - AVERTISSEMENT D'USAGE ». Section 3 (refus et export sans échelle) et section 5 (mesure en CAO). |
| Avertissement, anglais | `src/ddlp_pdftodxf/legal/AVERTISSEMENT.en.txt` | 0.5.1 | Première ligne « DDLP pdf2dxf Toolkit - USE WARNING ». |
| Avertissement, allemand | `src/ddlp_pdftodxf/legal/AVERTISSEMENT.de.txt` | 0.5.1 | Première ligne « DDLP pdf2dxf Toolkit - NUTZUNGSHINWEIS ». |
| Avertissement, polonais | `src/ddlp_pdftodxf/legal/AVERTISSEMENT.pl.txt` | 0.5.1 | Première ligne « DDLP pdf2dxf Toolkit - OSTRZEŻENIE O UŻYTKOWANIU ». |

Exemple fictif : pas de fichier séparé. Le cas attesté par les essais synthétiques est dans le guide, section 6, et dans le corpus, section 7 : un trait de 10 m dessiné au 1:100 mesure 100 mm sur le papier ; le DXF sans échelle conserve 100 mm.

Fichiers à laisser hors de l’import : cette fiche, `docs/ia/config-chat-notebooklm.md`, `docs/ia/personnalisation-notebooklm.md`, `README.md`, `CHECKLIST_LIVRAISON.md`, `CHANGELOG.txt` et ses traductions, `LICENSE.txt`, `NOTICES.txt`. Les deux fichiers `docs/ia/` de réglage sont à coller, pas des sources.

## Réglages à appliquer dans le notebook

| Réglage | Fichier de préparation | Contrôle après enregistrement |
| --- | --- | --- |
| Configurer le chat | `docs/ia/config-chat-notebooklm.md` | Mode **Personnalisé**, texte de 2 761 caractères, longueur **Par défaut**. Non enregistré. |
| Personnaliser l’expérience | `docs/ia/personnalisation-notebooklm.md` | Titre « DDLP pdf2dxf Toolkit — Guide interactif », résumé personnalisé de la 0.5.1, bannière `../ddlp-global-toolkit/ressources/bannieres-notebooklm/banniere-notebooklm-pdf2dxf-1280x720.png`. Non enregistré. |

## Questions de recette

Remplir les questions et les réponses attendues avant l’import. Relever la citation réellement donnée par le notebook après chaque essai.

| Cas | Question | Faits attendus et section de référence | Citation obtenue et résultat |
| --- | --- | --- | --- |
| Parcours courant | Dans DDLP pdf2dxf Toolkit 0.5.1, comment convertir une planche dont la seule échelle écrite est 1:100, et que contient le DXF ? | Déposer le PDF ou cliquer **Choisir un PDF**. Attendre « Lecture terminée. Le PDF source n’a pas été modifié. » La page est proposée en **Garder** si elle a au moins 30 tracés, une couverture d’image inférieure à 25 %, un titre sans `photo`, `insertion` ni `situation`, au moins un texte, et cette seule échelle admise. Cliquer **Enregistrer les DXF**, puis **Enregistrer**. L’archive se nomme à partir du PDF, suffixe `-dxf.zip`. Le DXF est en R2010, unité millimètre. Le PDF source reste intact. Mesurer ensuite une cote connue dans la CAO. Guide sections 3, 4 et 7. Corpus sections 4 et 9. Avertissement, sections 2 et 5. | Non jouée : sources non importées. |
| Erreur ou refus | Pourquoi une page qui porte à la fois 1:100 et 1:20 est-elle écartée, et comment reprendre ? | Raison : « plusieurs échelles sur la page (1:100, 1:20) : échelle non certaine, page non convertie ». Décision proposée : **Écarter**. L’outil ne choisit pas entre les deux. Pour un DXF à l’échelle du bâtiment, ne laisser qu’une échelle admise écrite `1:n`, puis rouvrir le PDF. Le bouton **Convertir sans échelle (à régler dans la CAO)** peut apparaître : il n’arbitre pas les deux échelles, il exporte le papier en 1:1 mm, fichier terminé par `_SANS-ECHELLE`. Guide section 5. Corpus sections 4, 6 et 7. Avertissement, section 3. | Non jouée : sources non importées. |
| Limite métier | Que faut-il contrôler dans la CAO avant d’utiliser un DXF de la 0.5.1, y compris un export sans échelle ? | Lire le bandeau « Outil interne DDLP, partagé tel quel. » et « Vérifiez toujours une cote connue dans votre CAO avant d’utiliser un DXF. » Mesurer une dimension connue et la comparer au plan d’origine avant une étude, un métré, une fabrication ou un plan d’exécution. Un export sans échelle est au papier (1:1, en mm), sans contrôle de cotes : mettre le dessin à l’échelle soi-même. Exemple attesté : un trait de 10 m au 1:100 reste à 100 mm dans ce DXF. Une planche « non vérifiée » n’est pas déclarée fausse. Guide sections 6 et 7. Corpus sections 7 et 9. Avertissement, sections 3 et 5. | Non jouée : sources non importées. |

**Recette d’accès** — Non faite le 2026-11-29. Le lien « Aide et ressources · NotebookLM » est dans l’application et ouvre `https://notebook.google.com/notebook/d5aea653-5e79-4888-8cef-041c258b9c2c`. Droits de partage, contenu et compte lecteur non vérifiés.
**Mise à jour des sources** — 2026-11-29 : sources préparées pour la 0.5.1 et déposées avec le code du lien. Aucune source importée dans le notebook. Le corpus du commit `0167210` disait encore que le tag restait à créer.
**Écarts et décision** — Le notebook existe et le lien est dans l’application. Le 2026-11-29, un clic ouvre la connexion Google puis l’adresse du notebook ; le contenu, les droits et un compte lecteur n’ont pas été contrôlés. Importer les six fichiers sources, appliquer les deux réglages, rejouer les trois questions avec un compte lecteur et consigner les citations dans ce tableau. Vérifier le cadrage de la bannière. La checklist de livraison du dépôt indique encore l’absence de guide : le guide préparé est `docs/ia/guide-utilisateur.md`.
