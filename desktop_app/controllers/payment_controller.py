from models.payment_model import PaymentModel


class PaymentController:
    def __init__(self, db):
        self.model = PaymentModel(db)

    def all(self):
        return self.model.all()

    def create(self, data):
        return self.model.create(data)

