from utils.validators import positive, required


class RevueModel:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all("SELECT * FROM revues ORDER BY date_publication DESC")

    def promotions(self):
        return self.db.fetch_all("SELECT * FROM revues WHERE en_promotion=1 ORDER BY pourcentage_reduction DESC")

    def create(self, data):
        return self.db.execute(
            """
            INSERT INTO revues (titre, categorie, description, auteur, maison_edition, prix_mensuel, prix_annuel, prix_promo, en_promotion, pourcentage_reduction, image, date_publication, statut)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            self.values(data),
        )

    def update(self, revue_id, data):
        return self.db.execute(
            """
            UPDATE revues SET titre=?, categorie=?, description=?, auteur=?, maison_edition=?, prix_mensuel=?, prix_annuel=?, prix_promo=?, en_promotion=?, pourcentage_reduction=?, image=?, date_publication=?, statut=? WHERE id=?
            """,
            (*self.values(data), revue_id),
        )

    def delete(self, revue_id):
        return self.db.execute("DELETE FROM revues WHERE id=?", (revue_id,))

    def values(self, data):
        return (
            required(data.get("titre"), "Titre"),
            required(data.get("categorie"), "Categorie"),
            data.get("description", ""),
            data.get("auteur", ""),
            data.get("maison_edition", ""),
            positive(data.get("prix_mensuel"), "Prix mensuel"),
            positive(data.get("prix_annuel"), "Prix annuel"),
            float(data.get("prix_promo") or 0),
            int(data.get("en_promotion") or 0),
            int(data.get("pourcentage_reduction") or 0),
            data.get("image", ""),
            data.get("date_publication", ""),
            data.get("statut", "Disponible"),
        )

