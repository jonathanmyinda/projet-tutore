from config import INVOICES_DIR


class InvoiceService:
    def __init__(self, db):
        self.db = db
        INVOICES_DIR.mkdir(parents=True, exist_ok=True)

    def generate_order_invoice(self, order_id):
        order = self.db.fetch_one(
            "SELECT o.*, c.nom_complet, c.email, c.telephone FROM commandes o LEFT JOIN clients c ON c.id=o.client_id WHERE o.id=?",
            (order_id,),
        )
        if not order:
            raise ValueError("Commande introuvable.")
        items = self.db.fetch_all(
            "SELECT i.*, r.titre FROM commande_items i JOIN revues r ON r.id=i.revue_id WHERE i.commande_id=?",
            (order_id,),
        )
        path = INVOICES_DIR / f"facture_{order['numero_commande']}.pdf"
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen import canvas
        except ImportError as exc:
            raise RuntimeError("ReportLab est requis pour generer les factures.") from exc
        c = canvas.Canvas(str(path), pagesize=A4)
        _, height = A4
        y = height - 50
        c.setFont("Helvetica-Bold", 18)
        c.drawString(40, y, "Mallarme - Facture")
        y -= 35
        c.setFont("Helvetica", 10)
        lines = [
            "12 Avenue des Editeurs, Gombe, Kinshasa",
            "contact@mallarme-librairie.com | +243 900 000 321",
            f"Numero facture : FAC-{order['numero_commande']}",
            f"Commande : {order['numero_commande']}",
            f"Client : {order.get('nom_complet') or 'Client invite'}",
            f"Email : {order.get('email') or ''}",
            f"Telephone : {order.get('telephone') or ''}",
            f"Mode paiement : {order['mode_paiement']}",
            f"Date : {order['date_commande']}",
            f"Statut : {order['statut_paiement']}",
        ]
        for line in lines:
            c.drawString(40, y, line)
            y -= 18
        y -= 12
        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, y, "Articles")
        y -= 18
        c.setFont("Helvetica", 9)
        for item in items:
            c.drawString(40, y, f"{item['titre']} x{item['quantite']} - {item['prix_unitaire']:.2f} - {item['sous_total']:.2f}")
            y -= 16
        y -= 10
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, f"Montant total : {order['montant_total']:.2f}")
        c.setFont("Helvetica", 9)
        c.drawString(40, 45, "Merci pour votre confiance. Facture generee automatiquement par Mallarme.")
        c.save()
        return path
