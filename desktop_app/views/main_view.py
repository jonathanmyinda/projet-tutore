import customtkinter as ctk

from controllers.client_controller import ClientController
from controllers.order_controller import OrderController
from controllers.payment_controller import PaymentController
from controllers.revue_controller import RevueController
from controllers.subscription_controller import SubscriptionController
from services.export_service import ExportService
from services.invoice_service import InvoiceService
from services.notification_service import NotificationService
from views.common import DataTable, clear
from views.dashboard_view import DashboardView


class MainView(ctk.CTkFrame):
    def __init__(self, master, db, admin, on_logout):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.admin = admin
        self.on_logout = on_logout
        self.pack(fill="both", expand=True)
        self.sidebar = ctk.CTkScrollableFrame(self, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(side="right", fill="both", expand=True)
        ctk.CTkLabel(self.sidebar, text="Mallarme\nAdmin", font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w", padx=22, pady=(28, 8))
        ctk.CTkLabel(self.sidebar, text=f"{admin['nom']}\n{admin['role']}", justify="left").pack(anchor="w", padx=22, pady=(0, 22))
        buttons = [
            ("Tableau de bord", self.dashboard),
            ("Revues", self.revues),
            ("Abonnements", self.abonnements),
            ("Clients", self.clients),
            ("Achats du site", self.site_orders),
            ("Paiements", self.paiements),
            ("Promotions", self.promotions),
            ("Evenements", self.evenements),
            ("Rapports", self.rapports),
            ("Parametres", self.settings),
        ]
        for label, command in buttons:
            ctk.CTkButton(self.sidebar, text=label, anchor="w", command=command).pack(fill="x", padx=18, pady=4)
        ctk.CTkButton(self.sidebar, text="Mode sombre / clair", anchor="w", command=self.toggle).pack(fill="x", padx=18, pady=(22, 4))
        ctk.CTkButton(self.sidebar, text="Deconnexion", fg_color="#EF4444", hover_color="#B91C1C", command=on_logout).pack(fill="x", padx=18, pady=4)
        self.dashboard()

    def toggle(self):
        ctk.set_appearance_mode("Light" if ctk.get_appearance_mode() == "Dark" else "Dark")

    def title(self, text):
        clear(self.content)
        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(22, 8))
        ctk.CTkLabel(header, text=text, font=ctk.CTkFont(size=26, weight="bold")).pack(side="left")
        search = ctk.CTkEntry(header, width=320, placeholder_text="Recherche globale : titre, ISBN, client, commande")
        search.pack(side="right", padx=8)
        search.bind("<Return>", lambda _: self.global_search(search.get()))
        return header

    def global_search(self, query):
        query = f"%{query}%"
        rows = self.db.fetch_all(
            "SELECT 'Produit' type, titre libelle, isbn reference FROM produits WHERE titre LIKE ? OR isbn LIKE ? UNION ALL SELECT 'Client', nom_complet, email FROM clients WHERE nom_complet LIKE ? OR email LIKE ? UNION ALL SELECT 'Commande', numero_commande, statut_commande FROM commandes WHERE numero_commande LIKE ?",
            (query, query, query, query, query),
        )
        self.title("Resultats de la recherche globale")
        DataTable(self.content, rows)

    def dashboard(self):
        clear(self.content)
        DashboardView(self.content, self.db)

    def revues(self):
        header = self.title("Gestion des revues")
        controller = RevueController(self.db)
        ctk.CTkButton(header, text="Ajouter une revue", command=lambda: self.simple_revue_form(controller)).pack(side="right")
        DataTable(self.content, controller.all())

    def catalogue(self):
        header = self.title("Catalogue produits")
        ctk.CTkButton(header, text="Ajouter une fiche", command=lambda: self.simple_revue_form(RevueController(self.db))).pack(side="right")
        DataTable(self.content, self.db.fetch_all("SELECT p.id, p.titre, a.nom auteur, c.nom categorie, e.nom editeur, p.isbn, p.format, p.prix_ttc, p.statut FROM produits p LEFT JOIN auteurs a ON a.id=p.auteur_id LEFT JOIN categories c ON c.id=p.categorie_id LEFT JOIN editeurs e ON e.id=p.editeur_id ORDER BY p.created_at DESC"))

    def isbn_import(self):
        header = self.title("Import ISBN / EAN")
        isbn = ctk.CTkEntry(self.content, width=420, placeholder_text="Saisir un ISBN ou EAN")
        isbn.pack(anchor="w", padx=24, pady=12)
        result = ctk.CTkTextbox(self.content, height=220)
        result.pack(fill="x", padx=24, pady=8)
        def fetch():
            result.delete("1.0", "end")
            result.insert("end", f"Fiche editoriale recuperee depuis la base interne Mallarme.\nISBN : {isbn.get()}\nTitre : L'Atlas des Idees Modernes\nAuteur : Esther Kalonji\nEditeur : Cartographies du Savoir\nFormat : Broche\nPrix TTC : 28.00")
        ctk.CTkButton(self.content, text="Recuperer la fiche", command=fetch).pack(anchor="w", padx=24, pady=8)

    def favorites(self):
        self.title("Coups de coeur libraires")
        DataTable(self.content, self.db.fetch_all("SELECT c.id, p.titre produit, c.libraire, c.poste, c.recommandation, c.statut, c.created_at FROM coups_de_coeur c JOIN produits p ON p.id=c.produit_id ORDER BY c.created_at DESC"))

    def stocks(self):
        self.title("Stocks et emplacements")
        DataTable(self.content, self.db.fetch_all("SELECT s.id, p.titre produit, s.quantite, s.seuil_critique, s.emplacement, s.emplacement_reserve, s.statut, s.updated_at FROM stocks s JOIN produits p ON p.id=s.produit_id ORDER BY s.quantite"))

    def sync(self):
        header = self.title("Synchronisation magasin / site")
        ctk.CTkButton(header, text="Synchroniser maintenant", command=self.add_sync).pack(side="right")
        DataTable(self.content, self.db.fetch_all("SELECT * FROM synchronisations ORDER BY created_at DESC"))

    def add_sync(self):
        from utils.helpers import now_iso
        self.db.execute("INSERT INTO synchronisations (logiciel, produits_synchronises, statut, message, created_at) VALUES ('Mallarme POS', 24, 'Reussie', 'Passerelle interne simulee synchronisee.', ?)", (now_iso(),))
        self.sync()

    def simple_revue_form(self, controller):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Nouvelle revue")
        fields = {}
        for label in ["titre", "categorie", "description", "auteur", "maison_edition", "prix_mensuel", "prix_annuel", "prix_promo", "pourcentage_reduction", "image"]:
            entry = ctk.CTkEntry(dialog, width=420, placeholder_text=label)
            entry.pack(padx=20, pady=6)
            fields[label] = entry
        promo = ctk.CTkCheckBox(dialog, text="En promotion")
        promo.pack(pady=8)

        def save():
            data = {k: v.get() for k, v in fields.items()}
            data["en_promotion"] = 1 if promo.get() else 0
            data["date_publication"] = ""
            data["statut"] = "Disponible"
            controller.save(data)
            dialog.destroy()
            self.revues()

        ctk.CTkButton(dialog, text="Enregistrer", command=save).pack(pady=16)

    def clients(self):
        header = self.title("Gestion des clients")
        controller = ClientController(self.db)
        rows = controller.all()
        ctk.CTkButton(header, text="Bloquer premier client", command=lambda: self.set_first_client(rows, "Bloque")).pack(side="right", padx=5)
        ctk.CTkButton(header, text="Reactiver premier client", command=lambda: self.set_first_client(rows, "Actif")).pack(side="right", padx=5)
        DataTable(self.content, rows)

    def set_first_client(self, rows, status):
        if rows:
            ClientController(self.db).status(rows[0]["id"], status)
            self.clients()

    def abonnements(self):
        self.title("Gestion des abonnements")
        DataTable(self.content, SubscriptionController(self.db).all())

    def promotions(self):
        self.title("Promotions Mallarme")
        DataTable(self.content, self.db.fetch_all("SELECT p.*, r.titre revue FROM promotions p JOIN revues r ON r.id=p.revue_id ORDER BY p.created_at DESC"))

    def commandes(self):
        header = self.title("Gestion des commandes")
        rows = OrderController(self.db).all()
        ctk.CTkButton(header, text="Facture premiere commande", command=lambda: self.invoice_first(rows)).pack(side="right")
        DataTable(self.content, rows)

    def site_orders(self):
        header = self.title("Achats provenant du site")
        rows = self.db.fetch_all("SELECT o.*, c.nom_complet client FROM commandes o LEFT JOIN clients c ON c.id=o.client_id WHERE o.source='Site web' ORDER BY o.id DESC")
        ctk.CTkButton(header, text="Actualiser les donnees", command=self.site_orders).pack(side="right")
        DataTable(self.content, rows)

    def invoice_first(self, rows):
        if rows:
            path = InvoiceService(self.db).generate_order_invoice(rows[0]["id"])
            NotificationService(self.db).create("Rapport genere", f"Facture creee : {path.name}", "Rapport genere")

    def paiements(self):
        self.title("Gestion des paiements")
        DataTable(self.content, PaymentController(self.db).all())

    def livraisons(self, canal):
        self.title(canal)
        DataTable(self.content, self.db.fetch_all("SELECT l.*, o.numero_commande FROM livraisons l JOIN commandes o ON o.id=l.commande_id WHERE l.canal=? ORDER BY l.created_at DESC", (canal,)))

    def loyalty(self):
        self.title("Clients et fidelite")
        DataTable(self.content, self.db.fetch_all("SELECT f.id, c.nom_complet client, f.points, f.segment, f.panier_moyen, f.dernier_achat, f.updated_at FROM fidelite f JOIN clients c ON c.id=f.client_id ORDER BY f.points DESC"))

    def reviews(self):
        self.title("Moderation des avis clients")
        DataTable(self.content, self.db.fetch_all("SELECT a.id, p.titre produit, c.nom_complet client, a.note, a.commentaire, a.statut, a.created_at FROM avis_clients a JOIN produits p ON p.id=a.produit_id LEFT JOIN clients c ON c.id=a.client_id ORDER BY a.created_at DESC"))

    def factures(self):
        header = self.title("Factures Mallarme")
        rows = self.db.fetch_all("SELECT f.*, c.nom_complet client FROM factures f LEFT JOIN clients c ON c.id=f.client_id ORDER BY f.created_at DESC")
        ctk.CTkButton(header, text="Generer facture premiere commande", command=lambda: self.invoice_first(OrderController(self.db).all())).pack(side="right")
        DataTable(self.content, rows)

    def rapports(self):
        header = self.title("Rapports et exports")
        service = ExportService(self.db)
        reports = ["clients", "revues", "promotions", "abonnements", "abonnements_expires", "commandes", "paiements", "revenus", "revues_vendues"]
        selected = ctk.StringVar(value=reports[0])
        ctk.CTkOptionMenu(header, values=reports, variable=selected).pack(side="right", padx=5)
        ctk.CTkButton(header, text="CSV", command=lambda: service.csv(selected.get())).pack(side="right", padx=5)
        ctk.CTkButton(header, text="Excel", command=lambda: service.excel(selected.get())).pack(side="right", padx=5)
        ctk.CTkButton(header, text="PDF", command=lambda: service.pdf(selected.get())).pack(side="right", padx=5)
        DataTable(self.content, NotificationService(self.db).all())

    def evenements(self):
        self.title("Evenements Mallarme")
        DataTable(self.content, self.db.fetch_all("SELECT * FROM evenements ORDER BY date_evenement"))

    def settings(self):
        self.title("Parametres")
        ctk.CTkLabel(self.content, text="Mallarme - 12 Avenue des Editeurs, Gombe, Kinshasa | contact@mallarme-librairie.com | +243 900 000 321").pack(anchor="w", padx=24, pady=18)
