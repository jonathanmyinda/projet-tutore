document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-checkout-form]");
  if (!form) return;
  document.querySelector("[data-checkout-total]").textContent = formatMoney(cartTotal());
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    Store.saveCheckout(Object.fromEntries(new FormData(form).entries()));
    location.href = "payment.html";
  });
});

