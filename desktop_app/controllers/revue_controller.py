from models.revue_model import RevueModel


class RevueController:
    def __init__(self, db):
        self.model = RevueModel(db)

    def all(self):
        return self.model.all()

    def save(self, data, revue_id=None):
        return self.model.update(revue_id, data) if revue_id else self.model.create(data)

    def delete(self, revue_id):
        return self.model.delete(revue_id)

