PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    mot_de_passe TEXT NOT NULL,
    role TEXT DEFAULT 'Administrateur',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom_complet TEXT NOT NULL,
    email TEXT,
    telephone TEXT,
    adresse TEXT,
    ville TEXT,
    pays TEXT,
    statut TEXT DEFAULT 'Actif',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS revues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    categorie TEXT NOT NULL,
    description TEXT,
    auteur TEXT,
    maison_edition TEXT,
    prix_mensuel REAL NOT NULL,
    prix_annuel REAL NOT NULL,
    prix_promo REAL,
    en_promotion INTEGER DEFAULT 0,
    pourcentage_reduction INTEGER DEFAULT 0,
    image TEXT,
    date_publication TEXT,
    statut TEXT DEFAULT 'Disponible'
);

CREATE TABLE IF NOT EXISTS promotions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    revue_id INTEGER NOT NULL,
    titre TEXT NOT NULL,
    reduction INTEGER NOT NULL,
    date_debut TEXT,
    date_fin TEXT,
    statut TEXT DEFAULT 'Active',
    created_at TEXT,
    FOREIGN KEY (revue_id) REFERENCES revues(id)
);

CREATE TABLE IF NOT EXISTS abonnements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_abonnement TEXT UNIQUE NOT NULL,
    client_id INTEGER NOT NULL,
    revue_id INTEGER NOT NULL,
    date_debut TEXT NOT NULL,
    date_fin TEXT NOT NULL,
    duree TEXT NOT NULL,
    statut TEXT DEFAULT 'Actif',
    montant REAL NOT NULL,
    created_at TEXT,
    FOREIGN KEY (client_id) REFERENCES clients(id),
    FOREIGN KEY (revue_id) REFERENCES revues(id)
);

CREATE TABLE IF NOT EXISTS commandes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_commande TEXT UNIQUE NOT NULL,
    client_id INTEGER,
    montant_total REAL NOT NULL,
    mode_reception TEXT DEFAULT 'Retrait en librairie',
    mode_paiement TEXT,
    statut_paiement TEXT DEFAULT 'En attente',
    statut_commande TEXT DEFAULT 'En attente',
    date_commande TEXT,
    source TEXT DEFAULT 'Administration',
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS commande_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    commande_id INTEGER NOT NULL,
    revue_id INTEGER NOT NULL,
    type_abonnement TEXT,
    quantite INTEGER DEFAULT 1,
    prix_unitaire REAL NOT NULL,
    sous_total REAL NOT NULL,
    FOREIGN KEY (commande_id) REFERENCES commandes(id),
    FOREIGN KEY (revue_id) REFERENCES revues(id)
);

CREATE TABLE IF NOT EXISTS paiements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_paiement TEXT UNIQUE NOT NULL,
    client_id INTEGER,
    commande_id INTEGER,
    abonnement_id INTEGER,
    montant REAL NOT NULL,
    date_paiement TEXT NOT NULL,
    mode_paiement TEXT NOT NULL,
    statut TEXT DEFAULT 'Paye',
    FOREIGN KEY (client_id) REFERENCES clients(id),
    FOREIGN KEY (commande_id) REFERENCES commandes(id),
    FOREIGN KEY (abonnement_id) REFERENCES abonnements(id)
);

CREATE TABLE IF NOT EXISTS factures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_facture TEXT UNIQUE NOT NULL,
    commande_id INTEGER,
    client_id INTEGER,
    montant REAL NOT NULL,
    chemin_pdf TEXT,
    statut TEXT DEFAULT 'Generee',
    created_at TEXT,
    FOREIGN KEY (commande_id) REFERENCES commandes(id),
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS evenements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    date_evenement TEXT NOT NULL,
    heure TEXT,
    lieu TEXT,
    description TEXT,
    type TEXT,
    places INTEGER DEFAULT 0,
    statut TEXT DEFAULT 'A venir',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    message TEXT NOT NULL,
    type TEXT,
    lu INTEGER DEFAULT 0,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS parametres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cle TEXT UNIQUE NOT NULL,
    valeur TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL,
    description TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS auteurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL,
    biographie TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS editeurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT UNIQUE NOT NULL,
    pays TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS produits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    auteur_id INTEGER,
    categorie_id INTEGER,
    editeur_id INTEGER,
    isbn TEXT UNIQUE,
    format TEXT,
    type_produit TEXT,
    description TEXT,
    extrait TEXT,
    avis_libraire TEXT,
    prix_ht REAL NOT NULL,
    taux_tva REAL DEFAULT 5.5,
    prix_ttc REAL NOT NULL,
    image TEXT,
    statut TEXT DEFAULT 'Actif',
    created_at TEXT,
    updated_at TEXT,
    FOREIGN KEY (auteur_id) REFERENCES auteurs(id),
    FOREIGN KEY (categorie_id) REFERENCES categories(id),
    FOREIGN KEY (editeur_id) REFERENCES editeurs(id)
);

CREATE TABLE IF NOT EXISTS stocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER UNIQUE NOT NULL,
    quantite INTEGER DEFAULT 0,
    seuil_critique INTEGER DEFAULT 3,
    emplacement TEXT,
    emplacement_reserve TEXT,
    statut TEXT DEFAULT 'En stock',
    updated_at TEXT,
    FOREIGN KEY (produit_id) REFERENCES produits(id)
);

CREATE TABLE IF NOT EXISTS stock_mouvements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL,
    type_mouvement TEXT NOT NULL,
    quantite INTEGER NOT NULL,
    motif TEXT,
    created_at TEXT,
    FOREIGN KEY (produit_id) REFERENCES produits(id)
);

CREATE TABLE IF NOT EXISTS coups_de_coeur (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL,
    libraire TEXT NOT NULL,
    poste TEXT,
    recommandation TEXT NOT NULL,
    statut TEXT DEFAULT 'Publie',
    created_at TEXT,
    FOREIGN KEY (produit_id) REFERENCES produits(id)
);

CREATE TABLE IF NOT EXISTS livraisons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    commande_id INTEGER NOT NULL,
    canal TEXT NOT NULL,
    adresse TEXT,
    suivi TEXT,
    statut TEXT DEFAULT 'A preparer',
    created_at TEXT,
    updated_at TEXT,
    FOREIGN KEY (commande_id) REFERENCES commandes(id)
);

CREATE TABLE IF NOT EXISTS avis_clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produit_id INTEGER NOT NULL,
    client_id INTEGER,
    note INTEGER NOT NULL,
    commentaire TEXT,
    reponse TEXT,
    statut TEXT DEFAULT 'En attente',
    created_at TEXT,
    FOREIGN KEY (produit_id) REFERENCES produits(id),
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS inscriptions_evenements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    evenement_id INTEGER NOT NULL,
    client_id INTEGER,
    nom TEXT,
    email TEXT,
    statut TEXT DEFAULT 'Confirmee',
    created_at TEXT,
    FOREIGN KEY (evenement_id) REFERENCES evenements(id),
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS synchronisations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    logiciel TEXT NOT NULL,
    produits_synchronises INTEGER DEFAULT 0,
    statut TEXT DEFAULT 'Reussie',
    message TEXT,
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS fidelite (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER UNIQUE NOT NULL,
    points INTEGER DEFAULT 0,
    segment TEXT DEFAULT 'Nouveau lecteur',
    panier_moyen REAL DEFAULT 0,
    dernier_achat TEXT,
    updated_at TEXT,
    FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE INDEX IF NOT EXISTS idx_revues_catalog ON revues(categorie, statut, en_promotion);
CREATE INDEX IF NOT EXISTS idx_commandes_status ON commandes(statut_commande, statut_paiement);
CREATE INDEX IF NOT EXISTS idx_paiements_date ON paiements(date_paiement, mode_paiement);
