# mypoc

Application bancaire personnelle : une API REST en Python (Flask + MySQL) pour gérer des clients et leurs comptes, avec un frontend Angular en cours de construction.

## Statut

| Partie | État |
| --- | --- |
| Backend Python / MySQL | Terminé |
| API REST Flask (CRUD des comptes) | Terminée |
| Frontend Angular (`banque-frontend`) | Projet initialisé, interface à développer |

## Fonctionnalités

- Création de clients (nom, prénom, âge, email, date de naissance) avec validation par expression régulière, sauvegardés dans MySQL et dans un fichier CSV.
- Gestion des comptes bancaires (courant, épargne) : création, consultation, modification du solde, suppression.
- API REST au format JSON.

## Technologies

- Python 3, Flask
- MySQL (`mysql-connector-python`)
- Angular (dossier `banque-frontend`)

## Structure du projet

```
mypoc/
├── app.py                  # API REST Flask
├── createcsv.py            # Script : création de clients (CSV + MySQL)
├── open_account.py         # Script : ouverture d'un compte
├── update_client.py        # Script : modification d'un solde
├── delete_account.py       # Script : suppression d'un compte
├── donnees_utilisateur.csv # Sauvegarde locale des clients
└── banque-frontend/        # Application Angular
```

## Installation et lancement

### Backend

1. Créer une base MySQL `mon_projet` avec les tables `utilisateurs` et `compte`.
2. Renseigner les identifiants MySQL dans la fonction `get_db_connection()` de `app.py`.
3. Installer les dépendances puis lancer le serveur :

```bash
pip install flask mysql-connector-python
python app.py
```

L'API est disponible sur `http://localhost:5000`.

### Frontend

```bash
cd banque-frontend
npm install
ng serve
```

L'application est disponible sur `http://localhost:4200`.

## Routes de l'API

| Méthode | Route | Description |
| --- | --- | --- |
| GET | `/` | Message de bienvenue |
| GET | `/comptes?email=...` | Liste les comptes d'un client |
| POST | `/comptes` | Crée un compte (`email`, `type_compte`, `solde`) |
| PUT | `/comptes` | Modifie le solde (`email`, `type_compte`, `nouveau_solde`) |
| DELETE | `/comptes` | Supprime un compte (`email`, `type_compte`) |
| POST | `/clients` | Crée un client (`nom`, `prenom`, `age`, `email`, `date_naissance` au format JJ/MM/AAAA) |

Les requêtes POST, PUT et DELETE attendent un corps JSON.

## Prochaines étapes

- Ajouter CORS côté Flask pour autoriser les appels depuis Angular.
- Créer le service Angular qui appelle l'API, puis les premières pages (consultation des comptes, formulaires).
- Sortir les identifiants MySQL du code (variables d'environnement).

## Licence

Projet distribué sous licence MIT (voir `LICENSE`).
