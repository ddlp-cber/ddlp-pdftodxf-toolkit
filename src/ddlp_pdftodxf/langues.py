# =====================================================
# Fichier : langues.py
# Créé le : 2026-11-28
# Auteur : Cyril Bertez
# Dernière modif : 2026-11-29
# Modifié par : Cyril Bertez
# Version : 1.3.0
# Modifications :
# - 2026-11-29 : Lien « Aide et ressources · NotebookLM » sous l'introduction - CB
# - 2026-11-29 : Pied de page de la charte : lien de contact, mention d'auteur retirée - CB
# - 2026-11-28 : Textes de la recherche de mise à jour - CB
# - 2026-11-28 : Interface et phrases en français, anglais, allemand et polonais - CB
# =====================================================

"""Textes d'interface et traduction des phrases déjà produites par le moteur.

Le moteur continue d'écrire ses motifs en français. Ce module les reconnaît
et les rend dans la langue demandée. Une phrase inconnue reste en français.
Le français est la langue par défaut : traduire(texte, "fr") renvoie le texte tel quel.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

LANGUES = ("fr", "en", "de", "pl")

INTERFACE: dict[str, dict[str, str]] = {
    "aria.marque": {
        "fr": "DDLP Lab, ouvrir le site dans un nouvel onglet",
        "en": "DDLP Lab, open the site in a new tab",
        "de": "DDLP Lab, Website in einem neuen Tab öffnen",
        "pl": "DDLP Lab, otwórz stronę w nowej karcie",
    },
    "local": {
        "fr": "Exécution locale",
        "en": "Runs locally",
        "de": "Lokale Ausführung",
        "pl": "Działa lokalnie",
    },
    "intro": {
        "fr": "Identifiez les planches à convertir, corrigez le tri, puis enregistrez un DXF par planche retenue.",
        "en": "Pick the sheets to convert, adjust the sorting, then save one DXF per kept sheet.",
        "de": "Wählen Sie die Pläne zum Umwandeln, korrigieren Sie die Sortierung und speichern Sie ein DXF je übernommenem Plan.",
        "pl": "Wskaż arkusze do konwersji, popraw podział, potem zapisz jeden DXF na zachowany arkusz.",
    },
    "lien.notebook": {
        "fr": "Aide et ressources · NotebookLM",
        "en": "Help and resources · NotebookLM",
        "de": "Hilfe und Ressourcen · NotebookLM",
        "pl": "Pomoc i materiały · NotebookLM",
    },
    "avis.aria": {
        "fr": "Avertissement d’usage",
        "en": "Use warning",
        "de": "Nutzungshinweis",
        "pl": "Ostrzeżenie o użytkowaniu",
    },
    "avis.titre": {
        "fr": "Outil interne DDLP, partagé tel quel.",
        "en": "Internal DDLP tool, shared as is.",
        "de": "Internes DDLP-Werkzeug, so geteilt, wie es ist.",
        "pl": "Wewnętrzne narzędzie DDLP, udostępnione takim, jakie jest.",
    },
    "avis.corps": {
        "fr": "Il ne convertit que les planches dont l’échelle est certaine et refuse le reste. Vérifiez toujours une cote connue dans votre CAO avant d’utiliser un DXF.",
        "en": "It only converts sheets whose scale is certain and refuses the rest. Always check a known dimension in your CAD program before using a DXF.",
        "de": "Es wandelt nur Pläne um, deren Maßstab sicher ist, und lehnt den Rest ab. Prüfen Sie vor der Verwendung eines DXF immer ein bekanntes Maß in Ihrer CAD-Software.",
        "pl": "Konwertuje tylko arkusze o pewnej skali i odrzuca resztę. Przed użyciem DXF zawsze sprawdź znany wymiar w programie CAD.",
    },
    "avis.lien": {
        "fr": "Lire l’avertissement complet (TXT)",
        "en": "Read the full warning (TXT)",
        "de": "Vollständigen Hinweis lesen (TXT)",
        "pl": "Przeczytaj pełne ostrzeżenie (TXT)",
    },
    "drop.titre": {
        "fr": "Déposez un PDF de planches",
        "en": "Drop a PDF of sheets",
        "de": "PDF mit Plänen ablegen",
        "pl": "Upuść PDF z arkuszami",
    },
    "drop.texte": {
        "fr": "ou sélectionnez un fichier sur cet ordinateur. PDF vectoriel, non protégé.",
        "en": "or select a file on this computer. Vector PDF, not protected.",
        "de": "oder wählen Sie eine Datei auf diesem Computer. Vektor-PDF, nicht geschützt.",
        "pl": "albo wybierz plik na tym komputerze. PDF wektorowy, bez ochrony.",
    },
    "drop.bouton": {
        "fr": "Choisir un PDF",
        "en": "Choose a PDF",
        "de": "PDF wählen",
        "pl": "Wybierz PDF",
    },
    "statut.initial": {
        "fr": "Le PDF reste sur cet ordinateur. La lecture ne modifie pas le fichier.",
        "en": "The PDF stays on this computer. Reading does not modify the file.",
        "de": "Das PDF bleibt auf diesem Computer. Das Lesen ändert die Datei nicht.",
        "pl": "PDF zostaje na tym komputerze. Odczyt nie zmienia pliku.",
    },
    "eyebrow.planches": {"fr": "Planches", "en": "Sheets", "de": "Pläne", "pl": "Arkusze"},
    "rapport": {"fr": "Rapport CSV", "en": "CSV report", "de": "CSV-Bericht", "pl": "Raport CSV"},
    "retablir": {
        "fr": "Revenir au tri proposé",
        "en": "Restore the suggested sorting",
        "de": "Zur vorgeschlagenen Sortierung zurück",
        "pl": "Wróć do proponowanego podziału",
    },
    "export.statut": {
        "fr": "L’enregistrement télécharge une archive. Chaque DXF porte le nom de sa planche. Le PDF source reste intact.",
        "en": "Saving downloads an archive. Each DXF is named after its sheet. The source PDF stays intact.",
        "de": "Das Speichern lädt ein Archiv herunter. Jedes DXF trägt den Namen seines Plans. Das Quell-PDF bleibt unverändert.",
        "pl": "Zapis pobiera archiwum. Każdy DXF nosi nazwę swojego arkusza. Źródłowy PDF pozostaje nietknięty.",
    },
    "export.statut.natif": {
        "fr": "L’enregistrement ouvre la boîte « Enregistrer sous » : une archive contient un DXF par planche, nommé d’après la planche. Le PDF source reste intact.",
        "en": "Saving opens the Save As dialog: one archive holds one DXF per sheet, named after the sheet. The source PDF stays intact.",
        "de": "Das Speichern öffnet « Speichern unter »: ein Archiv enthält ein DXF je Plan, benannt nach dem Plan. Das Quell-PDF bleibt unverändert.",
        "pl": "Zapis otwiera okno « Zapisz jako »: archiwum zawiera jeden DXF na arkusz, nazwany według arkusza. Źródłowy PDF pozostaje nietknięty.",
    },
    "download": {"fr": "Enregistrer les DXF", "en": "Save the DXF files", "de": "DXF speichern", "pl": "Zapisz pliki DXF"},
    "download.n": {
        "fr": "Enregistrer {n} DXF",
        "en": "Save {n} DXF",
        "de": "{n} DXF speichern",
        "pl": "Zapisz {n} DXF",
    },
    "credit.titre": {"fr": "Un outil DDLP Lab", "en": "A DDLP Lab tool", "de": "Ein Werkzeug von DDLP Lab", "pl": "Narzędzie DDLP Lab"},
    "credit.contact": {
        "fr": "Parler d’un besoin d’automatisation",
        "en": "Talk about an automation need",
        "de": "Über einen Automatisierungsbedarf sprechen",
        "pl": "Porozmawiaj o potrzebie automatyzacji",
    },
    "lien.avertissement": {
        "fr": "Avertissement d’usage (TXT)",
        "en": "Use warning (TXT)",
        "de": "Nutzungshinweis (TXT)",
        "pl": "Ostrzeżenie o użytkowaniu (TXT)",
    },
    "lien.historique": {
        "fr": "Historique des versions (TXT)",
        "en": "Version history (TXT)",
        "de": "Versionshistorie (TXT)",
        "pl": "Historia wersji (TXT)",
    },
    "lien.licence": {
        "fr": "Licence AGPL-3.0 (TXT)",
        "en": "AGPL-3.0 licence (TXT)",
        "de": "Lizenz AGPL-3.0 (TXT)",
        "pl": "Licencja AGPL-3.0 (TXT)",
    },
    "lien.source": {
        "fr": "Code source (v{version})",
        "en": "Source code (v{version})",
        "de": "Quelltext (v{version})",
        "pl": "Kod źródłowy (v{version})",
    },
    "lien.notices": {
        "fr": "Composants open source et remerciements (TXT)",
        "en": "Open-source components and acknowledgements (TXT)",
        "de": "Open-Source-Komponenten und Danksagungen (TXT)",
        "pl": "Komponenty open source i podziękowania (TXT)",
    },
    "confirm.eyebrow": {"fr": "Enregistrement", "en": "Save", "de": "Speichern", "pl": "Zapis"},
    "confirm.titre": {"fr": "Enregistrer les DXF", "en": "Save the DXF files", "de": "DXF speichern", "pl": "Zapisz pliki DXF"},
    "confirm.titre.n": {
        "fr": "Enregistrer {n} DXF",
        "en": "Save {n} DXF",
        "de": "{n} DXF speichern",
        "pl": "Zapisz {n} DXF",
    },
    "confirm.hint": {
        "fr": "Le navigateur télécharge une archive de ces fichiers. Le PDF source n’est pas modifié.",
        "en": "The browser downloads an archive of these files. The source PDF is not modified.",
        "de": "Der Browser lädt ein Archiv dieser Dateien herunter. Das Quell-PDF wird nicht verändert.",
        "pl": "Przeglądarka pobiera archiwum tych plików. Źródłowy PDF nie jest zmieniany.",
    },
    "confirm.hint.natif": {
        "fr": "Une archive de ces fichiers sera enregistrée à l’endroit que vous choisirez. Le PDF source n’est pas modifié.",
        "en": "An archive of these files will be saved where you choose. The source PDF is not modified.",
        "de": "Ein Archiv dieser Dateien wird am gewählten Ort gespeichert. Das Quell-PDF wird nicht verändert.",
        "pl": "Archiwum tych plików zostanie zapisane we wskazanym miejscu. Źródłowy PDF nie jest zmieniany.",
    },
    "annuler": {"fr": "Annuler", "en": "Cancel", "de": "Abbrechen", "pl": "Anuluj"},
    "enregistrer": {"fr": "Enregistrer", "en": "Save", "de": "Speichern", "pl": "Zapisz"},
    "langue": {"fr": "Langue", "en": "Language", "de": "Sprache", "pl": "Język"},
    "bandeau": {
        "fr": "Les libellés du cartouche sont lus en français seulement. Une seule échelle écrite 1:100 (deux-points) suffit à convertir la planche. Le numéro de plan et le titre ne nomment pas le fichier. Mesurez une cote connue dans la CAO.",
        "en": "Title-block labels are read in French only. A single scale written 1:100 (with a colon) is enough to convert the sheet. The drawing number and title are not used to name the file. Measure a known dimension in your CAD program.",
        "de": "Schriftfeldbezeichnungen werden nur auf Französisch gelesen. Ein einzelner Maßstab 1:100 (mit Doppelpunkt) genügt, um den Plan umzuwandeln. Plannummer und Titel benennen die Datei nicht. Messen Sie ein bekanntes Maß in Ihrer CAD-Software.",
        "pl": "Etykiety tabliczki są czytane tylko po francusku. Pojedyncza skala zapisana jako 1:100 (z dwukropkiem) wystarcza, aby przekonwertować arkusz. Numer rysunku i tytuł nie służą do nazwania pliku. Zmierz znany wymiar w programie CAD.",
    },
    "un.pdf": {
        "fr": "Déposez un seul PDF à la fois.",
        "en": "Drop only one PDF at a time.",
        "de": "Legen Sie nur ein PDF auf einmal ab.",
        "pl": "Upuść tylko jeden PDF naraz.",
    },
    "lecture": {
        "fr": "Lecture des planches… un PDF très détaillé peut demander plusieurs dizaines de secondes.",
        "en": "Reading the sheets… a very detailed PDF can take several tens of seconds.",
        "de": "Pläne werden gelesen… ein sehr detailliertes PDF kann mehrere zehn Sekunden dauern.",
        "pl": "Odczyt arkuszy… bardzo szczegółowy PDF może zająć kilkadziesiąt sekund.",
    },
    "pdf.vide": {
        "fr": "Choisissez un fichier PDF non vide.",
        "en": "Choose a non-empty PDF file.",
        "de": "Wählen Sie eine nicht leere PDF-Datei.",
        "pl": "Wybierz niepusty plik PDF.",
    },
    "lecture.impossible": {
        "fr": "Impossible de lire ce PDF.",
        "en": "This PDF cannot be read.",
        "de": "Dieses PDF kann nicht gelesen werden.",
        "pl": "Nie można odczytać tego PDF.",
    },
    "aucune.page": {
        "fr": "Ce PDF ne contient aucune page.",
        "en": "This PDF contains no pages.",
        "de": "Dieses PDF enthält keine Seiten.",
        "pl": "Ten PDF nie zawiera żadnej strony.",
    },
    "lecture.finie": {
        "fr": "Lecture terminée. Le PDF source n’a pas été modifié.",
        "en": "Reading finished. The source PDF was not modified.",
        "de": "Lesen beendet. Das Quell-PDF wurde nicht verändert.",
        "pl": "Odczyt zakończony. Źródłowy PDF nie został zmieniony.",
    },
    "rapport.echec": {
        "fr": "L’enregistrement du rapport a échoué.",
        "en": "The report could not be saved.",
        "de": "Der Bericht konnte nicht gespeichert werden.",
        "pl": "Nie udało się zapisać raportu.",
    },
    "rapport.annule": {
        "fr": "Enregistrement du rapport annulé.",
        "en": "Report save cancelled.",
        "de": "Speichern des Berichts abgebrochen.",
        "pl": "Zapis raportu anulowany.",
    },
    "rapport.ok": {
        "fr": "Rapport enregistré : {fichier}.",
        "en": "Report saved: {fichier}.",
        "de": "Bericht gespeichert: {fichier}.",
        "pl": "Raport zapisany: {fichier}.",
    },
    "metric.pages": {"fr": "Pages", "en": "Pages", "de": "Seiten", "pl": "Strony"},
    "metric.dxf": {"fr": "DXF à enregistrer", "en": "DXF to save", "de": "DXF zu speichern", "pl": "DXF do zapisu"},
    "metric.ecartees": {"fr": "Pages écartées", "en": "Pages set aside", "de": "Verworfene Seiten", "pl": "Odrzucone strony"},
    "synthese.aucun": {
        "fr": "Aucun DXF à enregistrer.",
        "en": "No DXF to save.",
        "de": "Kein DXF zu speichern.",
        "pl": "Brak DXF do zapisu.",
    },
    "synthese.dxf.one": {
        "fr": "{n} DXF sera enregistré.",
        "en": "{n} DXF will be saved.",
        "de": "{n} DXF wird gespeichert.",
        "pl": "{n} DXF zostanie zapisany.",
    },
    "synthese.dxf.other": {
        "fr": "{n} DXF seront enregistrés.",
        "en": "{n} DXF will be saved.",
        "de": "{n} DXF werden gespeichert.",
        "pl": "{n} DXF zostanie zapisanych.",
    },
    "synthese.dxf.few": {"pl": "{n} DXF zostaną zapisane."},
    "synthese.dxf.many": {"pl": "{n} DXF zostanie zapisanych."},
    "synthese.sans": {
        "fr": "Dont {n} sans échelle (échelle papier 1:1, à régler dans la CAO).",
        "en": "Including {n} without scale (paper scale 1:1, to set in CAD).",
        "de": "Davon {n} ohne Maßstab (Papiermaßstab 1:1, in der CAD einzustellen).",
        "pl": "W tym {n} bez skali (skala papieru 1:1, do ustawienia w CAD).",
    },
    "synthese.ecartees.one": {
        "fr": "{n} page écartée.",
        "en": "{n} page set aside.",
        "de": "{n} Seite verworfen.",
        "pl": "{n} strona odrzucona.",
    },
    "synthese.ecartees.other": {
        "fr": "{n} pages écartées.",
        "en": "{n} pages set aside.",
        "de": "{n} Seiten verworfen.",
        "pl": "{n} stron odrzuconych.",
    },
    "synthese.ecartees.few": {"pl": "{n} strony odrzucone."},
    "synthese.ecartees.many": {"pl": "{n} stron odrzuconych."},
    "synthese.bloquees.one": {
        "fr": "{n} page gardée mais non exportable (échelle absente), exclue de l’export.",
        "en": "{n} page kept but not exportable (scale missing), left out of the export.",
        "de": "{n} Seite übernommen, aber nicht exportierbar (Maßstab fehlt), vom Export ausgeschlossen.",
        "pl": "{n} strona zachowana, ale nieeksportowalna (brak skali), wyłączona z eksportu.",
    },
    "synthese.bloquees.other": {
        "fr": "{n} pages gardées mais non exportables (échelle absente), exclues de l’export.",
        "en": "{n} pages kept but not exportable (scale missing), left out of the export.",
        "de": "{n} Seiten übernommen, aber nicht exportierbar (Maßstab fehlt), vom Export ausgeschlossen.",
        "pl": "{n} stron zachowanych, ale nieeksportowalnych (brak skali), wyłączonych z eksportu.",
    },
    "synthese.bloquees.few": {"pl": "{n} strony zachowane, ale nieeksportowalne (brak skali), wyłączone z eksportu."},
    "synthese.bloquees.many": {"pl": "{n} stron zachowanych, ale nieeksportowalnych (brak skali), wyłączonych z eksportu."},
    "page.n": {"fr": "Page {n}", "en": "Page {n}", "de": "Seite {n}", "pl": "Strona {n}"},
    "sans.titre": {
        "fr": "Sans titre de cartouche",
        "en": "No title-block title",
        "de": "Kein Schriftfeldtitel",
        "pl": "Brak tytułu tabliczki",
    },
    "id.page": {"fr": "{id} · page {n}", "en": "{id} · page {n}", "de": "{id} · Seite {n}", "pl": "{id} · strona {n}"},
    "tri.modifie": {"fr": "Tri modifié. ", "en": "Sorting changed. ", "de": "Sortierung geändert. ", "pl": "Podział zmieniony. "},
    "raison.sans": {
        "fr": "Export sans échelle demandé pour cette page.",
        "en": "Export without scale requested for this page.",
        "de": "Export ohne Maßstab für diese Seite angefordert.",
        "pl": "Dla tej strony żądano eksportu bez skali.",
    },
    "decision.aria": {
        "fr": "Décision pour {id}",
        "en": "Decision for {id}",
        "de": "Entscheidung für {id}",
        "pl": "Decyzja dla {id}",
    },
    "garder": {"fr": "Garder", "en": "Keep", "de": "Übernehmen", "pl": "Zachowaj"},
    "ecarter": {"fr": "Écarter", "en": "Set aside", "de": "Verwerfen", "pl": "Odrzuć"},
    "voir.aria": {"fr": "Voir la page {n}", "en": "View page {n}", "de": "Seite {n} ansehen", "pl": "Zobacz stronę {n}"},
    "voir": {"fr": "Voir", "en": "View", "de": "Ansehen", "pl": "Zobacz"},
    "ouvrir": {
        "fr": "Ouvrir dans mon lecteur PDF",
        "en": "Open in my PDF reader",
        "de": "In meinem PDF-Programm öffnen",
        "pl": "Otwórz w moim czytniku PDF",
    },
    "vignette.alt": {
        "fr": "Vignette de la page {n}",
        "en": "Thumbnail of page {n}",
        "de": "Vorschaubild der Seite {n}",
        "pl": "Miniatura strony {n}",
    },
    "sans.bouton": {
        "fr": "Convertir sans échelle (à régler dans la CAO)",
        "en": "Convert without scale (to set in CAD)",
        "de": "Ohne Maßstab umwandeln (in der CAD einzustellen)",
        "pl": "Konwertuj bez skali (do ustawienia w CAD)",
    },
    "sans.possible": {
        "fr": "Page vectorielle dont l’échelle n’a pas pu être lue (texte vectorisé, échelle absente ou ambiguë). Vous pouvez la convertir à l’échelle du papier et régler le facteur dans votre CAO.",
        "en": "Vector page whose scale could not be read (outlined text, missing or ambiguous scale). You can convert it at paper scale and set the factor in your CAD program.",
        "de": "Vektorseite, deren Maßstab nicht gelesen werden konnte (in Linien umgewandelter Text, fehlender oder mehrdeutiger Maßstab). Sie können sie im Papiermaßstab umwandeln und den Faktor in Ihrer CAD-Software einstellen.",
        "pl": "Strona wektorowa, której skali nie udało się odczytać (tekst zamieniony w linie, skala nieobecna lub niejednoznaczna). Możesz przekonwertować ją w skali papieru i ustawić współczynnik w programie CAD.",
    },
    "sans.actif": {
        "fr": "Sans échelle. Le DXF sera à l’échelle du papier (1:1, en mm) : mesurez une cote connue dans votre CAO et mettez le dessin à l’échelle avant tout usage. Aucun contrôle des cotes n’est possible. Fichier : {fichier}.",
        "en": "No scale. The DXF will be at paper scale (1:1, in mm): measure a known dimension in your CAD program and scale the drawing before any use. Dimensions cannot be checked. File: {fichier}.",
        "de": "Ohne Maßstab. Das DXF liegt im Papiermaßstab vor (1:1, in mm): messen Sie ein bekanntes Maß in Ihrer CAD-Software und skalieren Sie die Zeichnung vor jeder Verwendung. Eine Kontrolle der Maße ist nicht möglich. Datei: {fichier}.",
        "pl": "Bez skali. DXF będzie w skali papieru (1:1, w mm): zmierz znany wymiar w programie CAD i przeskaluj rysunek przed użyciem. Kontrola wymiarów jest niemożliwa. Plik: {fichier}.",
    },
    "echelle.suite": {
        "fr": "Pour l’exporter malgré tout, cliquez sur « Convertir sans échelle » ci-dessus ; sinon elle sera ignorée.",
        "en": "To export it anyway, click “Convert without scale” above; otherwise it will be ignored.",
        "de": "Um sie trotzdem zu exportieren, klicken Sie oben auf « Ohne Maßstab umwandeln »; sonst wird sie übergangen.",
        "pl": "Aby mimo to ją wyeksportować, kliknij powyżej « Konwertuj bez skali »; w przeciwnym razie zostanie pominięta.",
    },
    "echelle.inventee": {
        "fr": "Aucune échelle n’est inventée.",
        "en": "No scale is invented.",
        "de": "Es wird kein Maßstab erfunden.",
        "pl": "Skala nie jest wymyślana.",
    },
    "echelle.absente.long": {
        "fr": "Échelle absente du cartouche. Cette page n’est pas exportée pour l’instant. {suite}",
        "en": "Scale missing from the title block. This page is not exported for now. {suite}",
        "de": "Maßstab im Schriftfeld fehlt. Diese Seite wird vorerst nicht exportiert. {suite}",
        "pl": "Brak skali w tabliczce. Ta strona nie jest na razie eksportowana. {suite}",
    },
    "controle.cours": {
        "fr": "Contrôle des cotes en cours…",
        "en": "Checking dimensions…",
        "de": "Maße werden geprüft…",
        "pl": "Sprawdzanie wymiarów…",
    },
    "emprise": {
        "fr": "Emprise exportée : {l} m × {h} m, fenêtre de dessin de la page.",
        "en": "Exported extent: {l} m × {h} m, drawing window of the page.",
        "de": "Exportierte Ausdehnung: {l} m × {h} m, Zeichenfenster der Seite.",
        "pl": "Eksportowany zasięg: {l} m × {h} m, okno rysunku strony.",
    },
    "verdict.verifiee": {
        "fr": "Échelle vérifiée : {message}",
        "en": "Scale verified: {message}",
        "de": "Maßstab geprüft: {message}",
        "pl": "Skala sprawdzona: {message}",
    },
    "verdict.non": {
        "fr": "Échelle non vérifiée. ",
        "en": "Scale not verified. ",
        "de": "Maßstab nicht geprüft. ",
        "pl": "Skala niesprawdzona. ",
    },
    "verdict.suspecte": {
        "fr": "Échelle suspecte. ",
        "en": "Scale suspect. ",
        "de": "Maßstab zweifelhaft. ",
        "pl": "Skala podejrzana. ",
    },
    "verdict.partielle": {
        "fr": "Échelle partiellement vérifiée. ",
        "en": "Scale partly verified. ",
        "de": "Maßstab teilweise geprüft. ",
        "pl": "Skala sprawdzona częściowo. ",
    },
    "cotes.sans.one": {
        "fr": "Cote sans trait unique : {liste}.",
        "en": "Dimension without a single line: {liste}.",
        "de": "Maß ohne eindeutige Linie: {liste}.",
        "pl": "Wymiar bez jednego odcinka: {liste}.",
    },
    "cotes.sans.other": {
        "fr": "Cotes sans trait unique : {liste}.",
        "en": "Dimensions without a single line: {liste}.",
        "de": "Maße ohne eindeutige Linie: {liste}.",
        "pl": "Wymiarów bez jednego odcinka: {liste}.",
    },
    "cotes.sans.few": {"pl": "Wymiary bez jednego odcinka: {liste}."},
    "cotes.sans.many": {"pl": "Wymiarów bez jednego odcinka: {liste}."},
    "cartouche.title": {
        "fr": "Cartouche repéré",
        "en": "Title block found",
        "de": "Schriftfeld erkannt",
        "pl": "Tabliczka rozpoznana",
    },
    "cartouche.non": {
        "fr": "Cartouche non repéré.",
        "en": "Title block not found.",
        "de": "Schriftfeld nicht erkannt.",
        "pl": "Tabliczka nierozpoznana.",
    },
    "cartouche.oui": {
        "fr": "Cartouche repéré (cadre orange sur la vignette).",
        "en": "Title block found (orange frame on the thumbnail).",
        "de": "Schriftfeld erkannt (oranger Rahmen auf dem Vorschaubild).",
        "pl": "Tabliczka rozpoznana (pomarańczowa ramka na miniaturze).",
    },
    "cartouche.libre": {
        "fr": "Cartouche repéré, bordure non trouvée (cadre orange en pointillés).",
        "en": "Title block found, border not found (dashed orange frame).",
        "de": "Schriftfeld erkannt, Rand nicht gefunden (orange gestrichelter Rahmen).",
        "pl": "Tabliczka rozpoznana, obramowania nie znaleziono (przerywana pomarańczowa ramka).",
    },
    "echelle.non.retenue": {
        "fr": "{lues} · non retenue",
        "en": "{lues} · not kept",
        "de": "{lues} · nicht übernommen",
        "pl": "{lues} · nieprzyjęta",
    },
    "echelle.absente.courte": {
        "fr": "échelle absente",
        "en": "scale missing",
        "de": "Maßstab fehlt",
        "pl": "brak skali",
    },
    "meta.images": {
        "fr": "{echelle} · images {pct}",
        "en": "{echelle} · images {pct}",
        "de": "{echelle} · Bilder {pct}",
        "pl": "{echelle} · obrazy {pct}",
    },
    "ouverture": {"fr": "Ouverture…", "en": "Opening…", "de": "Wird geöffnet…", "pl": "Otwieranie…"},
    "ouverture.ok": {
        "fr": "Page ouverte dans votre lecteur PDF.",
        "en": "Page opened in your PDF reader.",
        "de": "Seite in Ihrem PDF-Programm geöffnet.",
        "pl": "Strona otwarta w czytniku PDF.",
    },
    "ouverture.impossible": {
        "fr": "Ouverture impossible.",
        "en": "Cannot open.",
        "de": "Öffnen nicht möglich.",
        "pl": "Nie można otworzyć.",
    },
    "controle.impossible": {
        "fr": "Contrôle impossible.",
        "en": "Check impossible.",
        "de": "Prüfung nicht möglich.",
        "pl": "Sprawdzenie niemożliwe.",
    },
    "conversion": {
        "fr": "Conversion en cours… une planche très détaillée peut demander jusqu’à une minute, ne fermez pas la page.",
        "en": "Converting… a very detailed sheet can take up to a minute, do not close the page.",
        "de": "Umwandlung läuft… ein sehr detaillierter Plan kann bis zu einer Minute dauern, schließen Sie die Seite nicht.",
        "pl": "Konwersja… bardzo szczegółowy arkusz może zająć do minuty, nie zamykaj strony.",
    },
    "enregistrement.echec": {
        "fr": "L’enregistrement a échoué.",
        "en": "Saving failed.",
        "de": "Speichern fehlgeschlagen.",
        "pl": "Zapis nie powiódł się.",
    },
    "enregistrement.annule": {
        "fr": "Enregistrement annulé. Aucun fichier n’a été écrit.",
        "en": "Save cancelled. No file was written.",
        "de": "Speichern abgebrochen. Es wurde keine Datei geschrieben.",
        "pl": "Zapis anulowany. Nie zapisano żadnego pliku.",
    },
    "archive.ok": {
        "fr": "Archive enregistrée : {fichier} ({n} DXF). Le PDF source est intact.",
        "en": "Archive saved: {fichier} ({n} DXF). The source PDF is intact.",
        "de": "Archiv gespeichert: {fichier} ({n} DXF). Das Quell-PDF ist unverändert.",
        "pl": "Archiwum zapisane: {fichier} ({n} DXF). Źródłowy PDF jest nietknięty.",
    },
    "archive.telechargee": {
        "fr": "Archive téléchargée : {n} DXF. Le PDF source est intact.",
        "en": "Archive downloaded: {n} DXF. The source PDF is intact.",
        "de": "Archiv heruntergeladen: {n} DXF. Das Quell-PDF ist unverändert.",
        "pl": "Archiwum pobrane: {n} DXF. Źródłowy PDF jest nietknięty.",
    },
    "confirm.marque": {
        "fr": "SANS ÉCHELLE (papier 1:1)",
        "en": "NO SCALE (paper 1:1)",
        "de": "OHNE MASSSTAB (Papier 1:1)",
        "pl": "BEZ SKALI (papier 1:1)",
    },
    "confirm.non.verifiee": {
        "fr": "échelle non vérifiée",
        "en": "scale not verified",
        "de": "Maßstab nicht geprüft",
        "pl": "skala niesprawdzona",
    },
    "confirm.sans.one": {
        "fr": "{n} planche est exportée sans échelle, à l’échelle du papier (1:1, en mm). Mesurez une cote connue dans votre CAO et mettez ce dessin à l’échelle avant tout usage.",
        "en": "{n} sheet is exported without scale, at paper scale (1:1, in mm). Measure a known dimension in your CAD program and scale this drawing before any use.",
        "de": "{n} Plan wird ohne Maßstab exportiert, im Papiermaßstab (1:1, in mm). Messen Sie ein bekanntes Maß in Ihrer CAD-Software und skalieren Sie diese Zeichnung vor jeder Verwendung.",
        "pl": "{n} arkusz jest eksportowany bez skali, w skali papieru (1:1, w mm). Zmierz znany wymiar w programie CAD i przeskaluj ten rysunek przed użyciem.",
    },
    "confirm.sans.other": {
        "fr": "{n} planches sont exportées sans échelle, à l’échelle du papier (1:1, en mm). Mesurez une cote connue dans votre CAO et mettez ces dessins à l’échelle avant tout usage.",
        "en": "{n} sheets are exported without scale, at paper scale (1:1, in mm). Measure a known dimension in your CAD program and scale these drawings before any use.",
        "de": "{n} Pläne werden ohne Maßstab exportiert, im Papiermaßstab (1:1, in mm). Messen Sie ein bekanntes Maß in Ihrer CAD-Software und skalieren Sie diese Zeichnungen vor jeder Verwendung.",
        "pl": "{n} arkuszy jest eksportowanych bez skali, w skali papieru (1:1, w mm). Zmierz znany wymiar w programie CAD i przeskaluj te rysunki przed użyciem.",
    },
    "confirm.sans.few": {
        "pl": "{n} arkusze są eksportowane bez skali, w skali papieru (1:1, w mm). Zmierz znany wymiar w programie CAD i przeskaluj te rysunki przed użyciem.",
    },
    "confirm.sans.many": {
        "pl": "{n} arkuszy jest eksportowanych bez skali, w skali papieru (1:1, w mm). Zmierz znany wymiar w programie CAD i przeskaluj te rysunki przed użyciem.",
    },
    "confirm.controle.one": {
        "fr": "{n} planche n’a aucune cote contrôlée sur un trait. Mesurez une dimension connue dans la CAO avant d’utiliser ce DXF.",
        "en": "{n} sheet has no dimension checked against a line. Measure a known dimension in CAD before using this DXF.",
        "de": "{n} Plan hat kein Maß, das an einer Linie geprüft wurde. Messen Sie ein bekanntes Maß in der CAD, bevor Sie dieses DXF verwenden.",
        "pl": "{n} arkusz nie ma wymiaru sprawdzonego na odcinku. Zmierz znany wymiar w CAD przed użyciem tego DXF.",
    },
    "confirm.controle.other": {
        "fr": "{n} planches n’ont aucune cote contrôlée sur un trait. Mesurez une dimension connue dans la CAO avant d’utiliser ces DXF.",
        "en": "{n} sheets have no dimension checked against a line. Measure a known dimension in CAD before using these DXF files.",
        "de": "{n} Pläne haben kein Maß, das an einer Linie geprüft wurde. Messen Sie ein bekanntes Maß in der CAD, bevor Sie diese DXF verwenden.",
        "pl": "{n} arkuszy nie ma wymiaru sprawdzonego na odcinku. Zmierz znany wymiar w CAD przed użyciem tych DXF.",
    },
    "confirm.controle.few": {
        "pl": "{n} arkusze nie mają wymiaru sprawdzonego na odcinku. Zmierz znany wymiar w CAD przed użyciem tych DXF.",
    },
    "confirm.controle.many": {
        "pl": "{n} arkuszy nie ma wymiaru sprawdzonego na odcinku. Zmierz znany wymiar w CAD przed użyciem tych DXF.",
    },
    "maj.bouton": {
        "fr": "Rechercher une mise à jour",
        "en": "Check for updates",
        "de": "Nach Updates suchen",
        "pl": "Sprawdź aktualizacje",
    },
    "maj.cours": {
        "fr": "Vérification en cours…",
        "en": "Checking…",
        "de": "Prüfung läuft…",
        "pl": "Sprawdzanie…",
    },
    "maj.a_jour": {
        "fr": "Cette version est à jour.",
        "en": "This version is up to date.",
        "de": "Diese Version ist aktuell.",
        "pl": "Ta wersja jest aktualna.",
    },
    "maj.disponible": {
        "fr": "Version {version} disponible",
        "en": "Version {version} available",
        "de": "Version {version} verfügbar",
        "pl": "Dostępna wersja {version}",
    },
    "maj.indisponible": {
        "fr": "Vérification indisponible pour le moment.",
        "en": "Check unavailable for now.",
        "de": "Prüfung derzeit nicht verfügbar.",
        "pl": "Sprawdzenie chwilowo niedostępne.",
    },
    "csv.sans": {
        "fr": "sans échelle (papier 1:1)",
        "en": "no scale (paper 1:1)",
        "de": "ohne Maßstab (Papier 1:1)",
        "pl": "bez skali (papier 1:1)",
    },
}

_EXACT: dict[str, dict[str, str]] = {
    "peu de tracés vectoriels : page de garde, photographies ou texte seul": {
        "en": "Few vector strokes: cover sheet, photographs or text only.",
        "de": "Wenige Vektorstriche: Deckblatt, Fotos oder nur Text.",
        "pl": "Mało kresek wektorowych: strona tytułowa, fotografie lub sam tekst.",
    },
    "fond cartographique ou image couvrant une grande part de la page, hors dessin vectoriel": {
        "en": "Map or image background covering much of the page, not a vector drawing.",
        "de": "Karten- oder Bildhintergrund über einen großen Teil der Seite, keine Vektorzeichnung.",
        "pl": "Tło mapy lub obrazu pokrywające dużą część strony, nie rysunek wektorowy.",
    },
    "photographies, pas de géométrie à vectoriser": {
        "en": "Photographs, no geometry to vectorise.",
        "de": "Fotos, keine Geometrie zum Vektorisieren.",
        "pl": "Fotografie, brak geometrii do wektoryzacji.",
    },
    "plan de situation : fond cartographique, hors modèle bâtiment": {
        "en": "Location plan: map background, not a building model.",
        "de": "Lageplan: Kartenhintergrund, kein Gebäudemodell.",
        "pl": "Plan sytuacyjny: tło mapy, nie model budynku.",
    },
    "aucun texte lisible (texte vectorisé ou export sans cartouche) : échelle impossible à lire, page non convertie": {
        "en": "No readable text (outlined text or export without a title block): scale cannot be read, sheet not converted.",
        "de": "Kein lesbarer Text (in Linien umgewandelter Text oder Export ohne Schriftfeld): Maßstab nicht lesbar, Plan nicht umgewandelt.",
        "pl": "Brak czytelnego tekstu (tekst zamieniony w linie lub eksport bez tabliczki): skali nie da się odczytać, arkusz nieprzekonwertowany.",
    },
    "deux vues sur la meme planche, exportees ensemble": {
        "en": "Two views on the same sheet, exported together.",
        "de": "Zwei Ansichten auf demselben Plan, gemeinsam exportiert.",
        "pl": "Dwa widoki na tym samym arkuszu, eksportowane razem.",
    },
    "plusieurs facades sur la meme planche, exportees ensemble": {
        "en": "Several elevations on the same sheet, exported together.",
        "de": "Mehrere Ansichten auf demselben Plan, gemeinsam exportiert.",
        "pl": "Kilka elewacji na tym samym arkuszu, eksportowanych razem.",
    },
    "Cartouche non repéré : s'il existe, son contenu est exporté avec le dessin.": {
        "en": "Title block not found: if there is one, its content is exported with the drawing.",
        "de": "Schriftfeld nicht erkannt: falls vorhanden, wird sein Inhalt mit der Zeichnung exportiert.",
        "pl": "Tabliczka nierozpoznana: jeśli istnieje, jej treść jest eksportowana wraz z rysunkiem.",
    },
    "Cartouche repéré sans traits de bordure nets : vérifiez-le sur la planche.": {
        "en": "Title block found without a clear border: check it on the sheet.",
        "de": "Schriftfeld ohne klaren Rand erkannt: prüfen Sie es auf dem Plan.",
        "pl": "Tabliczka rozpoznana bez wyraźnego obramowania: sprawdź ją na arkuszu.",
    },
    "Cartouche repéré sans traits de bordure nets : vérifiez le calque CARTOUCHE.": {
        "en": "Title block found without a clear border: check the CARTOUCHE layer.",
        "de": "Schriftfeld ohne klaren Rand erkannt: prüfen Sie den Layer CARTOUCHE.",
        "pl": "Tabliczka rozpoznana bez wyraźnego obramowania: sprawdź warstwę CARTOUCHE.",
    },
    "Échelle lue dans le dessin, sans libellé « échelle » repéré à côté : vérifiez-la.": {
        "en": "Scale read in the drawing, with no “échelle” label beside it: check it.",
        "de": "Maßstab in der Zeichnung gelesen, ohne die Bezeichnung « échelle » daneben: bitte prüfen.",
        "pl": "Skala odczytana na rysunku, bez etykiety « échelle » obok: sprawdź ją.",
    },
    "Échelle absente du cartouche.": {
        "en": "Scale missing from the title block.",
        "de": "Maßstab im Schriftfeld fehlt.",
        "pl": "Brak skali w tabliczce.",
    },
    "Unité des cotes indéterminée (plusieurs unités donnent des correspondances) : l'échelle n'est pas vérifiée. Mesurez une dimension connue dans la CAO.": {
        "en": "Dimension unit undetermined (several units match): the scale is not verified. Measure a known dimension in CAD.",
        "de": "Maßeinheit unbestimmt (mehrere Einheiten passen): der Maßstab ist nicht geprüft. Messen Sie ein bekanntes Maß in der CAD.",
        "pl": "Jednostka wymiarów nieustalona (pasuje kilka jednostek): skala nie jest sprawdzona. Zmierz znany wymiar w CAD.",
    },
    "Aucune cote chiffrée contrôlable : l'échelle n'est pas vérifiée. Mesurez une dimension connue dans la CAO avant d'utiliser ce DXF.": {
        "en": "No numeric dimension can be checked: the scale is not verified. Measure a known dimension in CAD before using this DXF.",
        "de": "Kein prüfbares Zahlenmaß: der Maßstab ist nicht geprüft. Messen Sie ein bekanntes Maß in der CAD, bevor Sie dieses DXF verwenden.",
        "pl": "Brak wymiaru liczbowego do sprawdzenia: skala nie jest sprawdzona. Zmierz znany wymiar w CAD przed użyciem tego DXF.",
    },
    "Le PDF est vide.": {
        "en": "The PDF is empty.",
        "de": "Das PDF ist leer.",
        "pl": "PDF jest pusty.",
    },
    "Ce PDF est protégé et ne peut pas être lu.": {
        "en": "This PDF is protected and cannot be read.",
        "de": "Dieses PDF ist geschützt und kann nicht gelesen werden.",
        "pl": "Ten PDF jest chroniony i nie można go odczytać.",
    },
    "Échelle absente du cartouche. Cette page ne peut pas être exportée.": {
        "en": "Scale missing from the title block. This page cannot be exported.",
        "de": "Maßstab im Schriftfeld fehlt. Diese Seite kann nicht exportiert werden.",
        "pl": "Brak skali w tabliczce. Tej strony nie można wyeksportować.",
    },
    "Aucune planche à enregistrer.": {
        "en": "No sheet to save.",
        "de": "Kein Plan zu speichern.",
        "pl": "Brak arkusza do zapisu.",
    },
    "Un nom de rapport CSV est attendu.": {
        "en": "A CSV report name is required.",
        "de": "Ein Name für den CSV-Bericht wird erwartet.",
        "pl": "Oczekiwano nazwy raportu CSV.",
    },
    "Demande invalide.": {
        "en": "Invalid request.",
        "de": "Ungültige Anfrage.",
        "pl": "Nieprawidłowe żądanie.",
    },
    "L'enregistrement a échoué. Vérifiez le dossier choisi, puis réessayez.": {
        "en": "Saving failed. Check the chosen folder, then try again.",
        "de": "Speichern fehlgeschlagen. Prüfen Sie den gewählten Ordner und versuchen Sie es erneut.",
        "pl": "Zapis nie powiódł się. Sprawdź wybrany folder i spróbuj ponownie.",
    },
    "Aucune application PDF par défaut n'est installée sur cet ordinateur.": {
        "en": "No default PDF application is installed on this computer.",
        "de": "Auf diesem Computer ist kein Standard-PDF-Programm installiert.",
        "pl": "Na tym komputerze nie ma domyślnej aplikacji PDF.",
    },
    "Transfert incomplet.": {
        "en": "Incomplete transfer.",
        "de": "Unvollständige Übertragung.",
        "pl": "Transfer niekompletny.",
    },
    "Transfert du PDF incomplet.": {
        "en": "Incomplete PDF transfer.",
        "de": "Unvollständige PDF-Übertragung.",
        "pl": "Transfer PDF niekompletny.",
    },
    "Ce PDF dépasse la taille acceptée (200 Mo).": {
        "en": "This PDF exceeds the accepted size (200 MB).",
        "de": "Dieses PDF überschreitet die zulässige Größe (200 MB).",
        "pl": "Ten PDF przekracza dopuszczalny rozmiar (200 MB).",
    },
    "Un fichier PDF est attendu.": {
        "en": "A PDF file is required.",
        "de": "Eine PDF-Datei wird erwartet.",
        "pl": "Oczekiwano pliku PDF.",
    },
    "Cette lecture n'est plus disponible. Ouvrez à nouveau le PDF.": {
        "en": "This reading is no longer available. Open the PDF again.",
        "de": "Dieser Lesevorgang ist nicht mehr verfügbar. Öffnen Sie das PDF erneut.",
        "pl": "Ten odczyt nie jest już dostępny. Otwórz PDF ponownie.",
    },
    "Numéro de page invalide.": {
        "en": "Invalid page number.",
        "de": "Ungültige Seitennummer.",
        "pl": "Nieprawidłowy numer strony.",
    },
    "Page absente.": {
        "en": "Page missing.",
        "de": "Seite fehlt.",
        "pl": "Brak strony.",
    },
    "Impossible de lire ce PDF. Vérifiez que le fichier n'est pas protégé.": {
        "en": "This PDF cannot be read. Check that the file is not protected.",
        "de": "Dieses PDF kann nicht gelesen werden. Prüfen Sie, dass die Datei nicht geschützt ist.",
        "pl": "Nie można odczytać tego PDF. Sprawdź, czy plik nie jest chroniony.",
    },
    "L'enregistrement a échoué. Le détail est dans la fenêtre de l'application.": {
        "en": "Saving failed. The detail is in the application window.",
        "de": "Speichern fehlgeschlagen. Die Einzelheit steht im Anwendungsfenster.",
        "pl": "Zapis nie powiódł się. Szczegół jest w oknie aplikacji.",
    },
    "Impossible d'ouvrir cette page dans votre lecteur PDF. Utilisez « Voir » à la place.": {
        "en": "This page cannot be opened in your PDF reader. Use “View” instead.",
        "de": "Diese Seite kann nicht in Ihrem PDF-Programm geöffnet werden. Verwenden Sie stattdessen « Ansehen ».",
        "pl": "Nie można otworzyć tej strony w czytniku PDF. Użyj « Zobacz ».",
    },
    "L'enregistrement du rapport a échoué. Le détail est dans le journal de l'application.": {
        "en": "The report could not be saved. The detail is in the application log.",
        "de": "Der Bericht konnte nicht gespeichert werden. Die Einzelheit steht im Anwendungsprotokoll.",
        "pl": "Nie udało się zapisać raportu. Szczegół jest w dzienniku aplikacji.",
    },
    "Le contrôle de la page a échoué. Le détail est dans la fenêtre de l'application.": {
        "en": "The page check failed. The detail is in the application window.",
        "de": "Die Prüfung der Seite ist fehlgeschlagen. Die Einzelheit steht im Anwendungsfenster.",
        "pl": "Sprawdzenie strony nie powiodło się. Szczegół jest w oknie aplikacji.",
    },
}

_CARTES = {
    "origine": {
        "près du libellé du cartouche": {
            "en": "next to the title-block label",
            "de": "neben der Schriftfeldbezeichnung",
            "pl": "obok etykiety tabliczki",
        },
        "dans le dessin": {"en": "in the drawing", "de": "in der Zeichnung", "pl": "na rysunku"},
    },
    "endroit": {
        "sur leur calque du PDF": {
            "en": "on their PDF layer",
            "de": "auf ihrem PDF-Layer",
            "pl": "na ich warstwie PDF",
        },
        "sur le calque REMPLI": {"en": "on the REMPLI layer", "de": "auf dem Layer REMPLI", "pl": "na warstwie REMPLI"},
    },
    "nonStandard": {"en": "non-standard ", "de": "nicht genormt ", "pl": "niestandardowy "},
}


@dataclass(frozen=True)
class _Formes:
    one: str
    other: str
    few: str = ""
    many: str = ""
    nombre: str = "n"

    def choisir(self, n: int, langue: str) -> str:
        forme = _variante(n, langue)
        texte = {"one": self.one, "other": self.other, "few": self.few, "many": self.many}[forme]
        return texte or self.other


_Modele = str | _Formes

_MOTIFS: list[tuple[re.Pattern[str], dict[str, _Modele]]] = [
    (
        re.compile(r"^plusieurs échelles sur la page \((?P<lues>.*)\) : échelle non certaine, page non convertie$"),
        {
            "en": "Several scales on the page ({lues}): scale not certain, sheet not converted.",
            "de": "Mehrere Maßstäbe auf der Seite ({lues}): Maßstab nicht sicher, Plan nicht umgewandelt.",
            "pl": "Kilka skal na stronie ({lues}): skala niepewna, arkusz nieprzekonwertowany.",
        },
    ),
    (
        re.compile(r"^échelle absente ou illisible \(lu : (?P<lues>.*)\) : page non convertie$"),
        {
            "en": "Scale missing or unreadable (read: {lues}): sheet not converted.",
            "de": "Maßstab fehlt oder ist unlesbar (gelesen: {lues}): Plan nicht umgewandelt.",
            "pl": "Skala nieobecna lub nieczytelna (odczytano: {lues}): arkusz nieprzekonwertowany.",
        },
    ),
    (
        re.compile(r"^échelle absente ou illisible : page non convertie$"),
        {
            "en": "Scale missing or unreadable: sheet not converted.",
            "de": "Maßstab fehlt oder ist unlesbar: Plan nicht umgewandelt.",
            "pl": "Skala nieobecna lub nieczytelna: arkusz nieprzekonwertowany.",
        },
    ),
    (
        re.compile(
            r"^planche vectorielle au 1:(?P<n>\d+) \(échelle lue (?P<origine>près du libellé du cartouche|dans le dessin)\)$"
        ),
        {
            "en": "Vector sheet at 1:{n} (scale read {origine}).",
            "de": "Vektorplan im Maßstab 1:{n} (Maßstab gelesen {origine}).",
            "pl": "Arkusz wektorowy w skali 1:{n} (skala odczytana {origine}).",
        },
    ),
    (
        re.compile(
            r"^Format de page (?P<fmt>.+) inhabituel pour une planche à l'échelle : "
            r"vérifiez que le PDF n'a pas été réduit à l'impression\.$"
        ),
        {
            "en": "Page size {fmt} is unusual for a scaled sheet: check that the PDF was not reduced when printed.",
            "de": "Blattformat {fmt} ist für einen maßstäblichen Plan ungewöhnlich: prüfen Sie, dass das PDF beim Druck nicht verkleinert wurde.",
            "pl": "Format arkusza {fmt} jest nietypowy dla rysunku w skali: sprawdź, czy PDF nie został zmniejszony przy wydruku.",
        },
    ),
    (
        re.compile(
            r"^(?P<n>\d+) forme\(s\) remplie\(s\) exportée\(s\) en contour "
            r"(?P<ou>sur leur calque du PDF|sur le calque REMPLI) "
            r"\(le remplissage lui-même n'est pas repris\)\.$"
        ),
        {
            "en": _Formes(
                "{n} filled shape exported as an outline {ou} (the fill itself is not kept).",
                "{n} filled shapes exported as outlines {ou} (the fill itself is not kept).",
            ),
            "de": _Formes(
                "{n} gefüllte Form als Kontur exportiert {ou} (die Füllung selbst wird nicht übernommen).",
                "{n} gefüllte Formen als Kontur exportiert {ou} (die Füllung selbst wird nicht übernommen).",
            ),
            "pl": _Formes(
                "{n} wypełniony kształt wyeksportowany jako kontur {ou} (samo wypełnienie nie jest przenoszone).",
                "{n} wypełnionych kształtów wyeksportowanych jako kontur {ou} (samo wypełnienie nie jest przenoszone).",
                "{n} wypełnione kształty wyeksportowane jako kontur {ou} (samo wypełnienie nie jest przenoszone).",
                "{n} wypełnionych kształtów wyeksportowanych jako kontur {ou} (samo wypełnienie nie jest przenoszone).",
            ),
        },
    ),
    (
        re.compile(
            r"^(?P<n>\d+) calque\(s\) du PDF repris tels quels dans le DXF \(aucun calque ajouté par l'outil\)\.$"
        ),
        {
            "en": _Formes(
                "{n} PDF layer copied as-is into the DXF (the tool adds no layer).",
                "{n} PDF layers copied as-is into the DXF (the tool adds no layer).",
            ),
            "de": _Formes(
                "{n} PDF-Layer unverändert ins DXF übernommen (das Werkzeug fügt keinen Layer hinzu).",
                "{n} PDF-Layer unverändert ins DXF übernommen (das Werkzeug fügt keinen Layer hinzu).",
            ),
            "pl": _Formes(
                "{n} warstwa PDF przeniesiona bez zmian do DXF (narzędzie nie dodaje warstwy).",
                "{n} warstw PDF przeniesionych bez zmian do DXF (narzędzie nie dodaje warstwy).",
                "{n} warstwy PDF przeniesione bez zmian do DXF (narzędzie nie dodaje warstwy).",
                "{n} warstw PDF przeniesionych bez zmian do DXF (narzędzie nie dodaje warstwy).",
            ),
        },
    ),
    (
        re.compile(r"^(?P<n>\d+) trait\(s\) de moins de (?P<pt>[0-9.]+) pt ignoré\(s\)\.$"),
        {
            "en": _Formes(
                "{n} stroke shorter than {pt} pt ignored.",
                "{n} strokes shorter than {pt} pt ignored.",
            ),
            "de": _Formes(
                "{n} Strich kürzer als {pt} pt ignoriert.",
                "{n} Striche kürzer als {pt} pt ignoriert.",
            ),
            "pl": _Formes(
                "{n} kreska krótsza niż {pt} pt pominięta.",
                "{n} kresek krótszych niż {pt} pt pominiętych.",
                "{n} kreski krótsze niż {pt} pt pominięte.",
                "{n} kresek krótszych niż {pt} pt pominiętych.",
            ),
        },
    ),
    (
        re.compile(
            r"^Aucune des (?P<n>\d+) cotes ne correspond à un trait voisin, ni en mm, ni en cm, ni en m : "
            r"l'échelle ou la lecture des cotes est peut-être fausse\.$"
        ),
        {
            "en": "None of the {n} dimensions matches a nearby line, in mm, cm or m: the scale or the dimension reading may be wrong.",
            "de": "Keines der {n} Maße passt zu einer benachbarten Linie, weder in mm noch in cm noch in m: der Maßstab oder das Lesen der Maße ist vielleicht falsch.",
            "pl": "Żaden z {n} wymiarów nie pasuje do sąsiedniego odcinka, ani w mm, ani w cm, ani w m: skala albo odczyt wymiarów może być błędny.",
        },
    ),
    (
        re.compile(
            r"^Seulement (?P<ok>\d+) cotes? sur (?P<lues>\d+) retrouvées? sur un trait "
            r"\(unité des cotes : (?P<unite>[^)]+)\) : l'échelle ou l'unité des cotes est peut-être fausse\.$"
        ),
        {
            "en": _Formes(
                "Only {ok} dimension out of {lues} matched a line (dimension unit: {unite}): the scale or the dimension unit may be wrong.",
                "Only {ok} dimensions out of {lues} matched a line (dimension unit: {unite}): the scale or the dimension unit may be wrong.",
                nombre="ok",
            ),
            "de": _Formes(
                "Nur {ok} von {lues} Maßen wurde an einer Linie wiedergefunden (Maßeinheit: {unite}): der Maßstab oder die Maßeinheit ist vielleicht falsch.",
                "Nur {ok} von {lues} Maßen wurden an einer Linie wiedergefunden (Maßeinheit: {unite}): der Maßstab oder die Maßeinheit ist vielleicht falsch.",
                nombre="ok",
            ),
            "pl": _Formes(
                "Tylko {ok} z {lues} wymiarów odnaleziono na odcinku (jednostka: {unite}): skala albo jednostka wymiarów może być błędna.",
                "Tylko {ok} z {lues} wymiarów odnaleziono na odcinku (jednostka: {unite}): skala albo jednostka wymiarów może być błędna.",
                "Tylko {ok} z {lues} wymiarów odnaleziono na odcinku (jednostka: {unite}): skala albo jednostka wymiarów może być błędna.",
                "Tylko {ok} z {lues} wymiarów odnaleziono na odcinku (jednostka: {unite}): skala albo jednostka wymiarów może być błędna.",
                nombre="ok",
            ),
        },
    ),
    (
        re.compile(r"^(?P<ok>\d+) cotes? contrôlées? sur un trait \(unité des cotes : (?P<unite>[^)]+)\)\.$"),
        {
            "en": _Formes(
                "{ok} dimension checked against a line (dimension unit: {unite}).",
                "{ok} dimensions checked against a line (dimension unit: {unite}).",
                nombre="ok",
            ),
            "de": _Formes(
                "{ok} Maß an einer Linie geprüft (Maßeinheit: {unite}).",
                "{ok} Maße an einer Linie geprüft (Maßeinheit: {unite}).",
                nombre="ok",
            ),
            "pl": _Formes(
                "{ok} wymiar sprawdzony na odcinku (jednostka: {unite}).",
                "{ok} wymiarów sprawdzonych na odcinku (jednostka: {unite}).",
                "{ok} wymiary sprawdzone na odcinku (jednostka: {unite}).",
                "{ok} wymiarów sprawdzonych na odcinku (jednostka: {unite}).",
                nombre="ok",
            ),
        },
    ),
    (
        re.compile(
            r"^(?P<ok>\d+) cotes sur (?P<lues>\d+) contrôlées sur un trait \(unité des cotes : (?P<unite>[^)]+)\)\.$"
        ),
        {
            "en": _Formes(
                "{ok} of {lues} dimensions checked against a line (dimension unit: {unite}).",
                "{ok} of {lues} dimensions checked against a line (dimension unit: {unite}).",
                nombre="ok",
            ),
            "de": _Formes(
                "{ok} von {lues} Maßen an einer Linie geprüft (Maßeinheit: {unite}).",
                "{ok} von {lues} Maßen an einer Linie geprüft (Maßeinheit: {unite}).",
                nombre="ok",
            ),
            "pl": _Formes(
                "{ok} z {lues} wymiarów sprawdzono na odcinku (jednostka: {unite}).",
                "{ok} z {lues} wymiarów sprawdzono na odcinku (jednostka: {unite}).",
                "{ok} z {lues} wymiarów sprawdzono na odcinku (jednostka: {unite}).",
                "{ok} z {lues} wymiarów sprawdzono na odcinku (jednostka: {unite}).",
                nombre="ok",
            ),
        },
    ),
    (
        re.compile(r"^(?P<nom>.+) : export sans échelle impossible pour cette page\.$"),
        {
            "en": "{nom}: export without scale is impossible for this page.",
            "de": "{nom}: Export ohne Maßstab ist für diese Seite unmöglich.",
            "pl": "{nom}: eksport bez skali jest dla tej strony niemożliwy.",
        },
    ),
    (
        re.compile(r"^(?P<nom>.+) : échelle absente, export refusé\.$"),
        {
            "en": "{nom}: scale missing, export refused.",
            "de": "{nom}: Maßstab fehlt, Export abgelehnt.",
            "pl": "{nom}: brak skali, eksport odmówiony.",
        },
    ),
    (
        re.compile(r"^(?P<nom>.+) : aucun tracé vectoriel lu, export refusé\.$"),
        {
            "en": "{nom}: no vector stroke read, export refused.",
            "de": "{nom}: kein Vektorstrich gelesen, Export abgelehnt.",
            "pl": "{nom}: nie odczytano kreski wektorowej, eksport odmówiony.",
        },
    ),
    (
        re.compile(r"^(?P<nom>.+) : échelle absente$"),
        {
            "en": "{nom}: scale missing",
            "de": "{nom}: Maßstab fehlt",
            "pl": "{nom}: brak skali",
        },
    ),
    (
        re.compile(r"^Page (?P<page>\d+) absente du PDF\.$"),
        {
            "en": "Page {page} is missing from the PDF.",
            "de": "Seite {page} fehlt im PDF.",
            "pl": "Strony {page} nie ma w PDF.",
        },
    ),
]

_SANS_ECHELLE = {
    "fr": (
        "SANS ÉCHELLE : dessin à l'échelle du papier (1:1, mm). "
        "Mesurer une cote connue et mettre à l'échelle dans la CAO avant tout usage."
    ),
    "en": (
        "NO SCALE: drawing at paper scale (1:1, mm). "
        "Measure a known dimension and scale the drawing in CAD before any use."
    ),
    "de": (
        "OHNE MASSSTAB: Zeichnung im Papiermaßstab (1:1, mm). "
        "Ein bekanntes Maß messen und die Zeichnung vor jeder Verwendung in der CAD skalieren."
    ),
    "pl": (
        "BEZ SKALI: rysunek w skali papieru (1:1, mm). "
        "Zmierzyć znany wymiar i przeskalować rysunek w CAD przed każdym użyciem."
    ),
}

_FILTRE_ARCHIVE = {
    "fr": "Archive ZIP de DXF (*.zip)",
    "en": "DXF ZIP archive (*.zip)",
    "de": "DXF-ZIP-Archiv (*.zip)",
    "pl": "Archiwum ZIP DXF (*.zip)",
}
_FILTRE_CSV = {
    "fr": "Rapport CSV (*.csv)",
    "en": "CSV report (*.csv)",
    "de": "CSV-Bericht (*.csv)",
    "pl": "Raport CSV (*.csv)",
}


def langue_code(valeur: object) -> str:
    """Code parmi fr, en, de, pl. Toute autre valeur, y compris vide, vaut français."""
    texte = str(valeur or "").strip().lower().replace("_", "-")
    code = texte.split("-", 1)[0]
    return code if code in LANGUES else "fr"


def _variante(n: int, langue: str) -> str:
    absolu = abs(n)
    if langue == "pl":
        if absolu % 10 == 1 and absolu % 100 != 11:
            return "one"
        reste = absolu % 10
        if reste in (2, 3, 4) and absolu % 100 not in (12, 13, 14):
            return "few"
        return "many"
    return "one" if absolu == 1 else "other"


def _adapter(groupes: dict[str, str], langue: str) -> dict[str, str]:
    rendu = dict(groupes)
    origine = rendu.get("origine")
    if origine in _CARTES["origine"]:
        rendu["origine"] = _CARTES["origine"][origine][langue]
    endroit = rendu.get("ou")
    if endroit in _CARTES["endroit"]:
        rendu["ou"] = _CARTES["endroit"][endroit][langue]
    fmt = rendu.get("fmt", "")
    if fmt.startswith("non standard "):
        rendu["fmt"] = _CARTES["nonStandard"][langue] + fmt[len("non standard ") :]
    return rendu


def _rendre(modele: _Modele, groupes: dict[str, str], langue: str) -> str:
    if isinstance(modele, _Formes):
        texte = modele.choisir(int(groupes.get(modele.nombre, "0")), langue)
    else:
        texte = modele
    return texte.format(**groupes)


def traduire(texte: str, langue: object) -> str:
    """Phrase du moteur ou de l'API dans la langue demandée. Le français n'est pas réécrit."""
    code = langue_code(langue)
    if code == "fr" or not texte:
        return texte
    if texte in _EXACT:
        return _EXACT[texte][code]
    for motif, modeles in _MOTIFS:
        trouve = motif.fullmatch(texte)
        if trouve is None:
            continue
        groupes = {cle: valeur for cle, valeur in trouve.groupdict().items() if valeur is not None}
        return _rendre(modeles[code], _adapter(groupes, code), code)
    return texte


def texte_sans_echelle(langue: object) -> str:
    """Avertissement écrit dans le DXF. Le calque reste AVERTISSEMENT, le suffixe de fichier aussi."""
    return _SANS_ECHELLE[langue_code(langue)]


def filtre_fichier(langue: object, archive: bool) -> str:
    """Libellé du type de fichier dans la boîte « Enregistrer sous » de Windows."""
    return (_FILTRE_ARCHIVE if archive else _FILTRE_CSV)[langue_code(langue)]


def _modele_json(modele: _Modele) -> str | dict[str, str]:
    if isinstance(modele, str):
        return modele
    rendu = {"one": modele.one, "other": modele.other, "nombre": modele.nombre}
    if modele.few:
        rendu["few"] = modele.few
    if modele.many:
        rendu["many"] = modele.many
    return rendu


def catalogue() -> dict[str, object]:
    """Catalogue servi à l'interface : textes d'écran et phrases du moteur."""
    return {
        "interface": INTERFACE,
        "exact": _EXACT,
        "motifs": [
            {"source": motif.pattern.replace("?P<", "?<"), **{code: _modele_json(modele) for code, modele in modeles.items()}}
            for motif, modeles in _MOTIFS
        ],
        "cartes": _CARTES,
    }
