const CART_KEY = "librairie_premium_cart";
const CHECKOUT_KEY = "librairie_premium_checkout";
const ORDER_KEY = "librairie_premium_last_order";
const ORDERS_KEY = "librairie_premium_orders";

const Store = {
  revues: () => window.LIBRARY_REVUES || [],
  cart: () => JSON.parse(localStorage.getItem(CART_KEY) || "[]"),
  saveCart: (cart) => localStorage.setItem(CART_KEY, JSON.stringify(cart)),
  checkout: () => JSON.parse(localStorage.getItem(CHECKOUT_KEY) || "null"),
  saveCheckout: (data) => localStorage.setItem(CHECKOUT_KEY, JSON.stringify(data)),
  lastOrder: () => JSON.parse(localStorage.getItem(ORDER_KEY) || "null"),
  saveOrder(order) {
    localStorage.setItem(ORDER_KEY, JSON.stringify(order));
    const orders = JSON.parse(localStorage.getItem(ORDERS_KEY) || "[]");
    orders.unshift(order);
    localStorage.setItem(ORDERS_KEY, JSON.stringify(orders));
    localStorage.removeItem(CART_KEY);
  }
};

function mallarmeInfo() {
  return window.MALLARME || {};
}

function formatMoney(value) {
  return new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" }).format(Number(value || 0));
}

function effectivePrice(revue, type = "Mensuel") {
  if (type === "Annuel") return revue.prixAnnuel;
  return revue.enPromotion && revue.prixPromo ? revue.prixPromo : revue.prixMensuel;
}

function cartTotal() {
  return Store.cart().reduce((sum, item) => {
    const revue = Store.revues().find((r) => r.id === item.revueId);
    return sum + (revue ? effectivePrice(revue, item.type) * item.quantite : 0);
  }, 0);
}

if (!document.querySelector('script[src="js/layout.js"]')) {
  const layoutScript = document.createElement("script");
  layoutScript.src = "js/layout.js";
  document.head.appendChild(layoutScript);
}
if (!document.querySelector('script[src="js/ui.js"]')) {
  const uiScript = document.createElement("script");
  uiScript.src = "js/ui.js";
  document.head.appendChild(uiScript);
}
