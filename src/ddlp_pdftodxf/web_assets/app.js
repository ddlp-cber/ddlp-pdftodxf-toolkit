const input = document.querySelector("#file");
const drop = document.querySelector("#drop");
const status = document.querySelector("#status");
const travail = document.querySelector("#travail");
const planches = document.querySelector("#planches");
const download = document.querySelector("#download");
const rapport = document.querySelector("#rapport");
const confirmDialog = document.querySelector("#confirm");
const confirmList = document.querySelector("#confirm-list");
const confirmTitle = document.querySelector("#confirm-title");
const confirmWarning = document.querySelector("#confirm-warning");
const confirmSansEchelle = document.querySelector("#confirm-sans-echelle");
const exportStatus = document.querySelector("#export-status");
const selectLangue = document.querySelector("#langue");
const bandeau = document.querySelector("#bandeau-langue");
// Application Windows : le serveur pose data-updates quand la recherche de mise à jour est active.
const majActive = document.documentElement.hasAttribute("data-updates");
const majBloc = document.querySelector("#maj");
const majBouton = document.querySelector("#maj-bouton");
const majStatut = document.querySelector("#maj-statut");
const majLien = document.querySelector("#maj-lien");
const LIEN_MAJ = /^https:\/\/ddlp\.ovh\//;
// Application Windows : le serveur ouvre « Enregistrer sous » (attribut posé par web.py) au lieu d'un téléchargement.
const natif = document.documentElement.hasAttribute("data-native-export");
const LOCALES = { fr: "fr-FR", en: "en-GB", de: "de-DE", pl: "pl-PL" };
const LIMITES = {
  "deux vues sur la meme planche, exportees ensemble": "Deux vues sur la même planche, exportées ensemble.",
  "plusieurs facades sur la meme planche, exportees ensemble": "Plusieurs façades sur la même planche, exportées ensemble.",
};

let langueUi = langueMemorisee();
let catalogue = null;
let compiles = new Map();
let dossier = null;
let occupation = false;
let lecture = 0;
let ligneStatut = { cle: "statut.initial" };
let ligneExport = { cle: natif ? "export.statut.natif" : "export.statut" };
let etatMaj = { etat: "" };

if (natif) {
  exportStatus.textContent = "L’enregistrement ouvre la boîte « Enregistrer sous » : une archive contient un DXF par planche, nommé d’après la planche. Le PDF source reste intact.";
  document.querySelector("#confirm-hint").textContent = "Une archive de ces fichiers sera enregistrée à l’endroit que vous choisirez. Le PDF source n’est pas modifié.";
}

const echapper = valeur => String(valeur ?? "").replace(/[&<>"']/g, caractere => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[caractere]));

function langueMemorisee() {
  try {
    const code = localStorage.getItem("pdftodxf-langue");
    return ["fr", "en", "de", "pl"].includes(code) ? code : "fr";
  } catch {
    return "fr";
  }
}

function formaterNombre(n) {
  return new Intl.NumberFormat(LOCALES[langueUi] || "fr-FR").format(n);
}

function formaterMesure(n) {
  return new Intl.NumberFormat(LOCALES[langueUi] || "fr-FR", { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(n);
}

function variante(n) {
  const absolu = Math.abs(Number(n));
  if (langueUi === "pl") {
    if (absolu % 10 === 1 && absolu % 100 !== 11) return "one";
    const reste = absolu % 10;
    if (reste >= 2 && reste <= 4 && (absolu % 100 < 12 || absolu % 100 > 14)) return "few";
    return "many";
  }
  return absolu === 1 ? "one" : "other";
}

function t(cle, vars = {}) {
  const paquet = (catalogue && catalogue.interface && catalogue.interface[cle]) || {};
  let texte = paquet[langueUi] || paquet.fr || "";
  if (!texte) return cle;
  for (const [nom, valeur] of Object.entries(vars)) texte = texte.replaceAll(`{${nom}}`, String(valeur));
  return texte;
}

function tN(base, n, vars = {}) {
  const forme = variante(n);
  const candidat = `${base}.${forme}`;
  const paquet = catalogue && catalogue.interface && catalogue.interface[candidat];
  const cle = paquet && paquet[langueUi] ? candidat : `${base}.${forme === "one" ? "one" : "other"}`;
  return t(cle, { ...vars, n: formaterNombre(n) });
}

function preparerGroupes(groupes) {
  const copie = { ...groupes };
  const cartes = (catalogue && catalogue.cartes) || {};
  if (copie.origine && cartes.origine && cartes.origine[copie.origine]) {
    copie.origine = cartes.origine[copie.origine][langueUi] || copie.origine;
  }
  if (copie.ou && cartes.endroit && cartes.endroit[copie.ou]) {
    copie.ou = cartes.endroit[copie.ou][langueUi] || copie.ou;
  }
  if (copie.fmt && copie.fmt.startsWith("non standard ") && cartes.nonStandard) {
    copie.fmt = (cartes.nonStandard[langueUi] || "non standard ") + copie.fmt.slice("non standard ".length);
  }
  return copie;
}

function rendreModele(modele, groupes) {
  let texte = modele;
  if (modele && typeof modele === "object") {
    const n = Number(groupes[modele.nombre || "n"] || 0);
    const forme = variante(n);
    texte = modele[forme] || modele.other || modele.one || "";
  }
  return String(texte).replace(/\{(\w+)\}/g, (_, nom) => groupes[nom] ?? "");
}

function traduireMoteur(texte) {
  if (!texte || langueUi === "fr" || !catalogue) return texte;
  const exact = catalogue.exact && catalogue.exact[texte];
  if (exact && exact[langueUi]) return exact[langueUi];
  for (const motif of catalogue.motifs || []) {
    let reg = compiles.get(motif.source);
    if (!reg) {
      reg = new RegExp(motif.source);
      compiles.set(motif.source, reg);
    }
    const trouve = reg.exec(texte);
    if (!trouve || trouve[0] !== texte) continue;
    const groupes = {};
    for (const [cle, valeur] of Object.entries(trouve.groups || {})) {
      if (valeur != null) groupes[cle] = valeur;
    }
    return rendreModele(motif[langueUi], preparerGroupes(groupes));
  }
  return texte;
}

function phrase(cle) {
  if (!cle) return "";
  if (langueUi === "fr") return LIMITES[cle] || `${cle.charAt(0).toUpperCase()}${cle.slice(1)}.`;
  const traduit = traduireMoteur(cle);
  return traduit === cle ? `${cle.charAt(0).toUpperCase()}${cle.slice(1)}.` : traduit;
}

function versionAffichee() {
  return (document.querySelector(".version").textContent || "").replace(/^v/, "");
}

function peindre(element, ligne) {
  const message = ligne.moteur ? traduireMoteur(ligne.moteur) : t(ligne.cle, ligne.vars || {});
  element.textContent = message;
  element.classList.toggle("error", Boolean(ligne.erreur));
}

function dire(element, ligne, erreur) {
  const contenu = { ...ligne, erreur };
  if (element === status) ligneStatut = contenu;
  else ligneExport = contenu;
  peindre(element, contenu);
}

function appliquer() {
  document.documentElement.lang = langueUi;
  selectLangue.value = langueUi;
  for (const element of document.querySelectorAll("[data-i18n]")) {
    const cle = element.getAttribute("data-i18n");
    element.textContent = cle === "lien.source" ? t(cle, { version: versionAffichee() }) : t(cle);
  }
  for (const element of document.querySelectorAll("[data-i18n-aria]")) {
    element.setAttribute("aria-label", t(element.getAttribute("data-i18n-aria")));
  }
  for (const lien of document.querySelectorAll("[data-lien-legal]")) {
    const base = lien.getAttribute("data-lien-legal");
    lien.href = langueUi === "fr" ? base : `${base}?lang=${langueUi}`;
  }
  bandeau.hidden = langueUi === "fr";
  bandeau.textContent = langueUi === "fr" ? "" : t("bandeau");
  document.querySelector("#confirm-hint").textContent = t(natif ? "confirm.hint.natif" : "confirm.hint");
  peindre(status, ligneStatut);
  peindreMaj();
  if (!dossier) {
    ligneExport = { cle: natif ? "export.statut.natif" : "export.statut" };
    peindre(exportStatus, ligneExport);
  } else {
    dessiner();
    if (ligneExport.cle || ligneExport.moteur) peindre(exportStatus, ligneExport);
  }
}

function entetes(extra) {
  return { ...extra, "X-Langue": langueUi };
}

function peindreMaj() {
  if (!majActive) return;
  majBloc.hidden = false;
  const disponible = etatMaj.etat === "disponible";
  majLien.hidden = !disponible;
  if (disponible) {
    majLien.href = etatMaj.url;
    majLien.textContent = t("maj.disponible", { version: etatMaj.version });
  }
  const cles = { cours: "maj.cours", a_jour: "maj.a_jour", indisponible: "maj.indisponible" };
  majStatut.textContent = cles[etatMaj.etat] ? t(cles[etatMaj.etat]) : "";
  majBouton.disabled = etatMaj.etat === "cours";
}

// Le contrôle automatique (au démarrage) et le bouton affichent le même résultat : « à jour », « version disponible »
// ou « vérification indisponible ». Le contrôle automatique réutilise le résultat des dernières 24 h (côté serveur).
async function verifierMiseAJour(automatique) {
  if (!majActive || etatMaj.etat === "cours") return;
  etatMaj = { etat: "cours" };
  peindreMaj();
  try {
    const reponse = await fetch(automatique ? "/mise-a-jour?auto=1" : "/mise-a-jour", {
      method: "POST",
      headers: entetes({}),
    });
    const data = await reponse.json();
    if (!reponse.ok) throw new Error();
    if (data.version) {
      if (!LIEN_MAJ.test(data.url || "")) throw new Error();
      etatMaj = { etat: "disponible", version: String(data.version), url: data.url };
    } else {
      etatMaj = { etat: "a_jour" };
    }
  } catch {
    etatMaj = { etat: "indisponible" };
  }
  peindreMaj();
}

if (majActive) majBouton.addEventListener("click", () => verifierMiseAJour(false));

selectLangue.addEventListener("change", () => {
  langueUi = ["fr", "en", "de", "pl"].includes(selectLangue.value) ? selectLangue.value : "fr";
  try {
    localStorage.setItem("pdftodxf-langue", langueUi);
  } catch {
    // La langue reste celle de la session si le navigateur refuse le stockage.
  }
  if (catalogue) appliquer();
});

const textesPrets = fetch("/textes.json")
  .then(reponse => reponse.json())
  .then(data => {
    catalogue = data;
    appliquer();
    verifierMiseAJour(true);
  })
  .catch(() => {
    catalogue = null;
  });

input.addEventListener("change", () => {
  const fichier = input.files && input.files[0];
  if (fichier) auditer(fichier);
  input.value = "";
});

for (const evenement of ["dragenter", "dragover"]) {
  drop.addEventListener(evenement, evenementNavigateur => {
    evenementNavigateur.preventDefault();
    drop.classList.add("drag");
  });
}
for (const evenement of ["dragleave", "drop"]) {
  drop.addEventListener(evenement, evenementNavigateur => {
    evenementNavigateur.preventDefault();
    drop.classList.remove("drag");
  });
}
drop.addEventListener("drop", evenementNavigateur => {
  const fichiers = evenementNavigateur.dataTransfer.files;
  if (fichiers.length !== 1) {
    dire(status, { cle: "un.pdf" }, true);
    return;
  }
  auditer(fichiers[0]);
});

document.querySelector("#retablir").addEventListener("click", () => {
  if (!dossier || occupation) return;
  for (const page of dossier.pages) {
    page.decision = page.proposition;
    page.sansEchelle = false;
  }
  dessiner();
});

rapport.addEventListener("click", async () => {
  if (!dossier || occupation) return;
  const contenu = csv(dossier);
  const nom = `${radical(dossier.fichier)}-rapport.csv`;
  if (!natif) {
    telecharger(new Blob([contenu], { type: "text/csv;charset=utf-8" }), nom);
    return;
  }
  occupation = true;
  dessiner();
  try {
    const reponse = await fetch(`/rapport?name=${encodeURIComponent(nom)}`, {
      method: "POST",
      headers: entetes({ "Content-Type": "text/csv; charset=utf-8" }),
      body: contenu,
    });
    const data = await reponse.json().catch(() => ({}));
    if (!reponse.ok) throw new Error(data.error || "");
    dire(exportStatus, data.annule ? { cle: "rapport.annule" } : { cle: "rapport.ok", vars: { fichier: data.fichier } }, false);
  } catch (error) {
    dire(exportStatus, error.message ? { moteur: error.message } : { cle: "rapport.echec" }, true);
  } finally {
    occupation = false;
    dessiner();
  }
});

download.addEventListener("click", enregistrer);

async function auditer(fichier) {
  if (occupation) return;
  await textesPrets;
  const jeton = ++lecture;
  travail.hidden = true;
  dossier = null;
  dire(status, { cle: "lecture" }, false);
  if (!fichier.name.toLowerCase().endsWith(".pdf") || !fichier.size) {
    dire(status, { cle: "pdf.vide" }, true);
    return;
  }
  try {
    const reponse = await fetch(`/audit?name=${encodeURIComponent(fichier.name)}`, {
      method: "POST",
      headers: entetes({ "Content-Type": "application/octet-stream" }),
      body: fichier,
    });
    const data = await reponse.json();
    if (jeton !== lecture) return;
    if (!reponse.ok) throw new Error(data.error || "");
    dossier = {
      session: data.session,
      fichier: data.fichier,
      pages: data.pages.map(page => ({ ...page, proposition: page.decision, erreur: "", sansEchelle: false })),
    };
    if (!dossier.pages.length) {
      dire(status, { cle: "aucune.page" }, true);
      return;
    }
    document.querySelector("#filename").textContent = dossier.fichier;
    dessiner();
    travail.hidden = false;
    dire(status, { cle: "lecture.finie" }, false);
  } catch (error) {
    if (jeton !== lecture) return;
    dire(status, error.message ? { moteur: error.message } : { cle: "lecture.impossible" }, true);
  }
}

function dessiner() {
  if (!dossier) return;
  const pages = dossier.pages;
  const exportables = pages.filter(exportable);
  const bloquees = pages.filter(page => page.decision === "garder" && !exportable(page));
  const ecartees = pages.filter(page => page.decision === "ecarter");
  document.querySelector("#metrics").innerHTML = `
    <div class="metric"><small>${echapper(t("metric.pages"))}</small><strong>${formaterNombre(pages.length)}</strong></div>
    <div class="metric"><small>${echapper(t("metric.dxf"))}</small><strong>${formaterNombre(exportables.length)}</strong></div>
    <div class="metric"><small>${echapper(t("metric.ecartees"))}</small><strong>${formaterNombre(ecartees.length)}</strong></div>`;
  planches.innerHTML = pages.map(carte).join("");
  for (const bouton of planches.querySelectorAll("[data-page]")) {
    bouton.addEventListener("click", () => choisir(Number(bouton.dataset.page), bouton.dataset.decision));
  }
  for (const bouton of planches.querySelectorAll("[data-sans-echelle]")) {
    bouton.addEventListener("click", () => basculerSansEchelle(Number(bouton.dataset.sansEchelle)));
  }
  for (const bouton of planches.querySelectorAll("[data-ouvrir]")) {
    bouton.addEventListener("click", () => ouvrirDansLecteur(Number(bouton.dataset.ouvrir), bouton));
  }
  const compte = exportables.length;
  download.disabled = occupation || compte === 0;
  rapport.disabled = occupation;
  document.querySelector("#retablir").disabled = occupation;
  input.disabled = occupation;
  download.querySelector("span").textContent = compte ? t("download.n", { n: formaterNombre(compte) }) : t("download");
  let synthese = compte ? tN("synthese.dxf", compte) : t("synthese.aucun");
  const sansEchelle = exportables.filter(page => page.sansEchelle).length;
  if (sansEchelle) synthese += ` ${t("synthese.sans", { n: formaterNombre(sansEchelle) })}`;
  synthese += ` ${tN("synthese.ecartees", ecartees.length)}`;
  if (bloquees.length) synthese += ` ${tN("synthese.bloquees", bloquees.length)}`;
  document.querySelector("#selection-summary").textContent = synthese;
  for (const page of pages) {
    if (page.decision === "garder" && page.echelle && page.cotes_lues === null && !page._attente && !page.erreur) {
      page._attente = assurerControle(page);
    }
  }
}

function carte(page) {
  const identifiant = page.identifiant || t("page.n", { n: formaterNombre(page.page) });
  const titre = page.titre || t("sans.titre");
  const modifie = page.decision !== page.proposition;
  const vignette = `/vignette/${dossier.session}/${page.page}.png`;
  const raison = page.sansEchelle ? t("raison.sans") : phrase(page.raison);
  return `<article class="planche ${page.decision === "ecarter" ? "ecarter" : ""}">
    <div class="vignette-cadre">
      <img class="vignette" alt="${echapper(t("vignette.alt", { n: formaterNombre(page.page) }))}" src="${vignette}" width="132">
      ${zoneCartouche(page)}
    </div>
    <div>
      <p class="planche-id">${echapper(page.identifiant ? t("id.page", { id: page.identifiant, n: formaterNombre(page.page) }) : identifiant)}</p>
      <h3>${echapper(titre)}</h3>
      <p class="meta">${echapper(t("meta.images", { echelle: libelleEchelle(page), pct: pourcentage(page.couverture_image) }))}</p>
      ${detailsLecture(page)}
      <p class="raison">${modifie ? `<span class="modifie">${echapper(t("tri.modifie"))}</span>` : ""}${echapper(raison)}</p>
      <div class="choix" role="group" aria-label="${echapper(t("decision.aria", { id: identifiant }))}">
        <button type="button" data-page="${page.page}" data-decision="garder" aria-pressed="${page.decision === "garder"}">${echapper(t("garder"))}</button>
        <button type="button" data-page="${page.page}" data-decision="ecarter" aria-pressed="${page.decision === "ecarter"}">${echapper(t("ecarter"))}</button>
      </div>
      <div class="choix voir" role="group" aria-label="${echapper(t("voir.aria", { n: formaterNombre(page.page) }))}">
        <a class="lien-bouton" href="/pdf/${dossier.session}.pdf#page=${page.page}" target="_blank" rel="noopener noreferrer">${echapper(t("voir"))}</a>
        <button type="button" data-ouvrir="${page.page}">${echapper(t("ouvrir"))}</button>
        <span class="meta lecteur-msg" role="status" aria-live="polite"></span>
      </div>
      ${blocSansEchelle(page)}
      ${avertissements(page)}
    </div>
  </article>`;
}

function blocSansEchelle(page) {
  if (!page.sans_echelle_possible || page.echelle) return "";
  const active = Boolean(page.sansEchelle);
  const bouton = `<div class="choix"><button type="button" data-sans-echelle="${page.page}" aria-pressed="${active}">${echapper(t("sans.bouton"))}</button></div>`;
  if (!active) return `<div class="avertissements"><p class="meta">${echapper(t("sans.possible"))}</p>${bouton}</div>`;
  return `<div class="avertissements"><p class="alerte">${echapper(t("sans.actif", { fichier: page.fichier_dxf_sans_echelle }))}</p>${bouton}</div>`;
}

function exportable(page) {
  if (page.decision !== "garder") return false;
  return Boolean(page.echelle) || (Boolean(page.sansEchelle) && Boolean(page.sans_echelle_possible));
}

function basculerSansEchelle(pageNumero) {
  if (!dossier || occupation) return;
  const page = dossier.pages.find(candidate => candidate.page === pageNumero);
  if (!page || !page.sans_echelle_possible) return;
  page.sansEchelle = !page.sansEchelle;
  page.decision = page.sansEchelle ? "garder" : page.proposition;
  page.erreur = "";
  dessiner();
}

function avertissements(page) {
  if (page.decision !== "garder") return "";
  if (page.sansEchelle) return "";
  const lignes = [];
  if (!page.echelle) {
    const suite = page.sans_echelle_possible ? t("echelle.suite") : t("echelle.inventee");
    lignes.push(`<p class="alerte">${echapper(t("echelle.absente.long", { suite }))}</p>`);
  } else if (page.cotes_lues === null) {
    const message = page.erreur ? traduireMoteur(page.erreur) : t("controle.cours");
    lignes.push(`<p class="meta">${echapper(message)}</p>`);
  } else {
    if (page.limite) lignes.push(`<p class="avertissement">${echapper(phrase(page.limite))}</p>`);
    if (page.emprise_m) {
      lignes.push(`<p class="meta">${echapper(t("emprise", { l: formaterMesure(page.emprise_m[0]), h: formaterMesure(page.emprise_m[1]) }))}</p>`);
    }
    // Le verdict d'échelle est toujours affiché : une planche sans cote lue n'est pas « bonne », elle est non vérifiée.
    const etat = page.verification_etat;
    const message = traduireMoteur(page.verification_message || "");
    if (etat === "verifiee") {
      lignes.push(`<p class="meta">${echapper(t("verdict.verifiee", { message }))}</p>`);
    } else if (etat) {
      const classe = etat === "partielle" ? "avertissement" : "alerte";
      const titre = etat === "non_verifiee" ? t("verdict.non") : etat === "suspecte" ? t("verdict.suspecte") : t("verdict.partielle");
      lignes.push(`<p class="${classe}">${echapper(titre + message)}</p>`);
    }
    const sansTrait = page.cotes_sans_trait || [];
    if (sansTrait.length) {
      const liste = sansTrait.map(valeur => formaterNombre(valeur)).join(", ");
      lignes.push(`<p class="avertissement">${echapper(tN("cotes.sans", sansTrait.length, { liste }))}</p>`);
    }
    for (const alerte of page.alertes || []) lignes.push(`<p class="avertissement">${echapper(traduireMoteur(alerte))}</p>`);
    for (const info of page.informations || []) lignes.push(`<p class="meta">${echapper(traduireMoteur(info))}</p>`);
  }
  return lignes.length ? `<div class="avertissements">${lignes.join("")}</div>` : "";
}

function zoneCartouche(page) {
  const cartouche = page.cartouche;
  if (!cartouche || !cartouche.zone) return "";
  const [x0, y0, x1, y1] = cartouche.zone.map(valeur => Math.min(1, Math.max(0, valeur)) * 100);
  const classe = cartouche.delimite ? "" : " libre";
  return `<span class="cartouche-zone${classe}" title="${echapper(t("cartouche.title"))}" style="left:${x0}%;top:${y0}%;width:${x1 - x0}%;height:${y1 - y0}%"></span>`;
}

function detailsLecture(page) {
  if (page.decision !== "garder" || !page.echelle) return "";
  let etat = t("cartouche.non");
  if (page.cartouche) etat = page.cartouche.delimite ? t("cartouche.oui") : t("cartouche.libre");
  return `<p class="meta">${echapper(etat)}</p>`;
}

function pageNonVerifiee(page) {
  return !["verifiee", "partielle"].includes(page.verification_etat);
}

function libelleEchelle(page) {
  if (page.echelle) return `1:${page.echelle}`;
  if (page.echelles_lues && page.echelles_lues.length) return t("echelle.non.retenue", { lues: page.echelles_lues.join(", ") });
  return t("echelle.absente.courte");
}

function pourcentage(couverture) {
  return `${formaterNombre(Math.round((couverture || 0) * 100))} %`;
}

function choisir(pageNumero, decision) {
  if (!dossier || occupation) return;
  const page = dossier.pages.find(candidate => candidate.page === pageNumero);
  if (!page || page.decision === decision) return;
  page.decision = decision;
  if (decision === "ecarter") page.sansEchelle = false;
  page.erreur = "";
  dessiner();
}

async function ouvrirDansLecteur(pageNumero, bouton) {
  if (!dossier) return;
  const message = bouton.parentElement.querySelector(".lecteur-msg");
  bouton.disabled = true;
  message.classList.remove("erreur");
  message.textContent = t("ouverture");
  try {
    const reponse = await fetch("/ouvrir", {
      method: "POST",
      headers: entetes({ "Content-Type": "application/json" }),
      body: JSON.stringify({ session: dossier.session, page: pageNumero }),
    });
    const data = await reponse.json().catch(() => ({}));
    if (!reponse.ok) throw new Error(data.error || "");
    message.textContent = t("ouverture.ok");
  } catch (error) {
    message.classList.add("erreur");
    message.textContent = error.message ? traduireMoteur(error.message) : t("ouverture.impossible");
  } finally {
    bouton.disabled = false;
  }
}

async function assurerControle(page) {
  try {
    const reponse = await fetch("/controle", {
      method: "POST",
      headers: entetes({ "Content-Type": "application/json" }),
      body: JSON.stringify({ session: dossier.session, page: page.page }),
    });
    const data = await reponse.json();
    if (!reponse.ok) throw new Error(data.error || "");
    if (data.page === page.page) Object.assign(page, data);
  } catch (error) {
    page.erreur = error.message || t("controle.impossible");
  } finally {
    page._attente = null;
  }
  if (dossier && dossier.pages.includes(page)) dessiner();
}

async function enregistrer() {
  if (!dossier || occupation) return;
  const exportables = dossier.pages.filter(exportable);
  if (!exportables.length) return;
  confirmTitle.textContent = t("confirm.titre.n", { n: formaterNombre(exportables.length) });
  confirmList.innerHTML = exportables.map(page => page.sansEchelle
    ? `<li>${echapper(page.fichier_dxf_sans_echelle)} — ${echapper(t("confirm.marque"))}</li>`
    : `<li>${echapper(page.fichier_dxf)}${pageNonVerifiee(page) ? ` — ${echapper(t("confirm.non.verifiee"))}` : ""}</li>`).join("");
  const sansEchelle = exportables.filter(page => page.sansEchelle).length;
  confirmSansEchelle.hidden = sansEchelle === 0;
  confirmSansEchelle.textContent = sansEchelle ? tN("confirm.sans", sansEchelle) : "";
  const aControler = exportables.filter(page => !page.sansEchelle && pageNonVerifiee(page)).length;
  confirmWarning.hidden = aControler === 0;
  confirmWarning.textContent = aControler ? tN("confirm.controle", aControler) : "";
  if (confirmDialog.returnValue) confirmDialog.returnValue = "";
  const confirme = await new Promise(resolve => {
    confirmDialog.addEventListener("close", () => resolve(confirmDialog.returnValue === "ok"), { once: true });
    confirmDialog.showModal();
  });
  if (!confirme) return;
  occupation = true;
  dessiner();
  dire(exportStatus, { cle: "conversion" }, false);
  try {
    const reponse = await fetch("/exporter", {
      method: "POST",
      headers: entetes({ "Content-Type": "application/json" }),
      body: JSON.stringify({
        session: dossier.session,
        pages: exportables.map(page => page.page),
        sans_echelle: exportables.filter(page => page.sansEchelle).map(page => page.page),
        langue: langueUi,
      }),
    });
    if (!reponse.ok) {
      const data = await reponse.json().catch(() => ({}));
      throw new Error(data.error || "");
    }
    if (natif) {
      const data = await reponse.json();
      dire(
        exportStatus,
        data.annule
          ? { cle: "enregistrement.annule" }
          : { cle: "archive.ok", vars: { fichier: data.fichier, n: formaterNombre(exportables.length) } },
        false,
      );
    } else {
      const archive = await reponse.blob();
      const nom = nomFichier(reponse.headers.get("Content-Disposition"), `${radical(dossier.fichier)}-dxf.zip`);
      telecharger(archive, nom);
      dire(exportStatus, { cle: "archive.telechargee", vars: { n: formaterNombre(exportables.length) } }, false);
    }
  } catch (error) {
    dire(exportStatus, error.message ? { moteur: error.message } : { cle: "enregistrement.echec" }, true);
  } finally {
    occupation = false;
    dessiner();
  }
}

function csv(source) {
  const entetesCsv = ["fichier", "page", "planche", "titre", "echelle", "format_papier", "echelle_source", "unite_cotes", "couverture_image", "decision", "raison", "limite", "cotes_ok", "cotes_lues", "verification", "alertes", "emprise", "dxf"];
  const lignes = [entetesCsv.join(";")];
  for (const page of source.pages) {
    const exportablePage = exportable(page);
    const emprise = page.emprise_m ? `${formaterMesure(page.emprise_m[0])} m x ${formaterMesure(page.emprise_m[1])} m` : "";
    const valeurs = [
      source.fichier,
      page.page,
      page.identifiant || "",
      page.titre || "",
      page.sansEchelle ? t("csv.sans") : (page.echelle ? `1:${page.echelle}` : (page.echelles_lues || []).join(" ")),
      page.format_papier || "",
      page.echelle_source || "",
      page.unite_cotes || "",
      pourcentage(page.couverture_image),
      page.decision,
      langueUi === "fr" ? page.raison : traduireMoteur(page.raison),
      page.decision === "garder" ? (langueUi === "fr" ? (page.limite || "") : traduireMoteur(page.limite || "")) : "",
      page.cotes_ok ?? "",
      page.cotes_lues ?? "",
      page.sansEchelle ? "sans_echelle" : (page.decision === "garder" ? (page.verification_etat || "") : ""),
      page.decision === "garder" ? (page.alertes || []).map(alerte => langueUi === "fr" ? alerte : traduireMoteur(alerte)).join(" | ") : "",
      emprise,
      exportablePage ? (page.sansEchelle ? page.fichier_dxf_sans_echelle : page.fichier_dxf) : "",
    ];
    lignes.push(valeurs.map(champCsv).join(";"));
  }
  return `\uFEFF${lignes.join("\r\n")}`;
}

function champCsv(valeur) {
  const texte = String(valeur ?? "");
  return /[;"\r\n]/.test(texte) ? `"${texte.replaceAll('"', '""')}"` : texte;
}

function telecharger(blob, nom) {
  const url = URL.createObjectURL(blob);
  const lien = document.createElement("a");
  lien.href = url;
  lien.download = nom;
  document.body.append(lien);
  lien.click();
  lien.remove();
  URL.revokeObjectURL(url);
}

function nomFichier(disposition, secours) {
  const indique = /filename\*=UTF-8''([^;]+)/i.exec(disposition || "");
  return indique ? decodeURIComponent(indique[1]) : secours;
}

function radical(nom) {
  return nom.replace(/\.pdf$/i, "") || "planches";
}
