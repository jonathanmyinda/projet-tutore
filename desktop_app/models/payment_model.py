from utils.helpers import number, today_iso
from utils.validators import positive


class PaymentModel:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all(
            "SELECT p.*, c.nom_complet client FROM paiements p LEFT JOIN clients c ON c.id=p.client_id ORDER BY p.date_paiement DESC"
        )

    def create(self, data):
        return self.db.execute(
            "INSERT INTO paiements (numero_paiement, client_id, commande_id, abonnement_id, montant, date_paiement, mode_paiement, statut) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (data.get("numero_paiement") or number("PAY"), data.get("client_id"), data.get("commande_id"), data.get("abonnement_id"), positive(data["montant"]), data.get("date_paiement") or today_iso(), data.get("mode_paiement", "Mobile Money"), data.get("statut", "Paye")),
        )

