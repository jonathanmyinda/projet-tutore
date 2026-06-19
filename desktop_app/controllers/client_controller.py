from models.client_model import ClientModel


class ClientController:
    def __init__(self, db):
        self.model = ClientModel(db)

    def all(self):
        return self.model.all()

    def create(self, data):
        return self.model.create(data)

    def status(self, client_id, statut):
        return self.model.update_status(client_id, statut)

