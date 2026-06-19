import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def required(value, label):
    value = (value or "").strip()
    if not value:
        raise ValueError(f"{label} est obligatoire.")
    return value


def email(value):
    value = required(value, "Email").lower()
    if not EMAIL_RE.match(value):
        raise ValueError("Email invalide.")
    return value


def positive(value, label="Montant"):
    try:
        amount = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} doit etre numerique.") from exc
    if amount < 0:
        raise ValueError(f"{label} doit etre positif.")
    return amount

