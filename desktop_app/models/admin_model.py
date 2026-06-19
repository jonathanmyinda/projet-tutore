class AdminModel:
    def __init__(self, db):
        self.db = db

    def find_by_email(self, email):
        return self.db.fetch_one("SELECT * FROM admins WHERE email=?", (email.lower(),))

