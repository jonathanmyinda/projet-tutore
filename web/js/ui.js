function notify(message) {
  if (typeof showToast === "function") showToast(message);
}

document.addEventListener("submit", (event) => {
  if (event.target.matches("[data-newsletter]")) {
    event.preventDefault();
    event.target.reset();
    notify("Votre inscription aux selections Mallarme est enregistree.");
  }
});
