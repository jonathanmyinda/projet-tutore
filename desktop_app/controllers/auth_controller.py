from database.db_manager import hash_password
from models.admin_model import AdminModel


class AuthController:
    def __init__(self, db):
        self.admins = AdminModel(db)

    def login(self, email, password):
        admin = self.admins.find_by_email(email)
        if not admin or admin["mot_de_passe"] != hash_password(password):
            raise ValueError("Identifiants administrateur incorrects.")
        admin.pop("mot_de_passe", None)
        return admin

