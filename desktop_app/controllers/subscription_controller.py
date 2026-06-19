from models.subscription_model import SubscriptionModel


class SubscriptionController:
    def __init__(self, db):
        self.model = SubscriptionModel(db)

    def all(self):
        return self.model.all()

    def create(self, data):
        return self.model.create(data)

    def status(self, subscription_id, statut):
        return self.model.status(subscription_id, statut)

