class DashboardController:
    def __init__(self, db):
        self.db = db

    def stats(self):
        one = self.db.fetch_one
        return {
            "produits": one("SELECT COUNT(*) total FROM produits")["total"],
            "revues": one("SELECT COUNT(*) total FROM revues")["total"],
            "disponibles": one("SELECT COUNT(*) total FROM revues WHERE statut='Disponible'")["total"],
            "promotions": one("SELECT COUNT(*) total FROM revues WHERE en_promotion=1")["total"],
            "nouveautes": one("SELECT COUNT(*) total FROM revues WHERE date(date_publication) >= date('now','-45 day')")["total"],
            "abonnements": one("SELECT COUNT(*) total FROM abonnements")["total"],
            "actifs": one("SELECT COUNT(*) total FROM abonnements WHERE statut='Actif'")["total"],
            "expires": one("SELECT COUNT(*) total FROM abonnements WHERE statut='Expire'")["total"],
            "clients": one("SELECT COUNT(*) total FROM clients")["total"],
            "commandes": one("SELECT COUNT(*) total FROM commandes")["total"],
            "commandes_mois": one("SELECT COUNT(*) total FROM commandes WHERE strftime('%Y-%m', date_commande)=strftime('%Y-%m','now')")["total"],
            "revenus_mois": one("SELECT COALESCE(SUM(montant),0) total FROM paiements WHERE strftime('%Y-%m', date_paiement)=strftime('%Y-%m','now')")["total"],
            "revenus_total": one("SELECT COALESCE(SUM(montant),0) total FROM paiements")["total"],
            "revenus_annuels": one("SELECT COALESCE(SUM(montant),0) total FROM paiements WHERE strftime('%Y', date_paiement)=strftime('%Y','now')")["total"],
            "paiements_attente": one("SELECT COUNT(*) total FROM paiements WHERE statut='En attente'")["total"],
            "stock_critique": one("SELECT COUNT(*) total FROM stocks WHERE quantite<=seuil_critique")["total"],
            "panier_moyen": one("SELECT COALESCE(AVG(montant_total),0) total FROM commandes")["total"],
            "ca_click_collect": one("SELECT COALESCE(SUM(o.montant_total),0) total FROM commandes o JOIN livraisons l ON l.commande_id=o.id WHERE l.canal='Click & Collect'")["total"],
            "ca_livraison": one("SELECT COALESCE(SUM(o.montant_total),0) total FROM commandes o JOIN livraisons l ON l.commande_id=o.id WHERE l.canal='Livraison'")["total"],
        }

    def monthly_revenue(self):
        return self.db.fetch_all("SELECT strftime('%Y-%m', date_paiement) mois, SUM(montant) total FROM paiements GROUP BY mois ORDER BY mois")

    def categories(self):
        return self.db.fetch_all("SELECT categorie, COUNT(*) total FROM revues GROUP BY categorie")

    def popular(self):
        return self.db.fetch_all("SELECT r.titre, COALESCE(SUM(i.quantite),0) total FROM revues r LEFT JOIN commande_items i ON i.revue_id=r.id GROUP BY r.id ORDER BY total DESC LIMIT 6")

    def subscription_statuses(self):
        return self.db.fetch_all("SELECT statut, COUNT(*) total FROM abonnements GROUP BY statut")

    def site_orders_monthly(self):
        return self.db.fetch_all("SELECT strftime('%Y-%m', date_commande) mois, COUNT(*) total FROM commandes WHERE source='Site web' GROUP BY mois ORDER BY mois")

    def payment_modes(self):
        return self.db.fetch_all("SELECT mode_paiement mode, COUNT(*) total FROM paiements GROUP BY mode_paiement")
