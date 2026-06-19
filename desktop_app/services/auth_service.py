from controllers.auth_controller import AuthController


class AuthService:
    def __init__(self, db):
        self.controller = AuthController(db)

    def authenticate(self, email, password):
        return self.controller.login(email, password)

