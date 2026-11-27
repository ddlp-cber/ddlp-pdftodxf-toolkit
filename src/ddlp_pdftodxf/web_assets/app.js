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
// Application Windows : le serveur ouvre « Enregistrer sous » (attribut posé par web.py) au lieu d'un téléchargement.
const natif = document.documentElement.hasAttribute("data-native-export");
if (natif) {
  exportStatus.textContent = "L’enregistrement ouvre la boîte « Enregistrer sous » : une archive contient un DXF par planche, nommé d’après la planche. Le PDF source reste intact.";
  document.querySelector("#confirm-hint").textContent = "Une archive de ces fichiers sera enregistrée à l’endroit que vous choisirez. Le PDF source n’est pas modifié.";
}

const textes = {
  "deux vues sur la meme planche, exportees ensemble": "Deux vues sur la même planche, exportées ensemble.",
  "plusieurs facades sur la meme planche, exportees ensemble": "Plusieurs façades sur la même planche, exportées ensemble.",
};

const nombre = new Intl.NumberFormat("fr-FR");
const mesure = new Intl.NumberFormat("fr-FR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
let dossier = null;
let occupation = false;
let lecture = 0;

const echapper = valeur => String(valeur ?? "").replace(/[&<>"']/g, caractere => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[caractere]));

const phrase = cle => textes[cle] || (cle ? `${cle.charAt(0).toUpperCase()}${cle.slice(1)}.` : "");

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
    dire(status, "Déposez un seul PDF à la fois.", true);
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
      headers: { "Content-Type": "text/csv; charset=utf-8" },
      body: contenu,
    });
    const data = await reponse.json().catch(() => ({}));
    if (!reponse.ok) throw new Error(data.error || "L’enregistrement du rapport a échoué.");
    dire(exportStatus, data.annule ? "Enregistrement du rapport annulé." : `Rapport enregistré : ${data.fichier}.`, false);
  } catch (error) {
    dire(exportStatus, error.message || "L’enregistrement du rapport a échoué.", true);
  } finally {
    occupation = false;
    dessiner();
  }
});

download.addEventListener("click", enregistrer);

function dire(element, message, erreur) {
  element.textContent = message;
  element.classList.toggle("error", Boolean(erreur));
}

async function auditer(fichier) {
  if (occupation) return;
  const jeton = ++lecture;
  travail.hidden = true;
  dossier = null;
  dire(status, "Lecture des planches… un PDF très détaillé peut demander plusieurs dizaines de secondes.", false);
  if (!fichier.name.toLowerCase().endsWith(".pdf") || !fichier.size) {
    dire(status, "Choisissez un fichier PDF non vide.", true);
    return;
  }
  try {
    const reponse = await fetch(`/audit?name=${encodeURIComponent(fichier.name)}`, {
      method: "POST",
      headers: { "Content-Type": "application/octet-stream" },
      body: fichier,
    });
    const data = await reponse.json();
    if (jeton !== lecture) return;
    if (!reponse.ok) throw new Error(data.error || "Impossible de lire ce PDF.");
    dossier = {
      session: data.session,
      fichier: data.fichier,
      pages: data.pages.map(page => ({ ...page, proposition: page.decision, erreur: "", sansEchelle: false })),
    };
    if (!dossier.pages.length) {
      dire(status, "Ce PDF ne contient aucune page.", true);
      return;
    }
    document.querySelector("#filename").textContent = dossier.fichier;
    dessiner();
    travail.hidden = false;
    dire(status, "Lecture terminée. Le PDF source n’a pas été modifié.", false);
  } catch (error) {
    if (jeton !== lecture) return;
    dire(status, error.message || "Impossible de lire ce PDF.", true);
  }
}

function dessiner() {
  if (!dossier) return;
  const pages = dossier.pages;
  const exportables = pages.filter(exportable);
  const bloquees = pages.filter(page => page.decision === "garder" && !exportable(page));
  const ecartees = pages.filter(page => page.decision === "ecarter");
  document.querySelector("#metrics").innerHTML = `
    <div class="metric"><small>Pages</small><strong>${nombre.format(pages.length)}</strong></div>
    <div class="metric"><small>DXF à enregistrer</small><strong>${nombre.format(exportables.length)}</strong></div>
    <div class="metric"><small>Pages écartées</small><strong>${nombre.format(ecartees.length)}</strong></div>`;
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
  download.querySelector("span").textContent = compte ? `Enregistrer ${nombre.format(compte)} DXF` : "Enregistrer les DXF";
  let synthese = compte
    ? `${nombre.format(compte)} DXF ${compte > 1 ? "seront enregistrés" : "sera enregistré"}.`
    : "Aucun DXF à enregistrer.";
  const sansEchelle = exportables.filter(page => page.sansEchelle).length;
  if (sansEchelle) {
    synthese += ` Dont ${nombre.format(sansEchelle)} sans échelle (échelle papier 1:1, à régler dans la CAO).`;
  }
  synthese += ` ${nombre.format(ecartees.length)} ${ecartees.length === 1 ? "page écartée" : "pages écartées"}.`;
  if (bloquees.length) {
    synthese += ` ${nombre.format(bloquees.length)} ${bloquees.length === 1 ? "page gardée mais non exportable (échelle absente), exclue" : "pages gardées mais non exportables (échelle absente), exclues"} de l’export.`;
  }
  document.querySelector("#selection-summary").textContent = synthese;
  for (const page of pages) {
    if (page.decision === "garder" && page.echelle && page.cotes_lues === null && !page._attente && !page.erreur) {
      page._attente = assurerControle(page);
    }
  }
}

function carte(page) {
  const identifiant = page.identifiant || `Page ${page.page}`;
  const titre = page.titre || "Sans titre de cartouche";
  const modifie = page.decision !== page.proposition;
  const vignette = `/vignette/${dossier.session}/${page.page}.png`;
  return `<article class="planche ${page.decision === "ecarter" ? "ecarter" : ""}">
    <div class="vignette-cadre">
      <img class="vignette" alt="Vignette de la page ${page.page}" src="${vignette}" width="132">
      ${zoneCartouche(page)}
    </div>
    <div>
      <p class="planche-id">${echapper(page.identifiant ? `${page.identifiant} · page ${nombre.format(page.page)}` : identifiant)}</p>
      <h3>${echapper(titre)}</h3>
      <p class="meta">${echapper(libelleEchelle(page))} · images ${echapper(pourcentage(page.couverture_image))}</p>
      ${detailsLecture(page)}
      <p class="raison">${modifie ? '<span class="modifie">Tri modifié. </span>' : ""}${echapper(page.sansEchelle ? "Export sans échelle demandé pour cette page." : phrase(page.raison))}</p>
      <div class="choix" role="group" aria-label="Décision pour ${echapper(identifiant)}">
        <button type="button" data-page="${page.page}" data-decision="garder" aria-pressed="${page.decision === "garder"}">Garder</button>
        <button type="button" data-page="${page.page}" data-decision="ecarter" aria-pressed="${page.decision === "ecarter"}">Écarter</button>
      </div>
      <div class="choix voir" role="group" aria-label="Voir la page ${page.page}">
        <a class="lien-bouton" href="/pdf/${dossier.session}.pdf#page=${page.page}" target="_blank" rel="noopener noreferrer">Voir</a>
        <button type="button" data-ouvrir="${page.page}">Ouvrir dans mon lecteur PDF</button>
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
  const bouton = `<div class="choix"><button type="button" data-sans-echelle="${page.page}" aria-pressed="${active}">Convertir sans échelle (à régler dans la CAO)</button></div>`;
  if (!active) {
    return `<div class="avertissements"><p class="meta">Page vectorielle dont l’échelle n’a pas pu être lue (texte vectorisé, échelle absente ou ambiguë). Vous pouvez la convertir à l’échelle du papier et régler le facteur dans votre CAO.</p>${bouton}</div>`;
  }
  return `<div class="avertissements"><p class="alerte">Sans échelle. Le DXF sera à l’échelle du papier (1:1, en mm) : mesurez une cote connue dans votre CAO et mettez le dessin à l’échelle avant tout usage. Aucun contrôle des cotes n’est possible. Fichier : ${echapper(page.fichier_dxf_sans_echelle)}.</p>${bouton}</div>`;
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
    const suite = page.sans_echelle_possible
      ? "Pour l’exporter malgré tout, cliquez sur « Convertir sans échelle » ci-dessus ; sinon elle sera ignorée."
      : "Aucune échelle n’est inventée.";
    lignes.push(`<p class="alerte">Échelle absente du cartouche. Cette page n’est pas exportée pour l’instant. ${suite}</p>`);
  } else if (page.cotes_lues === null) {
    lignes.push(`<p class="meta">${page.erreur ? echapper(page.erreur) : "Contrôle des cotes en cours…"}</p>`);
  } else {
    if (page.limite) lignes.push(`<p class="avertissement">${echapper(phrase(page.limite))}</p>`);
    if (page.emprise_m) {
      lignes.push(`<p class="meta">Emprise exportée : ${mesure.format(page.emprise_m[0])} m × ${mesure.format(page.emprise_m[1])} m, fenêtre de dessin de la page.</p>`);
    }
    // Le verdict d'échelle est toujours affiché : une planche sans cote lue n'est pas « bonne », elle est non vérifiée.
    const etat = page.verification_etat;
    if (etat === "verifiee") {
      lignes.push(`<p class="meta">Échelle vérifiée : ${echapper(page.verification_message)}</p>`);
    } else if (etat) {
      const classe = etat === "partielle" ? "avertissement" : "alerte";
      const titre = etat === "non_verifiee" ? "Échelle non vérifiée. " : etat === "suspecte" ? "Échelle suspecte. " : "Échelle partiellement vérifiée. ";
      lignes.push(`<p class="${classe}">${titre}${echapper(page.verification_message)}</p>`);
    }
    const sansTrait = page.cotes_sans_trait || [];
    if (sansTrait.length) {
      lignes.push(`<p class="avertissement">${sansTrait.length > 1 ? "Cotes sans trait unique" : "Cote sans trait unique"} : ${sansTrait.map(valeur => nombre.format(valeur)).join(", ")}.</p>`);
    }
    for (const alerte of page.alertes || []) lignes.push(`<p class="avertissement">${echapper(alerte)}</p>`);
    for (const info of page.informations || []) lignes.push(`<p class="meta">${echapper(info)}</p>`);
  }
  return lignes.length ? `<div class="avertissements">${lignes.join("")}</div>` : "";
}

function zoneCartouche(page) {
  const cartouche = page.cartouche;
  if (!cartouche || !cartouche.zone) return "";
  const [x0, y0, x1, y1] = cartouche.zone.map(valeur => Math.min(1, Math.max(0, valeur)) * 100);
  const classe = cartouche.delimite ? "" : " libre";
  return `<span class="cartouche-zone${classe}" title="Cartouche repéré" style="left:${x0}%;top:${y0}%;width:${x1 - x0}%;height:${y1 - y0}%"></span>`;
}

function detailsLecture(page) {
  if (page.decision !== "garder" || !page.echelle) return "";
  let etat = "Cartouche non repéré.";
  if (page.cartouche) {
    etat = page.cartouche.delimite
      ? "Cartouche repéré (cadre orange sur la vignette)."
      : "Cartouche repéré, bordure non trouvée (cadre orange en pointillés).";
  }
  return `<p class="meta">${etat}</p>`;
}

function pageNonVerifiee(page) {
  return !["verifiee", "partielle"].includes(page.verification_etat);
}

function libelleEchelle(page) {
  if (page.echelle) return `1:${page.echelle}`;
  if (page.echelles_lues && page.echelles_lues.length) return `${page.echelles_lues.join(", ")} · non retenue`;
  return "échelle absente";
}

function pourcentage(couverture) {
  return `${nombre.format(Math.round((couverture || 0) * 100))} %`;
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
  message.textContent = "Ouverture…";
  try {
    const reponse = await fetch("/ouvrir", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session: dossier.session, page: pageNumero }),
    });
    const data = await reponse.json().catch(() => ({}));
    if (!reponse.ok) throw new Error(data.error || "Ouverture impossible.");
    message.textContent = "Page ouverte dans votre lecteur PDF.";
  } catch (error) {
    message.classList.add("erreur");
    message.textContent = error.message || "Ouverture impossible.";
  } finally {
    bouton.disabled = false;
  }
}

async function assurerControle(page) {
  try {
    const reponse = await fetch("/controle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session: dossier.session, page: page.page }),
    });
    const data = await reponse.json();
    if (!reponse.ok) throw new Error(data.error || "Contrôle impossible.");
    if (data.page === page.page) Object.assign(page, data);
  } catch (error) {
    page.erreur = error.message || "Contrôle impossible.";
  } finally {
    page._attente = null;
  }
  if (dossier && dossier.pages.includes(page)) dessiner();
}

async function enregistrer() {
  if (!dossier || occupation) return;
  const exportables = dossier.pages.filter(exportable);
  if (!exportables.length) return;
  confirmTitle.textContent = exportables.length > 1 ? `Enregistrer ${nombre.format(exportables.length)} DXF` : "Enregistrer 1 DXF";
  confirmList.innerHTML = exportables.map(page => page.sansEchelle
    ? `<li>${echapper(page.fichier_dxf_sans_echelle)} — SANS ÉCHELLE (papier 1:1)</li>`
    : `<li>${echapper(page.fichier_dxf)}${pageNonVerifiee(page) ? " — échelle non vérifiée" : ""}</li>`).join("");
  const sansEchelle = exportables.filter(page => page.sansEchelle).length;
  confirmSansEchelle.hidden = sansEchelle === 0;
  confirmSansEchelle.textContent = sansEchelle
    ? `${nombre.format(sansEchelle)} ${sansEchelle > 1 ? "planches sont exportées" : "planche est exportée"} sans échelle, à l’échelle du papier (1:1, en mm). Mesurez une cote connue dans votre CAO et mettez ${sansEchelle > 1 ? "ces dessins" : "ce dessin"} à l’échelle avant tout usage.`
    : "";
  const aControler = exportables.filter(page => !page.sansEchelle && pageNonVerifiee(page)).length;
  confirmWarning.hidden = aControler === 0;
  confirmWarning.textContent = aControler
    ? `${nombre.format(aControler)} ${aControler > 1 ? "planches n’ont" : "planche n’a"} aucune cote contrôlée sur un trait. Mesurez une dimension connue dans la CAO avant d’utiliser ${aControler > 1 ? "ces DXF" : "ce DXF"}.`
    : "";
  if (confirmDialog.returnValue) confirmDialog.returnValue = "";
  const confirme = await new Promise(resolve => {
    confirmDialog.addEventListener("close", () => resolve(confirmDialog.returnValue === "ok"), { once: true });
    confirmDialog.showModal();
  });
  if (!confirme) return;
  occupation = true;
  dessiner();
  dire(exportStatus, "Conversion en cours… une planche très détaillée peut demander jusqu’à une minute, ne fermez pas la page.", false);
  try {
    const reponse = await fetch("/exporter", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session: dossier.session,
        pages: exportables.map(page => page.page),
        sans_echelle: exportables.filter(page => page.sansEchelle).map(page => page.page),
      }),
    });
    if (!reponse.ok) {
      const data = await reponse.json().catch(() => ({}));
      throw new Error(data.error || "L’enregistrement a échoué.");
    }
    if (natif) {
      const data = await reponse.json();
      dire(
        exportStatus,
        data.annule
          ? "Enregistrement annulé. Aucun fichier n’a été écrit."
          : `Archive enregistrée : ${data.fichier} (${nombre.format(exportables.length)} DXF). Le PDF source est intact.`,
        false,
      );
    } else {
      const archive = await reponse.blob();
      const nom = nomFichier(reponse.headers.get("Content-Disposition"), `${radical(dossier.fichier)}-dxf.zip`);
      telecharger(archive, nom);
      dire(exportStatus, `Archive téléchargée : ${nombre.format(exportables.length)} DXF. Le PDF source est intact.`, false);
    }
  } catch (error) {
    dire(exportStatus, error.message || "L’enregistrement a échoué.", true);
  } finally {
    occupation = false;
    dessiner();
  }
}

function csv(source) {
  const entetes = ["fichier", "page", "planche", "titre", "echelle", "format_papier", "echelle_source", "unite_cotes", "couverture_image", "decision", "raison", "limite", "cotes_ok", "cotes_lues", "verification", "alertes", "emprise", "dxf"];
  const lignes = [entetes.join(";")];
  for (const page of source.pages) {
    const exportablePage = exportable(page);
    const emprise = page.emprise_m ? `${mesure.format(page.emprise_m[0])} m x ${mesure.format(page.emprise_m[1])} m` : "";
    const valeurs = [
      source.fichier,
      page.page,
      page.identifiant || "",
      page.titre || "",
      page.sansEchelle ? "sans échelle (papier 1:1)" : (page.echelle ? `1:${page.echelle}` : (page.echelles_lues || []).join(" ")),
      page.format_papier || "",
      page.echelle_source || "",
      page.unite_cotes || "",
      pourcentage(page.couverture_image),
      page.decision,
      page.raison,
      page.decision === "garder" ? (page.limite || "") : "",
      page.cotes_ok ?? "",
      page.cotes_lues ?? "",
      page.sansEchelle ? "sans_echelle" : (page.decision === "garder" ? (page.verification_etat || "") : ""),
      page.decision === "garder" ? (page.alertes || []).join(" | ") : "",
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
