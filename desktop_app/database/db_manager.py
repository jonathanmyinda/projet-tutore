import hashlib
import sqlite3
from datetime import date, timedelta

from config import DATABASE_DIR, DATABASE_PATH, EXPORTS_DIR, INVOICES_DIR, SCHEMA_PATH
from utils.helpers import now_iso, number, today_iso


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class DatabaseManager:
    def __init__(self, path=DATABASE_PATH):
        self.path = path
        DATABASE_DIR.mkdir(parents=True, exist_ok=True)
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        INVOICES_DIR.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            self.ensure_column(conn, "commandes", "mode_reception", "TEXT DEFAULT 'Retrait en librairie'")
            self.ensure_column(conn, "commandes", "source", "TEXT DEFAULT 'Administration'")
            if conn.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 0:
                self.seed(conn)
            conn.execute("UPDATE revues SET en_promotion=CASE WHEN id IN (1,3,5,7,10,12,17) THEN 1 ELSE 0 END, prix_promo=CASE WHEN id IN (1,3,5,7,10,12,17) THEN COALESCE(prix_promo, ROUND(prix_mensuel*0.82,2)) ELSE NULL END, pourcentage_reduction=CASE WHEN id IN (1,3,5,7,10,12,17) THEN CASE WHEN pourcentage_reduction=0 THEN 18 ELSE pourcentage_reduction END ELSE 0 END")
            conn.commit()

    @staticmethod
    def ensure_column(conn, table, column, definition):
        columns = [row["name"] for row in conn.execute(f"PRAGMA table_info({table})")]
        if column not in columns:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")

    def fetch_all(self, query, params=()):
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(query, params).fetchall()]

    def fetch_one(self, query, params=()):
        with self.connect() as conn:
            row = conn.execute(query, params).fetchone()
            return dict(row) if row else None

    def execute(self, query, params=()):
        with self.connect() as conn:
            cur = conn.execute(query, params)
            conn.commit()
            return cur.lastrowid

    def seed(self, conn):
        admins = [
            ("Administrateur Mallarme", "admin@mallarme.com", hash_password("admin123"), "Administrateur", now_iso()),
            ("Manager Editorial Mallarme", "manager@mallarme.com", hash_password("manager123"), "Manager", now_iso()),
        ]
        conn.executemany("INSERT INTO admins (nom, email, mot_de_passe, role, created_at) VALUES (?, ?, ?, ?, ?)", admins)

        clients = [
            ("Cedric Kalonji", "cedric.kalonji@axis-conseil.cd", "+243 811 240 101", "Avenue Wagenia 18", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Grace Mavungu", "grace.mavungu@unikin.ac.cd", "+243 822 480 112", "Campus Universitaire", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Prof. Lionel Kabeya", "lionel.kabeya@researchmail.org", "+243 833 515 220", "Quartier GB", "Lubumbashi", "RDC", "Actif", now_iso()),
            ("Ariane Mboko", "ariane.mboko@strategie-afrique.com", "+242 066 120 450", "Plateaux", "Brazzaville", "Congo", "Actif", now_iso()),
            ("Dr Joyce Matadi", "joyce.matadi@santeplus.cd", "+243 844 600 905", "Gombe", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Samuel Ntumba", "samuel.ntumba@founders.cd", "+243 899 110 382", "Limete Industriel", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Mireille Kone", "mireille.kone@financeci.com", "+225 070 440 910", "Cocody", "Abidjan", "Cote d'Ivoire", "Actif", now_iso()),
            ("Patrick Beya", "patrick.beya@logispace.cd", "+243 812 330 771", "Avenue du Commerce", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Sarah Tshibangu", "sarah.tshibangu@leadershipforum.org", "+243 850 440 881", "Kintambo", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Lucien Mbemba", "lucien.mbemba@geostrategy.net", "+242 055 908 331", "Centre-ville", "Pointe-Noire", "Congo", "Actif", now_iso()),
            ("Emmanuelle Kiala", "emmanuelle.kiala@wellbeing.africa", "+243 890 720 663", "Ngaliema", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Richard Bolenge", "richard.bolenge@capitalrdc.cd", "+243 813 770 421", "Gombe", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Beatrice Lufungula", "beatrice.lufungula@institutculture.cd", "+243 817 405 610", "Lingwala", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Christian Moke", "christian.moke@urbanlab.cd", "+243 823 615 450", "Bandalungwa", "Kinshasa", "RDC", "Actif", now_iso()),
            ("Noella Sefu", "noella.sefu@campusavenir.org", "+243 851 220 784", "Lemba", "Kinshasa", "RDC", "Actif", now_iso()),
        ]
        conn.executemany("INSERT INTO clients (nom_complet, email, telephone, adresse, ville, pays, statut, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", clients)

        revues = demo_revues()
        conn.executemany(
            """
            INSERT INTO revues (titre, categorie, description, auteur, maison_edition, prix_mensuel, prix_annuel, prix_promo, en_promotion, pourcentage_reduction, image, date_publication, statut)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            revues,
        )
        conn.execute("UPDATE revues SET en_promotion=CASE WHEN id IN (1,3,5,7,10,12,17) THEN 1 ELSE 0 END, prix_promo=CASE WHEN id IN (1,3,5,7,10,12,17) THEN prix_promo ELSE NULL END, pourcentage_reduction=CASE WHEN id IN (1,3,5,7,10,12,17) THEN pourcentage_reduction ELSE 0 END")

        start = date.today() - timedelta(days=20)
        abonnements = []
        for i in range(1, 16):
            duree = "Annuel" if i % 2 else "Mensuel"
            end = start + timedelta(days=365 if duree == "Annuel" else 30)
            statut = "Actif" if i not in (3, 6) else "Expire"
            abonnements.append((number("ABN"), ((i - 1) % 12) + 1, ((i - 1) % 18) + 1, start.isoformat(), end.isoformat(), duree, statut, 79 + i * 4, now_iso()))
        conn.executemany(
            "INSERT INTO abonnements (numero_abonnement, client_id, revue_id, date_debut, date_fin, duree, statut, montant, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            abonnements,
        )

        for i in range(1, 13):
            client_id = ((i - 1) % 12) + 1
            total = 35 + i * 12
            mode = ["Mobile Money", "Carte Visa", "PayPal", "Especes"][i % 4]
            statut_paiement = "Paye" if i % 3 else "En attente"
            statut_commande = "Payee" if statut_paiement == "Paye" else "En attente"
            cur = conn.execute(
                "INSERT INTO commandes (numero_commande, client_id, montant_total, mode_paiement, statut_paiement, statut_commande, date_commande) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (number("CMD"), client_id, total, mode, statut_paiement, statut_commande, (date.today() - timedelta(days=i)).isoformat()),
            )
            revue_id = ((i - 1) % 18) + 1
            conn.execute(
                "INSERT INTO commande_items (commande_id, revue_id, type_abonnement, quantite, prix_unitaire, sous_total) VALUES (?, ?, ?, ?, ?, ?)",
                (cur.lastrowid, revue_id, "Mensuel", 1 + (i % 2), total / (1 + (i % 2)), total),
            )
            conn.execute(
                "INSERT INTO paiements (numero_paiement, client_id, commande_id, abonnement_id, montant, date_paiement, mode_paiement, statut) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (number("PAY"), client_id, cur.lastrowid, i, total, date.today().isoformat(), mode, statut_paiement),
            )
            conn.execute("INSERT INTO livraisons (commande_id, canal, adresse, suivi, statut, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)", (cur.lastrowid, "Click & Collect" if i % 2 else "Livraison", "12 Avenue des Editeurs, Gombe" if i % 2 else "Adresse client", f"MLR-{i:05}", "Pret a etre retire" if i % 2 else "A expedier", now_iso(), now_iso()))
        for i in range(13, 19):
            client_id = ((i - 1) % 15) + 1
            total = 55 + i * 7
            cur = conn.execute("INSERT INTO commandes (numero_commande, client_id, montant_total, mode_paiement, statut_paiement, statut_commande, date_commande) VALUES (?, ?, ?, 'Paiement au retrait', 'En attente', 'A preparer - Click & Collect', ?)", (number("CMD"), client_id, total, (date.today() - timedelta(days=i)).isoformat()))
            conn.execute("INSERT INTO commande_items (commande_id, revue_id, type_abonnement, quantite, prix_unitaire, sous_total) VALUES (?, ?, 'Broche', 1, ?, ?)", (cur.lastrowid, ((i - 1) % 18) + 1, total, total))
            conn.execute("INSERT INTO livraisons (commande_id, canal, adresse, suivi, statut, created_at, updated_at) VALUES (?, 'Click & Collect', '12 Avenue des Editeurs, Gombe', ?, 'A preparer', ?, ?)", (cur.lastrowid, f"MLR-{i:05}", now_iso(), now_iso()))

        for revue_id in (1, 3, 5, 7, 10, 12, 17):
            conn.execute("INSERT INTO promotions (revue_id, titre, reduction, date_debut, date_fin, statut, created_at) VALUES (?, ?, 20, ?, ?, 'Active', ?)", (revue_id, f"Offre editoriale Mallarme #{revue_id}", today_iso(), (date.today() + timedelta(days=30)).isoformat(), now_iso()))
        events = [
            ("Soiree Mallarme - Nouvelles voix editoriales", "2026-07-04", "18h30", "Salon Mallarme, Gombe", "Rencontre avec des redacteurs et editeurs autour des revues culturelles emergentes.", "Rencontre", 80, "A venir", now_iso()),
            ("Rencontre Business & Finance", "2026-07-11", "17h00", "Espace Conference Mallarme", "Discussion sur les lectures utiles aux dirigeants, analystes et entrepreneurs.", "Conference", 120, "A venir", now_iso()),
            ("Club lecture : Culture et Civilisations", "2026-07-18", "16h00", "Bibliotheque privee Mallarme", "Lecture commentee autour des grandes revues culturelles du mois.", "Club lecture", 45, "A venir", now_iso()),
            ("Atelier professionnel : Lire pour mieux decider", "2026-07-25", "09h30", "Salle Atelier Mallarme", "Methode de veille et de lecture strategique pour cadres et consultants.", "Atelier", 35, "A venir", now_iso()),
            ("Presentation des revues internationales du trimestre", "2026-08-02", "18h00", "Galerie Mallarme", "Selection commentee de publications internationales nouvellement referencees.", "Presentation", 90, "A venir", now_iso()),
            ("Semaine speciale Etudiants & Recherche", "2026-08-12", "10h00", "Mallarme Campus Corner", "Acces privilegie aux revues scientifiques et educatives pour jeunes chercheurs.", "Semaine", 200, "A venir", now_iso()),
            ("Matinee jeunesse et transmission", "2026-08-22", "10h30", "Espace Jeunesse Mallarme", "Lectures partagees et conseils aux familles, enseignants et mediateurs.", "Jeunesse", 70, "A venir", now_iso()),
            ("Dialogue autour des villes africaines", "2026-09-05", "17h30", "Salon des Idees Mallarme", "Conversation avec auteurs et urbanistes autour de Penser l'Afrique Urbaine.", "Rencontre", 100, "A venir", now_iso()),
        ]
        conn.executemany("INSERT INTO evenements (titre, date_evenement, heure, lieu, description, type, places, statut, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", events)
        for i in range(1, 9):
            conn.execute("INSERT INTO factures (numero_facture, commande_id, client_id, montant, chemin_pdf, statut, created_at) VALUES (?, ?, ?, ?, ?, 'Generee', ?)", (number("FAC"), i, ((i - 1) % 12) + 1, 90 + i * 8, f"reports/invoices/facture_mallarme_{i}.pdf", now_iso()))
        conn.executemany("INSERT INTO parametres (cle, valeur, updated_at) VALUES (?, ?, ?)", [("nom", "Mallarme", now_iso()), ("adresse", "12 Avenue des Editeurs, Gombe, Kinshasa", now_iso()), ("email", "contact@mallarme-librairie.com", now_iso()), ("telephone", "+243 900 000 321", now_iso())])
        notes = [
            ("Nouvelle commande", "Une commande institutionnelle vient d'etre enregistree.", "Nouvelle commande", 0, now_iso()),
            ("Paiement recu", "Un paiement Carte Visa a ete confirme pour Horizons Economiques.", "Paiement recu", 0, now_iso()),
            ("Abonnement expirant bientot", "Trois abonnements annuels arrivent a echeance dans les prochaines semaines.", "Abonnement expirant bientot", 0, now_iso()),
            ("Abonnement expire", "Deux abonnements necessitent un suivi commercial.", "Abonnement expire", 0, now_iso()),
            ("Revue indisponible", "Une verification de stock est recommandee pour une revue culturelle.", "Revue indisponible", 0, now_iso()),
            ("Promotion active", "Huit offres Mallarme sont actives ce mois-ci.", "Promotion active", 0, now_iso()),
            ("Rapport genere", "Le rapport mensuel des revenus a ete prepare.", "Rapport genere", 0, now_iso()),
            ("Nouvel evenement", "La Soiree Mallarme est ouverte aux inscriptions.", "Evenement", 0, now_iso()),
            ("Client institutionnel", "Une demande pack Institution a ete signalee.", "Client", 0, now_iso()),
            ("Performance commerciale", "Les revues Business & Finance progressent cette semaine.", "Statistique", 0, now_iso()),
        ]
        conn.executemany("INSERT INTO notifications (titre, message, type, lu, created_at) VALUES (?, ?, ?, ?, ?)", notes)
        self.seed_omnichannel(conn)

    def seed_omnichannel(self, conn):
        categories = ["Culture & Societe", "Business & Finance", "Technologie", "Sciences", "Sante", "Art & Design", "Education", "Actualite internationale", "Entrepreneuriat", "Litterature"]
        conn.executemany("INSERT INTO categories (nom, description, created_at) VALUES (?, ?, ?)", [(name, f"Selection Mallarme : {name}", now_iso()) for name in categories])
        authors = ["Claire Mbuyi", "Julien Mavungu", "Esther Kalonji", "Marc Elonga", "Nadine Kasongo", "Alain Mukendi", "Patrick Kanza", "Nadia Ilunga", "Aime Kabongo", "Mireille Kone", "Lucien Mbemba", "Emmanuelle Kiala"]
        conn.executemany("INSERT INTO auteurs (nom, biographie, created_at) VALUES (?, ?, ?)", [(name, f"{name} contribue a la selection editoriale Mallarme par des travaux reconnus et accessibles.", now_iso()) for name in authors])
        publishers = ["Mallarme Editions", "Atelier Mallarme", "Digital Press Kinshasa", "Care Editions", "Laboratoire Editorial", "Executive Press", "Formes Contemporaines", "Cites Africaines"]
        conn.executemany("INSERT INTO editeurs (nom, pays, created_at) VALUES (?, 'RDC', ?)", [(name, now_iso()) for name in publishers])
        source = demo_revues() + [
            ("Les Grandes Mutations du Travail", "Business & Finance", "Travail hybride, competences et automatisation.", "Nadine Kasongo", "Perspectives Sociales", 18, 18, 15, 1, 17, "", today_iso(), "Disponible"),
            ("Penser l'Afrique Urbaine", "Culture & Societe", "Villes, mobilites et cultures urbaines africaines.", "Alain Mukendi", "Cites Africaines", 22, 22, 0, 0, 0, "", today_iso(), "Disponible"),
            ("Carnets de Lecture Contemporaine", "Litterature", "Chroniques et recommandations de lecture contemporaines.", "Claire Mbuyi", "Atelier Mallarme", 16, 16, 0, 0, 0, "", today_iso(), "Disponible"),
            ("L'Atlas des Idees Modernes", "Education", "Un ouvrage visuel pour comprendre les concepts contemporains.", "Esther Kalonji", "Mallarme Editions", 28, 28, 24, 1, 14, "", today_iso(), "Disponible"),
            ("Management & Decision", "Entrepreneuriat", "Methodes de pilotage pour responsables et dirigeants.", "Julien Mavungu", "Executive Press", 24, 24, 0, 0, 0, "", today_iso(), "Disponible"),
            ("Architecture des Mondes Nouveaux", "Art & Design", "Architectures durables et hospitalieres.", "Marc Elonga", "Formes Contemporaines", 32, 32, 27, 1, 16, "", today_iso(), "Disponible"),
        ]
        for index, item in enumerate(source, 1):
            title, category, description, author, publisher, monthly, _, _, _, _, image, _, _ = item
            author_id = (index - 1) % len(authors) + 1
            category_id = categories.index(category) + 1 if category in categories else 1
            editor_id = (index - 1) % len(publishers) + 1
            tax = 5.5 if index % 5 else 20
            price = float(monthly)
            cur = conn.execute(
                "INSERT INTO produits (titre, auteur_id, categorie_id, editeur_id, isbn, format, type_produit, description, extrait, avis_libraire, prix_ht, taux_tva, prix_ttc, image, statut, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Actif', ?, ?)",
                (title, author_id, category_id, editor_id, f"97824908{4100+index}", "Revue" if index <= 18 else "Broche", "Revue" if index <= 18 else "Livre", description, "Extrait editorial disponible dans la fiche Mallarme.", "Lecture recommandee pour sa clarte et sa profondeur.", price / (1 + tax / 100), tax, price, image, now_iso(), now_iso()),
            )
            qty = 2 if index % 7 == 0 else 6 + (index * 3) % 24
            status = "Stock bas" if qty <= 3 else "En stock"
            conn.execute("INSERT INTO stocks (produit_id, quantite, seuil_critique, emplacement, emplacement_reserve, statut, updated_at) VALUES (?, ?, 3, ?, ?, ?, ?)", (cur.lastrowid, qty, f"Rayon {chr(65 + index % 6)}-{index%4+1}", f"Reserve R-{index:02}", status, now_iso()))
        for product_id in range(1, 11):
            conn.execute("INSERT INTO stock_mouvements (produit_id, type_mouvement, quantite, motif, created_at) VALUES (?, ?, ?, ?, ?)", (product_id, "Entree" if product_id % 2 else "Sortie", 2 + product_id, "Ajustement inventaire Mallarme", now_iso()))
            conn.execute("INSERT INTO coups_de_coeur (produit_id, libraire, poste, recommandation, statut, created_at) VALUES (?, ?, ?, ?, 'Publie', ?)", (product_id, authors[(product_id - 1) % 4], "Libraire conseil", "Une lecture retenue pour sa qualite editoriale et sa pertinence.", now_iso()))
        for extra in range(1, 8):
            order_id = extra
            product_id = 18 + extra
            conn.execute("INSERT INTO commande_items (commande_id, revue_id, type_abonnement, quantite, prix_unitaire, sous_total) VALUES (?, ?, 'Broche', 1, ?, ?)", (order_id, ((product_id - 1) % 18) + 1, 16 + extra, 16 + extra))
        for client_id in range(1, 16):
            conn.execute("INSERT INTO fidelite (client_id, points, segment, panier_moyen, dernier_achat, updated_at) VALUES (?, ?, ?, ?, ?, ?)", (client_id, client_id * 45, ["Nouveau lecteur", "Lecteur regulier", "Client premium", "Institution", "Etudiant"][client_id % 5], 35 + client_id * 4, today_iso(), now_iso()))
        for i in range(1, 16):
            conn.execute("INSERT INTO avis_clients (produit_id, client_id, note, commentaire, statut, created_at) VALUES (?, ?, ?, ?, ?, ?)", (((i - 1) % 24) + 1, ((i - 1) % 15) + 1, 3 + i % 3, "Avis mesure et utile sur la qualite editoriale de cette publication.", ["En attente", "Publie", "Rejete"][i % 3], now_iso()))
        for i in range(1, 6):
            conn.execute("INSERT INTO synchronisations (logiciel, produits_synchronises, statut, message, created_at) VALUES (?, ?, 'Reussie', ?, ?)", (["Mallarme POS", "Librisoft", "Tite-Live", "Medialog", "Mallarme POS"][i-1], 18 + i, "Passerelle interne simulee operationnelle.", now_iso()))


def demo_revues():
    base = [
        ("Horizons Economiques", "Business & Finance", "Analyses macroeconomiques, marches africains et decisions publiques pour lecteurs exigeants.", "Redaction Economie Mallarme", "Mallarme Editions", 12, 120, 9.6, 1, 20, "https://images.unsplash.com/photo-1520607162513-77705c0f0d4a?auto=format&fit=crop&w=900&q=80"),
        ("Culture & Civilisations", "Culture & Societe", "Patrimoine, lettres, idees contemporaines et grands entretiens avec des voix culturelles majeures.", "Claire Mbuyi", "Atelier Mallarme", 9, 90, 0, 0, 0, "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&w=900&q=80"),
        ("Tech Afrique Magazine", "Technologie", "Innovation, intelligence artificielle, cybersecurite et transformation digitale du continent.", "Equipe Tech Afrique", "Digital Press Kinshasa", 11, 110, 8.8, 1, 20, "https://images.unsplash.com/photo-1519389950473-47ba0277781c?auto=format&fit=crop&w=900&q=80"),
        ("Sante Globale", "Sante", "Prevention, bien-etre, politiques sanitaires et dossiers pratiques pour familles et professionnels.", "Dr Nadia Ilunga", "Care Editions", 8, 80, 0, 0, 0, "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?auto=format&fit=crop&w=900&q=80"),
        ("Sciences Aujourd'hui", "Sciences", "Recherche, environnement, espace et innovations expliquees avec rigueur et clarte.", "Collectif Sciences", "Laboratoire Editorial", 10, 100, 8, 1, 20, "https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=900&q=80"),
        ("Le Monde des Affaires", "Business & Finance", "Leadership, strategie, commerce international et portraits d'entreprises performantes.", "Patrick Kanza", "Business Review House", 13, 130, 0, 0, 0, "https://images.unsplash.com/photo-1556761175-b413da4baf72?auto=format&fit=crop&w=900&q=80"),
        ("Design & Architecture", "Art & Design", "Espaces, objets, architectures africaines et tendances internationales du design.", "Elise Mutombo", "Formes Contemporaines", 14, 140, 11.2, 1, 20, "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=900&q=80"),
        ("Education Nouvelle", "Education", "Pedagogie, universites, competences et transformation des pratiques d'apprentissage.", "Prof. Aime Kabongo", "Campus Afrique", 7, 70, 5.6, 1, 20, "https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=900&q=80"),
        ("Politique Internationale", "Actualite internationale", "Relations internationales, diplomatie, securite et lecture geopolitique des crises.", "Bureau International Mallarme", "Agora Monde", 12.5, 125, 0, 0, 0, "https://images.unsplash.com/photo-1504711434969-e33886168f5c?auto=format&fit=crop&w=900&q=80"),
        ("Revue Entrepreneuriale", "Entrepreneuriat", "Startups, PME, financement, innovation et retours d'experience de fondateurs.", "Mireille Kone", "Founders Editions", 9.5, 95, 7.6, 1, 20, "https://images.unsplash.com/photo-1551836022-d5d88e9218df?auto=format&fit=crop&w=900&q=80"),
        ("Patrimoine & Memoire", "Culture & Societe", "Archives, patrimoine, memoires urbaines et transmission culturelle en Afrique centrale.", "Nestor Beya", "Memoire Vive", 8.5, 85, 0, 0, 0, "https://images.unsplash.com/photo-1516979187457-637abb4f9353?auto=format&fit=crop&w=900&q=80"),
        ("Innovation Durable", "Sciences", "Transitions ecologiques, energies, villes durables et solutions industrielles responsables.", "Collectif Innovation", "Green Review", 10.5, 105, 8.4, 1, 20, "https://images.unsplash.com/photo-1497435334941-8c899ee9e8e9?auto=format&fit=crop&w=900&q=80"),
        ("Finance Decision", "Business & Finance", "Gestion financiere, investissement, banques et indicateurs utiles aux decideurs.", "Richard Bolenge", "Finance Media", 15, 150, 0, 0, 0, "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=900&q=80"),
        ("Art Contemporain", "Art & Design", "Scenes artistiques, expositions, critiques et conversations avec artistes contemporains.", "Ariane Lusamba", "Galerie Papier", 11.5, 115, 9.2, 1, 20, "https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=900&q=80"),
        ("Leadership Magazine", "Entrepreneuriat", "Management, gouvernance, communication et culture de la performance responsable.", "Sarah Tshibangu", "Executive Press", 12, 120, 0, 0, 0, "https://images.unsplash.com/photo-1552664730-d307ca884978?auto=format&fit=crop&w=900&q=80"),
        ("Afrique Prospective", "Actualite internationale", "Tendances continentales, demographie, economie et politiques publiques de long terme.", "Centre Prospective Mallarme", "Mallarme Editions", 10, 100, 0, 0, 0, "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?auto=format&fit=crop&w=900&q=80"),
        ("Geopolitique Actuelle", "Actualite internationale", "Cartes, rapports et analyses pour comprendre les rapports de force contemporains.", "Lucien Mbemba", "Monde Strategie", 13.5, 135, 10.8, 1, 20, "https://images.unsplash.com/photo-1521295121783-8a321d551ad2?auto=format&fit=crop&w=900&q=80"),
        ("Bien-etre & Societe", "Sante", "Sante mentale, modes de vie, travail et equilibres sociaux dans les metropoles africaines.", "Dr Emmanuelle Kiala", "Societe Sante", 8.8, 88, 0, 0, 0, "https://images.unsplash.com/photo-1490818387583-1baba5e638af?auto=format&fit=crop&w=900&q=80"),
    ]
    rows = []
    for i, item in enumerate(base):
        rows.append((*item, (date.today() - timedelta(days=i * 5)).isoformat(), "Disponible"))
    return rows
