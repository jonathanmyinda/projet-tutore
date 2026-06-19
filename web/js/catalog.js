let page = 1;
const perPage = 6;

function filteredRevues(promosOnly = false) {
  const query = document.querySelector("[data-search]")?.value.toLowerCase() || new URLSearchParams(location.search).get("q")?.toLowerCase() || "";
  const category = document.querySelector("[data-category]")?.value || "";
  const author = document.querySelector("[data-author]")?.value || "";
  const publisher = document.querySelector("[data-publisher]")?.value || "";
  const format = document.querySelector("[data-format]")?.value || "";
  const editorial = document.querySelector("[data-editorial]")?.value || "";
  const status = document.querySelector("[data-status]")?.value || "";
  const price = document.querySelector("[data-price]")?.value || "";
  const sort = document.querySelector("[data-sort]")?.value || "new";
  let rows = Store.revues().filter((r) => !promosOnly || r.enPromotion);
  if (document.body.dataset.page === "new") rows = rows.filter((r) => ["Nouveau", "Premium"].includes(r.badge) || r.datePublication >= "2026-05-01");
  rows = rows.filter((r) => [r.titre, r.description, r.auteur, r.editeur, r.isbn].join(" ").toLowerCase().includes(query));
  if (category) rows = rows.filter((r) => r.categorie === category);
  if (author) rows = rows.filter((r) => r.auteur === author);
  if (publisher) rows = rows.filter((r) => r.editeur === publisher);
  if (format) rows = rows.filter((r) => r.format === format);
  if (editorial === "promo") rows = rows.filter((r) => r.enPromotion);
  if (editorial === "new") rows = rows.filter((r) => r.nouveaute);
  if (editorial === "favorite") rows = rows.filter((r) => r.coupDeCoeur);
  if (status) rows = rows.filter((r) => r.statut === status);
  if (price === "low") rows = rows.filter((r) => effectivePrice(r) < 8);
  if (price === "mid") rows = rows.filter((r) => effectivePrice(r) >= 8 && effectivePrice(r) <= 11);
  if (price === "high") rows = rows.filter((r) => effectivePrice(r) > 11);
  if (sort === "title") rows.sort((a, b) => a.titre.localeCompare(b.titre));
  if (sort === "price") rows.sort((a, b) => effectivePrice(a) - effectivePrice(b));
  if (sort === "popular") rows.sort((a, b) => b.nombreAvis - a.nombreAvis);
  if (sort === "new") rows.sort((a, b) => b.datePublication.localeCompare(a.datePublication));
  return rows;
}

function renderCatalog(promosOnly = false) {
  const grid = document.querySelector("[data-catalog]");
  if (!grid) return;
  const rows = filteredRevues(promosOnly);
  const pages = Math.max(1, Math.ceil(rows.length / perPage));
  page = Math.min(page, pages);
  grid.innerHTML = rows.slice((page - 1) * perPage, page * perPage).map((r) => `<div class="col">${revueCard(r)}</div>`).join("");
  document.querySelector("[data-page-info]").textContent = `Page ${page} / ${pages}`;
}

function initCatalog(promosOnly = false) {
  const params = new URLSearchParams(location.search);
  const categories = [...new Set(Store.revues().map((r) => r.categorie))];
  const select = document.querySelector("[data-category]");
  if (select) select.innerHTML = `<option value="">Toutes categories</option>` + categories.map((c) => `<option ${params.get("categorie") === c ? "selected" : ""}>${c}</option>`).join("");
  const author = document.querySelector("[data-author]");
  if (author) author.innerHTML = `<option value="">Tous les auteurs</option>` + [...new Set(Store.revues().map((r) => r.auteur))].sort().map((value) => `<option>${value}</option>`).join("");
  const publisher = document.querySelector("[data-publisher]");
  if (publisher) publisher.innerHTML = `<option value="">Tous les editeurs</option>` + [...new Set(Store.revues().map((r) => r.editeur))].sort().map((value) => `<option>${value}</option>`).join("");
  const format = document.querySelector("[data-format]");
  if (format) format.innerHTML = `<option value="">Tous les formats</option>` + [...new Set(Store.revues().map((r) => r.format))].sort().map((value) => `<option>${value}</option>`).join("");
  const search = document.querySelector("[data-search]");
  if (search && params.get("q")) search.value = params.get("q");
  document.querySelectorAll("[data-search], [data-category], [data-author], [data-publisher], [data-format], [data-editorial], [data-status], [data-price], [data-sort]").forEach((el) => el.addEventListener("input", () => { page = 1; renderCatalog(promosOnly); }));
  document.querySelector("[data-prev]")?.addEventListener("click", () => { page = Math.max(1, page - 1); renderCatalog(promosOnly); });
  document.querySelector("[data-next]")?.addEventListener("click", () => { page += 1; renderCatalog(promosOnly); });
  renderCatalog(promosOnly);
}

document.addEventListener("DOMContentLoaded", () => {
  if (document.body.dataset.page === "catalog") initCatalog(false);
  if (document.body.dataset.page === "promotions") initCatalog(true);
  if (document.body.dataset.page === "new") initCatalog(false);
  if (document.body.dataset.page === "details") renderDetails();
});

function renderDetails() {
  const id = Number(new URLSearchParams(location.search).get("id"));
  const revue = Store.revues().find((r) => r.id === id) || Store.revues()[0];
  const box = document.querySelector("[data-detail]");
  const similar = Store.revues().filter((r) => r.categorie === revue.categorie && r.id !== revue.id).slice(0, 3);
  box.innerHTML = `
    <div class="row g-5 align-items-start">
      <div class="col-lg-5"><img class="detail-img" src="${revue.image}" alt="${revue.titre}"></div>
      <div class="col-lg-7">
        <span class="chip">${revue.categorie}</span>
        <h1 class="display-5 fw-bold mt-3">${revue.titre}</h1>
        <p class="lead text-secondary">${revue.description}</p>
        <p><strong>Auteur :</strong> ${revue.auteur}<br><strong>Maison d'edition :</strong> ${revue.maisonEdition}<br><strong>Disponibilite :</strong> ${revue.statut}<br><strong>Avis clients :</strong> ${revue.note}/5 sur ${revue.nombreAvis} avis</p>
        <ul class="premium-list"><li>Selection editoriale Mallarme</li><li>Consultation mensuelle ou abonnement annuel</li><li>Confirmation immediate apres paiement simule</li></ul>
        <div class="premium-panel p-4">
          <label class="form-label">Type d'abonnement</label>
          <select class="form-select mb-3" data-type><option>Mensuel</option><option>Annuel</option></select>
          <label class="form-label">Quantite</label>
          <input class="form-control mb-3" data-qty type="number" min="1" value="1">
          <button class="btn btn-primary btn-lg" data-detail-add="${revue.id}">Ajouter au panier</button>
        </div>
      </div>
    </div>
    <section class="section"><h2 class="fw-bold mb-4">Suggestions similaires</h2><div class="row row-cols-1 row-cols-md-3 g-4">${similar.map((r) => `<div class="col">${revueCard(r)}</div>`).join("")}</div></section>`;
  document.querySelector("[data-detail-add]").addEventListener("click", () => addToCart(revue.id, document.querySelector("[data-type]").value, document.querySelector("[data-qty]").value));
}
