# Sujet 1 : Gestion de restaurant

Application Django de gestion complète pour un restaurant : authentification, menu, clients, administrateurs, ventes et tableau de bord.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py runserver
```

L’application est disponible sur http://127.0.0.1:8000.

Une base SQLite déjà configurée peut être utilisée directement avec `db.sqlite3`. Sans base existante, les migrations créent la structure nécessaire.

## Comptes de démonstration

Après l’exécution de `python3 manage.py seed_demo` :

- Administrateur : `admin` / `admin1234`
- Client : `client` / `client1234`

Le compte administrateur peut consulter les modules de gestion. Le compte client est redirigé vers le menu après connexion.

## Fonctionnalités

| Exigence | Implémentation |
|---|---|
| Inscription, connexion et déconnexion | `accounts/` |
| Gestion du profil et changement de mot de passe | `/accounts/profile/` et `/accounts/password/` |
| Gestion des plats, catégories et images | `menu/` |
| Gestion des clients et des administrateurs | `clients/` |
| Création, consultation, modification et suppression des ventes | `sales/` |
| Calcul du total, statut de vente et historique des lignes | `sales/` |
| Filtrage des ventes par statut et date | Liste des ventes |
| Tableau de bord | Périodes de 7, 30, 90 jours et 1 an |
| Graphiques | Chart.js inclus localement dans `static/js/` |
| Interface responsive | CSS dans `static/css/` |
| Base de données relationnelle | SQLite par défaut, PostgreSQL optionnel |

## Modules du projet

- `accounts` : utilisateurs, rôles, inscription, connexion, profil et mot de passe.
- `menu` : catégories, plats, disponibilité, archivage et images.
- `clients` : comptes clients et gestion des administrateurs.
- `sales` : ventes, lignes de vente, statuts, prix enregistrés et totaux.
- `dashboard` : statistiques, graphiques, périodes et dernières ventes.

## Tests

Exécuter les tests avec :

```bash
python3 manage.py test
```

La suite contient 26 méthodes de test couvrant les comptes, rôles, menu, ventes, tableau de bord et cas particuliers tels que les bases vides ou les plats archivés.

## Données de démonstration

```bash
python3 manage.py seed_demo
```

Cette commande crée ou récupère les comptes de démonstration, les catégories, les plats et plusieurs ventes aléatoires. Elle ne supprime pas les données existantes.

## PostgreSQL optionnel

SQLite est utilisé par défaut. Pour utiliser PostgreSQL, définir les variables suivantes :

```bash
DB_NAME
DB_USER
DB_PASSWORD
DB_HOST
DB_PORT
```

La configuration correspondante se trouve dans `config/settings.py`.

## Architecture

- Service métier des ventes : `sales/services.py`
- Requêtes statistiques : `dashboard/repositories.py`
- Contrôle des accès : `accounts/mixins.py`

## Remise

Fichiers à conserver dans l’archive :

- code source Django
- `db.sqlite3`
- `membres.txt`
- fichiers `static/` et `media/`

Nom suggéré : `Projet_Python_UTS_INFO_Groupe_01_2026-2027.zip`.
