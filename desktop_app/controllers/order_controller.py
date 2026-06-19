from models.order_model import OrderModel


class OrderController:
    def __init__(self, db):
        self.model = OrderModel(db)

    def all(self):
        return self.model.all()

    def status(self, order_id, statut):
        return self.model.update_status(order_id, statut)

