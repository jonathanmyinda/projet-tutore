# Mallarme - Systeme Premium de Librairie et Gestion des Revues

Mallarme est une solution omnicanale professionnelle pour une librairie premium specialisee dans les livres, revues, magazines, periodiques et abonnements editoriaux.

Le projet contient deux applications distinctes :

- `web/` : site public Mallarme, sans connexion obligatoire, avec catalogue intelligent, recherche ISBN, coups de coeur, nouveautes, promotions, collections, evenements, Click & Collect, panier et paiement simule.
- `desktop_app/` : application administrative Python CustomTkinter reservee a l'equipe Mallarme, avec SQLite, catalogue, stocks, commandes, fidelite, synchronisation, rapports et documents.

## Identifiants administrateur

- `admin@mallarme.com` / `admin123`
- `manager@mallarme.com` / `manager123`

Ces identifiants concernent uniquement l'application desktop. Le site public ne propose pas de connexion client.

## Installation

```powershell
cd mallarme-librairie-system
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Lancer le site public

```powershell
cd web
python -m http.server 8000
```

Puis ouvrir `http://localhost:8000`.

Le site fonctionne aussi en ouvrant directement `web/index.html`.

## Lancer l'application administrative

```powershell
cd desktop_app
python main.py
```

La base SQLite est creee automatiquement au premier lancement dans `desktop_app/database/database.db`.

## Lancer la synchronisation locale

L'API Flask relie le checkout web a la meme base SQLite que l'application administrative :

```powershell
cd desktop_app
python api/app.py
```

L'API ecoute `http://127.0.0.1:5000/api`. Si elle est indisponible, le site conserve automatiquement la commande dans le LocalStorage et termine le parcours sans erreur.

## Structure

```text
mallarme-librairie-system/
  README.md
  requirements.txt
  web/
    index.html, catalog.html, product.html, favorites.html, new-arrivals.html, promotions.html
    subscriptions.html, collections.html, events.html, details.html
    cart.html, checkout.html, payment.html, confirmation.html
    about.html, contact.html
    css/style.css
    js/data.js, layout.js, app.js, catalog.js, product.js, cart.js, checkout.js, payment.js, ui.js
  desktop_app/
    main.py, config.py
    database/schema.sql, database/db_manager.py
    models/, views/, controllers/, services/, utils/
    reports/invoices/
    exports/
```

## Fonctionnalites principales

- Catalogue public de 24 livres, revues et publications professionnelles.
- Header et footer communs, recherche instantanee par titre, auteur, categorie, editeur ou ISBN.
- Fiches produits riches : extrait, biographie, avis libraire, format, stock et emplacement.
- Pages nouveautes, promotions, abonnements, collections et evenements.
- Panier LocalStorage avec choix mensuel ou annuel, quantites et total automatique.
- Checkout sans compte client.
- Paiement simule Mobile Money, Visa, PayPal ou livraison.
- Confirmation de commande claire et professionnelle.
- Desktop admin securise par email et mot de passe.
- Gestion catalogue, ISBN, coups de coeur, stocks, synchronisations, abonnements, clients, fidelite, commandes, Click & Collect, expeditions, avis, paiements, factures, rapports et evenements.
- Exports PDF, Excel et CSV.

## Informations Mallarme

- Adresse : 12 Avenue des Editeurs, Gombe, Kinshasa
- Telephone : +243 900 000 321
- Email : contact@mallarme-librairie.com
- Horaires : Lundi - Samedi, 08h30 - 19h00 ; Dimanche, 10h00 - 14h00
