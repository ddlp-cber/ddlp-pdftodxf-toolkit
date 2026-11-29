# Checklist de livraison de DDLP pdf2dxf Toolkit

**Version et édition** — 0.5.0, outil interne DDLP, licence GNU AGPL-3.0  
**Livrable vérifié** — `DDLP-PDFtoDXF-Toolkit-0.5.0-Windows-x64-Setup.exe` (construit par `packaging/windows/build.ps1`, 2026-11-29) et interface locale lancée depuis les sources  
**Environnement** — Windows 10.0.26300 (poste de fabrication), Python 3.13, navigateur intégré à Cursor  
**Révision de la charte embarquée** — 1.2.0 (`src/ddlp_pdftodxf/web_assets/variables.css`, copie identique à `ddlp-global-toolkit/ressources/interface/variables.css`)

Renseigner le résultat des vérifications qui s’appliquent au livrable. Signaler les points encore ouverts.

- [ ] Le livrable s’installe ou démarre selon la procédure documentée. Le serveur local démarre et sert l’interface ; l’installateur est compilé mais n’a pas été exécuté.
- [ ] Le parcours principal fonctionne sur un exemple représentatif. Audit, export et refus sont couverts par les tests synthétiques (94 tests réussis sur les quatre fichiers autorisés). Aucun PDF réel n’a été rejoué pour cette version.
- [ ] Pour Windows avec interface web, le parcours principal a été vérifié dans le navigateur puis rejoué sur un poste Windows propre depuis le paquet installé.
- [x] Pour chaque point d’entrée utilisable sans fenêtre, les paramètres, les sorties, les avertissements et les erreurs correspondent au contrat documenté. `pdftodxf-essai` n’a pas changé.
- [x] Une entrée invalide produit un message exploitable et permet de reprendre. Couvert par `tests/test_web.py` (fichier qui n’est pas un PDF, session inconnue, page sans échelle).
- [x] Les fichiers sources, les sorties et les collisions de nom suivent les règles annoncées.
- [ ] Les états de traitement et les actions principales sont lisibles. Pour une interface, vérifier aussi le parcours au clavier. Écran d’accueil contrôlé à l’œil ; le parcours au clavier reste à rejouer.
- [x] L’interface embarque les variables de la révision renseignée. Vérifier la hiérarchie des actions, la délimitation des champs, le focus visible et la lisibilité en fenêtre étroite. Contrôlé à l’écran en fenêtre étroite (bandeau, bouton principal, sélecteur de langue).
- [ ] Pour un outil gratuit, vérifier la graphie `DDLP [nom en minuscules] Toolkit` dans l’interface, l’installateur, les raccourcis, la page de téléchargement et la documentation, selon le canal de livraison. Vérifié dans l’interface, les propriétés de l’installateur et de l’exécutable, les avertissements, l’historique, les notices et le README. Raccourcis et page de téléchargement à contrôler après installation.
- [ ] La marque et la signature « Un outil DDLP Lab » ouvrent le site officiel. Le lien de contact ouvre la page DDLP Lab correspondante. Si les rapports reprennent le pied de page, vérifier aussi les liens d’un rapport exporté. Le parcours métier reste utilisable hors ligne pour un outil local. En-tête, « Un outil DDLP Lab » et « Parler d’un besoin d’automatisation » sont des liens vers `https://ddlp.ovh/` et `https://ddlp.ovh/contact/` (pied de page contrôlé en français et en allemand, sans mention d’auteur : sa présentation est centralisée sur le site). Le clic sur chaque lien n’a pas été rejoué ; le rapport CSV ne reprend pas le pied de page.
- [ ] Le slash du logo reprend l’orange signal `#FF6339` et l’inclinaison du site DDLP Lab. L’icône produit respecte la famille graphique et reste reconnaissable à 16 et 32 px sur fond clair et sombre. Sous Windows, vérifier le même pictogramme dans la fenêtre, le raccourci et l’installateur. Trait de marque en `--ddlp-brand-slash`, incliné à −60°, vérifié dans le navigateur. Icône à 16 et 32 px, fenêtre, raccourci et installateur non revus.
- [x] L’écran principal et chaque parcours utilisable directement affichent l’en-tête DDLP Lab, le titre et l’introduction, puis le bandeau d’usage avant la première action métier. Le bandeau commence par « Outil interne DDLP, partagé tel quel. », résume la limite et le contrôle à effectuer, et ouvre le texte complet hors ligne dans les langues proposées.
- [ ] Le guide correspond aux libellés, aux valeurs par défaut et aux fonctions de cette version. Aucun guide utilisateur dans le dépôt ; le README tient lieu de description du produit.
- [x] La version et l’édition affichées correspondent au paquet. L’historique livré décrit cette version et reflète son statut de distribution. La 0.5.0 est marquée « préparation locale, non distribuée ».
- [x] Pour un installateur Windows, la version affichée, le nom de l’installateur et la première entrée de l’historique embarqué concordent. Version 0.5.0 dans l’interface, le nom du fichier, `CHANGELOG.txt` livré et les propriétés (produit 0.5.0, fichier 0.5.0.0).
- [x] Sous Windows, vérifier le nom public, l’éditeur DDLP Lab et la version dans les propriétés de l’installateur et de l’exécutable installé. Lors d’un renommage, vérifier la continuité de l’`AppId`, des commandes et des chemins de données. Propriétés lues sur l’installateur et sur l’exécutable du dossier construit (produit « DDLP pdf2dxf Toolkit », éditeur « DDLP Lab »). `AppId`, commandes, nom de l’exécutable et dossier de données inchangés. L’exécutable installé reste à relire après installation.
- [ ] Pour un outil qui conserve des données utilisateur, la mise à niveau garde les données existantes et le parcours de reprise fonctionne. Le dossier de données garde son nom ; la mise à niveau depuis la 0.4.0 n’a pas été rejouée.
- [x] La licence de cette édition, l’historique et les crédits s’ouvrent depuis l’interface ou sont accessibles selon le mode de livraison.
- [x] Les notices couvrent les dépendances directes, indirectes et incorporées du livrable. Les mentions d’origine et les remerciements sont présents. Régénérées avec `--livrable` par `build.ps1`.
- [ ] Pour une recherche intégrée, vérifier le démarrage en arrière-plan, la limitation de fréquence, la relance manuelle et les résultats « à jour », « version disponible » et « vérification indisponible ». Logique couverte par `tests/test_updates.py` et `tests/test_web.py` ; non rejouée dans la fenêtre installée.
- [ ] Vérifier le lien de téléchargement ou les étapes de mise à jour propres au canal de distribution. Le parcours principal reste utilisable en cas d’échec de la recherche. Le manifeste `latest.json` n’est pas publié (réponse 404 constatée le 2026-11-28).

**Écarts et vérifications restantes** —

- Publier l’installateur puis le manifeste `https://ddlp.ovh/downloads/pdftodxf-toolkit/latest.json` (installateur en ligne avant le manifeste), puis mettre à jour le statut de distribution de l’historique.
- Créer le tag `v0.5.0` avant de publier : l’adresse du code dans les notices, le pied de page et le README pointe sur ce tag.
- Rejouer le parcours complet sur un poste Windows propre depuis l’installateur : installation, raccourcis, mise à niveau depuis la 0.4.0, désinstallation, mise à jour.
- Décision : l’unité des cotes déduite et les calques d’outil sans calque nommé dans le PDF sont conservés (accord du 2026-11-29).
