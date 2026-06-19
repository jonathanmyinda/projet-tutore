function renderCart() {
  const body = document.querySelector("[data-cart]");
  if (!body) return;
  const cart = Store.cart();
  if (!cart.length) {
    body.innerHTML = `<div class="premium-panel p-4 text-center">Votre panier est vide.</div>`;
    document.querySelector("[data-total]").textContent = formatMoney(0);
    return;
  }
  body.innerHTML = cart.map((item, index) => {
    const revue = Store.revues().find((r) => r.id === item.revueId);
    const price = effectivePrice(revue, item.type);
    return `<div class="cart-line">
      <img src="${revue.image}" alt="${revue.titre}">
      <div><h3 class="h5">${revue.titre}</h3><p>${item.type} - ${formatMoney(price)}</p></div>
      <input class="form-control" type="number" min="1" value="${item.quantite}" data-qty-index="${index}">
      <strong>${formatMoney(price * item.quantite)}</strong>
      <button class="btn btn-outline-danger" data-remove="${index}">Supprimer</button>
    </div>`;
  }).join("");
  document.querySelector("[data-total]").textContent = formatMoney(cartTotal());
}

document.addEventListener("DOMContentLoaded", renderCart);
document.addEventListener("input", (event) => {
  const input = event.target.closest("[data-qty-index]");
  if (!input) return;
  const cart = Store.cart();
  cart[Number(input.dataset.qtyIndex)].quantite = Number(input.value);
  Store.saveCart(cart);
  renderCart();
});
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-remove]");
  if (!button) return;
  const cart = Store.cart();
  cart.splice(Number(button.dataset.remove), 1);
  Store.saveCart(cart);
  renderCart();
});

