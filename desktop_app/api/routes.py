from flask import Blueprint, jsonify, request

from database.db_manager import DatabaseManager
from utils.helpers import add_duration, now_iso, number, today_iso

api = Blueprint("api", __name__, url_prefix="/api")
db = DatabaseManager()


def ensure_client(conn, payload):
    email = (payload.get("email") or "").strip().lower()
    existing = conn.execute("SELECT id FROM clients WHERE email=?", (email,)).fetchone() if email else None
    if existing:
        conn.execute("UPDATE clients SET nom_complet=?, telephone=?, adresse=?, ville=?, pays=?, statut='Actif' WHERE id=?", (payload.get("nom", ""), payload.get("telephone", ""), payload.get("adresse", ""), payload.get("ville", ""), payload.get("pays", ""), existing["id"]))
        return existing["id"]
    cursor = conn.execute("INSERT INTO clients (nom_complet, email, telephone, adresse, ville, pays, statut, created_at) VALUES (?, ?, ?, ?, ?, ?, 'Actif', ?)", (payload.get("nom", ""), email, payload.get("telephone", ""), payload.get("adresse", ""), payload.get("ville", ""), payload.get("pays", ""), now_iso()))
    return cursor.lastrowid


def ensure_revue(conn, product):
    existing = conn.execute("SELECT id FROM revues WHERE titre=?", (product.get("titre"),)).fetchone()
    if existing:
        return existing["id"]
    cursor = conn.execute(
        "INSERT INTO revues (titre, categorie, description, auteur, maison_edition, prix_mensuel, prix_annuel, prix_promo, en_promotion, pourcentage_reduction, image, date_publication, statut) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Disponible')",
        (product.get("titre"), product.get("categorie", "Culture & Societe"), product.get("description", ""), product.get("auteur", ""), product.get("editeur", ""), product.get("prix", 0), product.get("prixAnnuel", product.get("prix", 0)), product.get("prixPromo"), int(bool(product.get("enPromotion"))), product.get("pourcentageReduction", 0), product.get("image", ""), product.get("dateParution", today_iso())),
    )
    return cursor.lastrowid


@api.get("/health")
def health():
    return jsonify({"status": "ok", "service": "Mallarme Sync"})


@api.get("/revues")
def revues():
    return jsonify(db.fetch_all("SELECT * FROM revues ORDER BY date_publication DESC"))


@api.get("/revues/<int:revue_id>")
def revue(revue_id):
    value = db.fetch_one("SELECT * FROM revues WHERE id=?", (revue_id,))
    return (jsonify(value), 200) if value else (jsonify({"error": "Revue introuvable"}), 404)


@api.post("/clients")
def client_create():
    with db.connect() as conn:
        client_id = ensure_client(conn, request.get_json(force=True))
        conn.commit()
    return jsonify({"id": client_id}), 201


@api.get("/clients")
def clients():
    return jsonify(db.fetch_all("SELECT * FROM clients ORDER BY id DESC"))


@api.post("/commandes")
def commande_create():
    payload = request.get_json(force=True)
    client = payload.get("client") or {}
    items = payload.get("items") or []
    if not client or not items:
        return jsonify({"error": "Client et articles obligatoires"}), 400
    with db.connect() as conn:
        client_id = ensure_client(conn, client)
        order_number = number("CMD")
        reception = client.get("reception", "Retrait en librairie")
        cursor = conn.execute(
            "INSERT INTO commandes (numero_commande, client_id, montant_total, mode_reception, mode_paiement, statut_paiement, statut_commande, date_commande, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Site web')",
            (order_number, client_id, payload.get("total", 0), reception, payload.get("mode_paiement", "Mobile Money"), payload.get("statut_paiement", "Paye"), "A preparer - Click & Collect" if reception == "Retrait en librairie" else "A expedier", today_iso()),
        )
        order_id = cursor.lastrowid
        for item in items:
            product = item.get("product") or {}
            revue_id = ensure_revue(conn, product)
            quantity = int(item.get("quantite", 1))
            unit_price = float(item.get("prix_unitaire", 0))
            item_type = item.get("type", "Achat")
            conn.execute("INSERT INTO commande_items (commande_id, revue_id, type_abonnement, quantite, prix_unitaire, sous_total) VALUES (?, ?, ?, ?, ?, ?)", (order_id, revue_id, item_type, quantity, unit_price, quantity * unit_price))
            if item_type in {"Mensuel", "Annuel", "Abonnement annuel"}:
                duration = "Annuel" if "annuel" in item_type.lower() else "Mensuel"
                conn.execute("INSERT INTO abonnements (numero_abonnement, client_id, revue_id, date_debut, date_fin, duree, statut, montant, created_at) VALUES (?, ?, ?, ?, ?, ?, 'Actif', ?, ?)", (number("ABN"), client_id, revue_id, today_iso(), add_duration(today_iso(), duration), duration, unit_price * quantity, now_iso()))
        payment_number = number("PAY")
        conn.execute("INSERT INTO paiements (numero_paiement, client_id, commande_id, montant, date_paiement, mode_paiement, statut) VALUES (?, ?, ?, ?, ?, ?, ?)", (payment_number, client_id, order_id, payload.get("total", 0), today_iso(), payload.get("mode_paiement", "Mobile Money"), payload.get("statut_paiement", "Paye")))
        conn.execute("INSERT INTO notifications (titre, message, type, lu, created_at) VALUES ('Nouvel achat du site', ?, 'Commande web', 0, ?)", (f"La commande {order_number} vient du site Mallarme.", now_iso()))
        conn.commit()
    return jsonify({"id": order_id, "numero_commande": order_number, "numero_paiement": payment_number}), 201


@api.get("/commandes")
def commandes():
    return jsonify(db.fetch_all("SELECT o.*, c.nom_complet client FROM commandes o LEFT JOIN clients c ON c.id=o.client_id ORDER BY o.id DESC"))


@api.get("/commandes/<int:order_id>")
def commande(order_id):
    value = db.fetch_one("SELECT o.*, c.nom_complet client FROM commandes o LEFT JOIN clients c ON c.id=o.client_id WHERE o.id=?", (order_id,))
    if not value:
        return jsonify({"error": "Commande introuvable"}), 404
    value["items"] = db.fetch_all("SELECT i.*, r.titre FROM commande_items i JOIN revues r ON r.id=i.revue_id WHERE i.commande_id=?", (order_id,))
    return jsonify(value)


@api.post("/abonnements")
def abonnement_create():
    payload = request.get_json(force=True)
    duration = payload.get("duree", "Mensuel")
    subscription_id = db.execute("INSERT INTO abonnements (numero_abonnement, client_id, revue_id, date_debut, date_fin, duree, statut, montant, created_at) VALUES (?, ?, ?, ?, ?, ?, 'Actif', ?, ?)", (number("ABN"), payload["client_id"], payload["revue_id"], today_iso(), add_duration(today_iso(), duration), duration, payload["montant"], now_iso()))
    return jsonify({"id": subscription_id}), 201


@api.get("/abonnements")
def abonnements():
    return jsonify(db.fetch_all("SELECT * FROM abonnements ORDER BY id DESC"))


@api.post("/paiements")
def paiement_create():
    payload = request.get_json(force=True)
    payment_id = db.execute("INSERT INTO paiements (numero_paiement, client_id, commande_id, abonnement_id, montant, date_paiement, mode_paiement, statut) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (number("PAY"), payload.get("client_id"), payload.get("commande_id"), payload.get("abonnement_id"), payload["montant"], today_iso(), payload.get("mode_paiement", "Mobile Money"), payload.get("statut", "Paye")))
    return jsonify({"id": payment_id}), 201


@api.get("/paiements")
def paiements():
    return jsonify(db.fetch_all("SELECT * FROM paiements ORDER BY id DESC"))


@api.get("/dashboard/stats")
def dashboard_stats():
    return jsonify({
        "revues_disponibles": db.fetch_one("SELECT COUNT(*) total FROM revues WHERE statut='Disponible'")["total"],
        "promotions": db.fetch_one("SELECT COUNT(*) total FROM revues WHERE en_promotion=1")["total"],
        "abonnements_actifs": db.fetch_one("SELECT COUNT(*) total FROM abonnements WHERE statut='Actif'")["total"],
        "achats_site": db.fetch_one("SELECT COUNT(*) total FROM commandes WHERE source='Site web'")["total"],
        "paiements_recus": db.fetch_one("SELECT COUNT(*) total FROM paiements WHERE statut='Paye'")["total"],
        "revenus_mois": db.fetch_one("SELECT COALESCE(SUM(montant),0) total FROM paiements WHERE strftime('%Y-%m',date_paiement)=strftime('%Y-%m','now')")["total"],
    })
