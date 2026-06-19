from utils.helpers import now_iso


class NotificationService:
    def __init__(self, db):
        self.db = db

    def all(self):
        return self.db.fetch_all("SELECT * FROM notifications ORDER BY created_at DESC")

    def create(self, titre, message, type_):
        return self.db.execute(
            "INSERT INTO notifications (titre, message, type, lu, created_at) VALUES (?, ?, ?, 0, ?)",
            (titre, message, type_, now_iso()),
        )

