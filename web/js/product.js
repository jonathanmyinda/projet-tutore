document.addEventListener("DOMContentLoaded", () => {
  const id = Number(new URLSearchParams(location.search).get("id"));
  const product = Store.revues().find((item) => item.id === id) || Store.revues()[0];
  const target = document.querySelector("[data-product]");
  if (!target) return;
  const similar = Store.revues().filter((item) => item.categorie === product.categorie && item.id !== product.id).slice(0, 4);
  const displayPrice = product.enPromotion ? `<span class="old-price">${formatMoney(product.prix)}</span> ${formatMoney(product.prixPromo)}` : formatMoney(product.prix);
  target.innerHTML = `
    <div class="row g-5 align-items-start">
      <div class="col-lg-5"><img class="detail-img" src="${product.image}" alt="${product.titre}"></div>
      <div class="col-lg-7"><span class="chip">${product.badge}</span><h1 class="mt-3">${product.titre}</h1><p class="lead text-secondary">${product.description}</p>
        <div class="product-meta"><span><strong>Auteur</strong>${product.auteur}</span><span><strong>Editeur</strong>${product.editeur}</span><span><strong>ISBN</strong>${product.isbn}</span><span><strong>Format</strong>${product.format}</span><span><strong>Pages</strong>${product.nombrePages}</span><span><strong>Parution</strong>${product.dateParution}</span></div>
        <div class="bookseller-note"><strong>L'avis du libraire</strong><p>${product.avisLibraire}</p></div><p><strong>Extrait</strong><br>${product.extrait}</p><p><strong>A propos de l'auteur</strong><br>${product.biographieAuteur}</p>
        <div class="premium-panel p-4"><div class="d-flex flex-wrap justify-content-between gap-3"><div><span class="text-secondary">Prix</span><div class="h3">${displayPrice}</div></div><div><span class="text-secondary">Disponibilite</span><div><strong>${product.disponibilite}</strong><br>${product.emplacementMagasin}</div></div></div>
          <label class="form-label mt-3">Format ou formule</label><select class="form-select mb-3" data-product-format><option>${product.format}</option>${product.typeProduit === "Revue" ? "<option>Abonnement annuel</option><option>Numerique</option>" : "<option>Reservation en librairie</option>"}</select>
          <label class="form-label">Quantite</label><input class="form-control mb-3" data-product-qty type="number" min="1" max="${product.stock}" value="1"><div class="d-flex flex-wrap gap-2"><button class="btn btn-primary" data-product-add>Ajouter au panier</button><button class="btn btn-outline-primary" data-reserve>Reserver en librairie</button></div><p class="small text-secondary mt-3 mb-0">Retrait sous 1 heure selon le stock · Livraison estimee sous 24 a 72 heures.</p></div>
      </div>
    </div><section class="section pb-0"><h2>Dans la meme collection</h2><div class="row row-cols-1 row-cols-md-2 row-cols-xl-4 g-4 mt-2">${similar.map((item) => `<div class="col">${revueCard(item)}</div>`).join("")}</div></section>`;
  document.querySelector("[data-product-add]").addEventListener("click", () => addToCart(product.id, product.typeProduit === "Revue" ? "Mensuel" : product.format, document.querySelector("[data-product-qty]").value));
  document.querySelector("[data-reserve]").addEventListener("click", () => showToast("Votre demande de reservation a ete transmise a la librairie Mallarme."));
});
