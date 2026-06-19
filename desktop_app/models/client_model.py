from utils.helpers import now_iso


class ClientModel:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all("SELECT * FROM clients ORDER BY created_at DESC")

    def create(self, data):
        return self.db.execute(
            "INSERT INTO clients (nom_complet, email, telephone, adresse, ville, pays, statut, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (data["nom_complet"], data.get("email", ""), data.get("telephone", ""), data.get("adresse", ""), data.get("ville", ""), data.get("pays", ""), data.get("statut", "Actif"), now_iso()),
        )

    def update_status(self, client_id, statut):
        return self.db.execute("UPDATE clients SET statut=? WHERE id=?", (statut, client_id))

