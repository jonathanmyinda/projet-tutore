from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "database.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"
EXPORTS_DIR = BASE_DIR / "exports"
REPORTS_DIR = BASE_DIR / "reports"
INVOICES_DIR = REPORTS_DIR / "invoices"

APP_NAME = "Mallarme Admin"
CATEGORIES = ["Culture & Societe", "Business & Finance", "Technologie", "Sciences", "Sante", "Art & Design", "Education", "Actualite internationale", "Lifestyle", "Entrepreneuriat"]
PAYMENT_MODES = ["Mobile Money", "Carte Visa", "PayPal", "Especes"]
ORDER_STATUSES = ["En attente", "Confirmee", "Payee", "Annulee", "Livree"]
SUBSCRIPTION_STATUSES = ["Actif", "Expire", "Suspendu", "Resilie"]
