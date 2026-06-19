const MALLARME_API = "http://127.0.0.1:5000/api";

const SyncApi = {
  async request(path, options = {}) {
    const response = await fetch(`${MALLARME_API}${path}`, {
      ...options,
      headers: { "Content-Type": "application/json", ...(options.headers || {}) }
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || "Service de synchronisation indisponible");
    return data;
  },
  submitOrder(order) {
    return this.request("/commandes", { method: "POST", body: JSON.stringify(order) });
  }
};
