const MALLARME_NAV = [
  ["index.html", "Accueil"],
  ["catalog.html", "Catalogue"],
  ["new-arrivals.html", "Nouveautes"],
  ["favorites.html", "Coups de coeur"],
  ["promotions.html", "Promotions"],
  ["subscriptions.html", "Abonnements"],
  ["events.html", "Evenements"],
  ["about.html", "A propos"],
  ["contact.html", "Contact"]
];

function mallarmeLogo() {
  return `<span class="mallarme-logo"><span class="logo-emblem"><i></i><b>M</b></span><span><strong>Mallarme</strong><small>Librairie editoriale</small></span></span>`;
}

function mallarmeHeader() {
  return `<header class="site-header">
    <div class="header-service">Retrait en librairie · Livraison 24 a 72 h</div>
    <div class="header-top"><div class="container">
      <a class="brand-link" href="index.html">${mallarmeLogo()}</a>
      <div class="header-search"><input class="form-control" data-global-search placeholder="Rechercher un titre, auteur, categorie ou ISBN"><div class="search-suggestions" data-search-suggestions></div></div>
      <a class="btn btn-primary cart-button" href="cart.html">Panier <span class="cart-count" data-cart-count>0</span></a>
      <button class="menu-toggle" type="button" data-menu-toggle aria-label="Ouvrir le menu">☰</button>
    </div></div>
    <nav class="header-nav" data-main-menu><div class="container">${MALLARME_NAV.map(([href, label]) => `<a class="nav-link" href="${href}">${label}</a>`).join("")}</div></nav>
  </header>`;
}

function mallarmeFooter() {
  return `<footer class="footer"><div class="container"><div class="row g-4">
    <div class="col-lg-4"><a class="brand-link footer-brand" href="index.html">${mallarmeLogo()}</a><p>La lecture d'exception, selectionnee avec exigence. Livres, revues et publications pour lecteurs, professionnels et institutions.</p></div>
    <div class="col-6 col-lg-2"><h3 class="h6 text-white">Explorer</h3><a href="catalog.html">Catalogue</a><a href="new-arrivals.html">Nouveautes</a><a href="favorites.html">Coups de coeur</a><a href="promotions.html">Promotions</a><a href="events.html">Evenements</a></div>
    <div class="col-6 col-lg-3"><h3 class="h6 text-white">Services</h3><a href="checkout.html">Click & Collect</a><a href="checkout.html">Livraison</a><a href="subscriptions.html">Abonnements</a><a href="contact.html">Commandes institutionnelles</a><a href="contact.html">Assistance client</a></div>
    <div class="col-lg-3"><h3 class="h6 text-white">Contact</h3><p>12 Avenue des Editeurs, Gombe<br>+243 900 000 321<br>contact@mallarme-librairie.com<br>Lun-Sam 08h30-19h00</p></div>
  </div><div class="footer-bottom">© 2026 Mallarme · Mentions legales · Confidentialite · Conditions de vente</div></div></footer>`;
}

function initializeMallarmeLayout() {
  document.querySelector("nav")?.remove();
  document.querySelector(".site-header")?.remove();
  document.querySelector(".trust-bar")?.remove();
  document.body.insertAdjacentHTML("afterbegin", mallarmeHeader());
  document.querySelector("footer")?.remove();
  document.body.insertAdjacentHTML("beforeend", mallarmeFooter());
  document.querySelector("[data-cart-count]").textContent = Store.cart().reduce((sum, item) => sum + item.quantite, 0);
  const current = location.pathname.split("/").pop() || "index.html";
  const activePage = current === "product.html" || current === "details.html" ? "catalog.html" : current;
  document.querySelectorAll(".header-nav .nav-link").forEach((link) => {
    if (link.getAttribute("href") === activePage) link.classList.add("active");
  });
  document.querySelector("[data-menu-toggle]").addEventListener("click", () => document.querySelector("[data-main-menu]").classList.toggle("open"));
  initGlobalSearch();
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initializeMallarmeLayout);
else initializeMallarmeLayout();

function initGlobalSearch() {
  const input = document.querySelector("[data-global-search]");
  const suggestions = document.querySelector("[data-search-suggestions]");
  if (!input || !suggestions) return;
  input.addEventListener("input", () => {
    const query = input.value.trim().toLowerCase();
    if (query.length < 2) {
      suggestions.classList.remove("show");
      return;
    }
    const matches = Store.revues().filter((product) => [product.titre, product.auteur, product.categorie, product.editeur, product.isbn].join(" ").toLowerCase().includes(query)).slice(0, 6);
    suggestions.innerHTML = matches.length
      ? matches.map((product) => `<a href="product.html?id=${product.id}"><strong>${product.titre}</strong><span>${product.auteur} · ${product.format}</span></a>`).join("")
      : `<div class="p-3">Aucun resultat. Essayez un auteur, une categorie ou un ISBN.</div>`;
    suggestions.classList.add("show");
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && input.value.trim()) location.href = `catalog.html?q=${encodeURIComponent(input.value.trim())}`;
  });
}
