import customtkinter as ctk

from controllers.dashboard_controller import DashboardController


class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, parent, db):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        controller = DashboardController(db)
        stats = controller.stats()
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=22, pady=(20, 10))
        ctk.CTkLabel(header, text="Tableau de bord", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")
        ctk.CTkButton(header, text="Actualiser les donnees", command=lambda: self.reload(parent, db)).pack(side="right")
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=16)
        essential = {
            "revues disponibles": stats["disponibles"],
            "revues en promotion": stats["promotions"],
            "abonnements actifs": stats["actifs"],
            "abonnements expires": stats["expires"],
            "nouveaux achats du site": db.fetch_one("SELECT COUNT(*) total FROM commandes WHERE source='Site web'")["total"],
            "paiements recus": db.fetch_one("SELECT COUNT(*) total FROM paiements WHERE statut='Paye'")["total"],
            "revenus du mois": stats["revenus_mois"],
            "clients actifs": db.fetch_one("SELECT COUNT(*) total FROM clients WHERE statut='Actif'")["total"],
        }
        for index, (key, value) in enumerate(essential.items()):
            card = ctk.CTkFrame(grid, corner_radius=14)
            card.grid(row=index // 4, column=index % 4, sticky="nsew", padx=5, pady=5)
            grid.grid_columnconfigure(index % 4, weight=1)
            ctk.CTkLabel(card, text=key.replace("_", " ").upper(), text_color="#94A3B8").pack(anchor="w", padx=12, pady=(12, 0))
            ctk.CTkLabel(card, text=str(round(value, 2)), font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=12, pady=(2, 12))
        chart_box = ctk.CTkFrame(self, corner_radius=14)
        chart_box.pack(fill="both", expand=True, padx=22, pady=16)
        self.draw_charts(chart_box, controller)

    def reload(self, parent, db):
        self.destroy()
        DashboardView(parent, db)

    def draw_charts(self, parent, controller):
        try:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure
        except ImportError:
            ctk.CTkLabel(parent, text="Matplotlib requis pour afficher les graphiques.").pack(pady=20)
            return
        fig = Figure(figsize=(11, 7), dpi=100)
        rev = controller.monthly_revenue()
        ax1 = fig.add_subplot(231)
        ax1.bar([r["mois"] for r in rev], [r["total"] for r in rev], color="#2563EB")
        ax1.set_title("Revenus mensuels")
        pop = controller.popular()
        ax2 = fig.add_subplot(232)
        ax2.barh([p["titre"] for p in pop], [p["total"] for p in pop], color="#D4AF37")
        ax2.set_title("Revues les plus achetees")
        statuses = controller.subscription_statuses()
        ax3 = fig.add_subplot(233)
        ax3.pie([r["total"] for r in statuses], labels=[r["statut"] for r in statuses], autopct="%1.0f%%")
        ax3.set_title("Abonnements par statut")
        orders = controller.site_orders_monthly()
        ax4 = fig.add_subplot(234)
        ax4.bar([r["mois"] for r in orders], [r["total"] for r in orders], color="#16A34A")
        ax4.set_title("Achats du site par mois")
        modes = controller.payment_modes()
        ax5 = fig.add_subplot(235)
        ax5.barh([r["mode"] for r in modes], [r["total"] for r in modes], color="#F97316")
        ax5.set_title("Repartition des paiements")
        fig.add_subplot(236).axis("off")
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)
