# Sujet 1 : Gestion de restaurant (Django) — version de référence complète

> Cette version est une **référence pour comparer et apprendre**. Elle a été générée avec une IA :
> elle ne doit pas être rendue telle quelle (le sujet rejette tout code généré à plus de 50 % par une IA).

## Lancer le projet
```bash
python3 -m venv venv
source venv/bin/activate            # Windows : venv\Scripts\activate
pip install -r requirements.txt
python3 manage.py migrate            # inutile si db.sqlite3 est déjà fourni
python3 manage.py runserver
```
Ouvrir http://127.0.0.1:8000 — comptes de démonstration :
- administrateur : `admin` / `admin1234`
- client : `client` / `client1234`

Autres commandes : `python3 manage.py seed_demo` (recharge des données de test), `python3 manage.py test` (9 tests).

## Correspondance avec le sujet
| Exigence | Où |
|---|---|
| Inscription / connexion / déconnexion | `accounts/` |
| Gestion de son profil (+ mot de passe) | `accounts/` (`/accounts/profile/`, `/accounts/password/`) |
| Gestion du menu (plats, catégories, images) | `menu/` |
| Gestion des clients et des administrateurs | `clients/` |
| Gestion des ventes (lignes, total, filtres par statut et dates) | `sales/` |
| Base de données relationnelle | SQLite (`db.sqlite3`), PostgreSQL via variables `DB_NAME`, `DB_USER`… (`config/settings.py`) |
| Tableau de bord avec graphiques (période 7 j / 30 j / 90 j / 1 an) | `dashboard/` (Chart.js fourni en local, fonctionne sans Internet) |
| « Gestion » = ajouter, modifier, supprimer, afficher, rechercher | disponible dans chaque module |
| Design responsive PC / tablette / smartphone | `static/css/style.css` (vérifié en largeur 390 px et 1280 px) |
| Bonus design patterns | Service Layer (`sales/services.py`), Repository (`dashboard/repositories.py`), Mixin (`accounts/mixins.py`) |

## Rôles
- **Administrateur** : tous les modules et le tableau de bord.
- **Client** (inscription) : consultation du menu et gestion de son profil.

## Remise
Archive `Projet_Python_UTS_INFO_Groupe_Numéro_2026-2027.zip` : code + `db.sqlite3` + `membres.txt`.
Mail : objet `Projet_Python_Django_UTS_2026`, à gkoala25@gmail.com avant le 29/11/2026 à 11h59.
