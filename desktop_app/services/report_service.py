from config import EXPORTS_DIR


class ReportService:
    def __init__(self, db):
        self.db = db
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

    def dataset(self, name):
        queries = {
            "clients": "SELECT * FROM clients",
            "revues": "SELECT * FROM revues",
            "promotions": "SELECT * FROM revues WHERE en_promotion=1",
            "abonnements": "SELECT * FROM abonnements",
            "abonnements_expires": "SELECT * FROM abonnements WHERE statut='Expire' OR date(date_fin)<date('now')",
            "commandes": "SELECT * FROM commandes",
            "paiements": "SELECT * FROM paiements",
            "revenus": "SELECT strftime('%Y-%m', date_paiement) periode, SUM(montant) revenus FROM paiements GROUP BY periode",
            "revues_vendues": "SELECT r.titre, COALESCE(SUM(i.quantite),0) ventes FROM revues r LEFT JOIN commande_items i ON i.revue_id=r.id GROUP BY r.id ORDER BY ventes DESC",
        }
        if name not in queries:
            raise ValueError("Rapport inconnu.")
        return self.db.fetch_all(queries[name])

