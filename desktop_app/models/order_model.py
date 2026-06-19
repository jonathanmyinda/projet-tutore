from utils.helpers import number, today_iso


class OrderModel:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all(
            "SELECT o.*, c.nom_complet client FROM commandes o LEFT JOIN clients c ON c.id=o.client_id ORDER BY o.date_commande DESC"
        )

    def items(self, order_id):
        return self.db.fetch_all(
            "SELECT i.*, r.titre FROM commande_items i JOIN revues r ON r.id=i.revue_id WHERE i.commande_id=?",
            (order_id,),
        )

    def update_status(self, order_id, statut):
        return self.db.execute("UPDATE commandes SET statut_commande=? WHERE id=?", (statut, order_id))

