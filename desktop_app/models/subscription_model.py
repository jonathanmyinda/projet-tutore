from utils.helpers import add_duration, number, now_iso, today_iso
from utils.validators import positive


class SubscriptionModel:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all(
            "SELECT a.*, c.nom_complet client, r.titre revue FROM abonnements a JOIN clients c ON c.id=a.client_id JOIN revues r ON r.id=a.revue_id ORDER BY a.created_at DESC"
        )

    def create(self, data):
        start = data.get("date_debut") or today_iso()
        duration = data.get("duree", "Mensuel")
        end = data.get("date_fin") or add_duration(start, duration)
        return self.db.execute(
            "INSERT INTO abonnements (numero_abonnement, client_id, revue_id, date_debut, date_fin, duree, statut, montant, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (data.get("numero_abonnement") or number("ABN"), data["client_id"], data["revue_id"], start, end, duration, data.get("statut", "Actif"), positive(data["montant"]), now_iso()),
        )

    def status(self, subscription_id, statut):
        return self.db.execute("UPDATE abonnements SET statut=? WHERE id=?", (statut, subscription_id))

