document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-payment-form]");
  if (!form) return;
  document.querySelector("[data-payment-total]").textContent = formatMoney(cartTotal());
  const method = document.querySelector("[name=mode]");
  const updateFields = () => document.querySelectorAll("[data-payment-fields]").forEach((box) => {
    box.style.display = box.dataset.paymentFields === method.value ? "block" : "none";
  });
  updateFields();
  method.addEventListener("change", updateFields);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const checkout = Store.checkout();
    const cart = Store.cart();
    const total = cartTotal();
    const status = method.value === "Paiement au retrait" ? "En attente" : "Paye";
    const payloadItems = cart.map((item) => {
      const product = Store.revues().find((value) => value.id === item.revueId);
      return { ...item, product, prix_unitaire: effectivePrice(product, item.type) };
    });
    const order = {
      numero: `CMD-${Date.now()}`,
      client: checkout,
      items: cart,
      mode: method.value,
      reception: checkout?.reception || "Retrait en librairie",
      total,
      statut: status,
      message: "Votre commande Mallarme a ete enregistree avec succes. Notre equipe prepare votre selection et vous contactera selon le mode de reception choisi.",
      date: new Date().toISOString()
    };
    try {
      const synced = await SyncApi.submitOrder({ client: checkout, items: payloadItems, total, mode_paiement: method.value, statut_paiement: status });
      order.numero = synced.numero_commande;
      order.numeroPaiement = synced.numero_paiement;
      order.synchronisation = "Synchronisee avec Mallarme Admin";
    } catch (error) {
      order.synchronisation = "Enregistree localement - synchronisation en attente";
      order.message += " Le service local etant indisponible, une copie reste conservee dans ce navigateur.";
    }
    Store.saveOrder(order);
    location.href = "confirmation.html";
  });
});
