function revueCard(revue) {
  const price = revue.enPromotion ? `<span class="old-price">${formatMoney(revue.prix)}</span> <strong>${formatMoney(revue.prixPromo)}</strong>` : `<strong>${formatMoney(revue.prix)}</strong>`;
  return `
    <article class="revue-card">
      <img src="${revue.image}" alt="${revue.titre}">
      <div class="revue-body">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <span class="chip">${revue.categorie}</span>
          ${revue.enPromotion ? `<span class="promo-badge">-${revue.pourcentageReduction}%</span>` : ""}
        </div>
        <h3>${revue.titre}</h3>
        <p>${revue.description}</p>
        <div class="rating">★ ${revue.note} (${revue.nombreAvis} avis)</div>
        <div class="d-flex justify-content-between align-items-center mt-3">
          <span>${price}${revue.typeProduit === "Revue" ? " / mois" : ""}</span>
          <div class="btn-group">
            <a class="btn btn-sm btn-outline-primary" href="product.html?id=${revue.id}">Voir la fiche</a>
            <button class="btn btn-sm btn-primary" data-add="${revue.id}">Panier</button>
          </div>
        </div>
      </div>
    </article>`;
}

function addToCart(revueId, type = "Mensuel", quantite = 1) {
  const cart = Store.cart();
  const found = cart.find((item) => item.revueId === Number(revueId) && item.type === type);
  if (found) found.quantite += Number(quantite);
  else cart.push({ revueId: Number(revueId), type, quantite: Number(quantite) });
  Store.saveCart(cart);
  showToast("La revue a ete ajoutee au panier Mallarme.");
}

function showToast(message) {
  const toast = document.createElement("div");
  toast.className = "toast-lite";
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2200);
}

document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-add]");
  if (button) addToCart(button.dataset.add);
});

document.addEventListener("DOMContentLoaded", () => {
  const popular = document.querySelector("[data-popular]");
  if (popular) popular.innerHTML = Store.revues().filter((r) => r.populaire).slice(0, 4).map((r) => `<div class="col">${revueCard(r)}</div>`).join("");
  const promo = document.querySelector("[data-promos]");
  if (promo) promo.innerHTML = Store.revues().filter((r) => r.enPromotion).slice(0, 4).map((r) => `<div class="col">${revueCard(r)}</div>`).join("");
  const arrivals = document.querySelector("[data-new-arrivals]");
  if (arrivals) arrivals.innerHTML = Store.revues().slice().sort((a, b) => b.datePublication.localeCompare(a.datePublication)).slice(0, 6).map((r) => `<div class="col">${revueCard(r)}</div>`).join("");
  const cats = document.querySelector("[data-categories]");
  if (cats) cats.innerHTML = [...new Set(Store.revues().map((r) => r.categorie))].map((c) => `<a class="category-pill" href="catalog.html?categorie=${encodeURIComponent(c)}">${c}</a>`).join("");
  const events = document.querySelector("[data-events]");
  if (events) events.innerHTML = (window.MALLARME_EVENTS || []).map((event) => `<article class="event-card"><div><span class="chip">${event.type}</span><p class="event-date">${event.date} · ${event.heure}</p><h3>${event.titre}</h3><p class="event-place">${event.lieu}</p><p>${event.description}</p></div><div><span class="event-seats">${event.places} places</span><button class="btn btn-outline-primary" data-event-booking="${event.titre}">Reserver ma place</button></div></article>`).join("");
  const testimonials = document.querySelector("[data-testimonials]");
  if (testimonials) testimonials.innerHTML = (window.MALLARME_TESTIMONIALS || []).slice(0, 3).map((t) => `<div class="col"><blockquote class="premium-panel p-4 h-100"><p>${t.texte}</p><footer class="text-secondary">${t.nom}, ${t.role}</footer></blockquote></div>`).join("");
});

document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-event-booking]");
  if (button) showToast(`Reservation enregistree pour : ${button.dataset.eventBooking}`);
});
