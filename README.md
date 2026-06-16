# COFINANCE CI — Plateforme de Microfinance et Assurance Mobile

**Construire l'Avenir Ensemble**  
Société de Microfinance et d'Assurance Mobile — Abidjan, Côte d'Ivoire

---

## Table des matières

1. [Présentation du projet](#1-présentation-du-projet)
2. [Contexte et problématique](#2-contexte-et-problématique)
3. [Objectifs stratégiques](#3-objectifs-stratégiques)
4. [Fonctionnalités](#4-fonctionnalités)
5. [Architecture technique](#5-architecture-technique)
6. [Installation](#6-installation)
7. [Configuration](#7-configuration)
8. [Comptes de démonstration](#8-comptes-de-démonstration)
9. [Documentation API](#9-documentation-api)
10. [WebSocket — Temps réel](#10-websocket--temps-réel)
11. [Structure du projet](#11-structure-du-projet)
12. [Conformité technique](#12-conformité-technique)
13. [Livrables](#13-livrables)
14. [Équipe et contact](#14-équipe-et-contact)

---

## 1. Présentation du projet

COFINANCE CI est une société ivoirienne de microfinance et d'assurance mobile fondée en 2019, dont le siège social est établi à Abidjan-Plateau. Agréée par la Banque Centrale des États de l'Afrique de l'Ouest (BCEAO), la société opère dans cinq régions de Côte d'Ivoire et compte plus de 18 000 clients actifs, dont une majorité de micro-entrepreneurs, de femmes commerçantes et d'agriculteurs en zone péri-urbaine.

Cette plateforme est une solution digitale intégrée de gestion de microcrédits, de souscription à des produits d'assurance mobile et de support client en temps réel. Elle vise à digitaliser l'ensemble de la chaîne de valeur des activités de COFINANCE CI en substituant les processus manuels par une solution unifiée et automatisée.

### Public cible

| Acteur | Description |
|--------|-------------|
| Clients | Micro-entrepreneurs, femmes commerçantes, agriculteurs en zone péri-urbaine |
| Agents | Agents de terrain chargés du traitement des demandes et du suivi des remboursements |
| Administrateurs | Direction de COFINANCE CI pour la supervision et le pilotage stratégique |

---

## 2. Contexte et problématique

Avant la mise en place de cette solution, COFINANCE CI faisait face aux dysfonctionnements opérationnels suivants :

| Problème identifié | Impact opérationnel |
|--------------------|---------------------|
| Traitement manuel des dossiers | Délais de 5 à 10 jours ouvrés, erreurs de saisie fréquentes, absence de suivi en temps réel |
| Manque de visibilité sur le profil client | Risque de sur-endettement, impossibilité de consulter l'historique de remboursement |
| Gestion fragmentée des assurances | Fort taux de non-renouvellement, aucune notification d'expiration envoyée |
| Absence de canal de support structuré | 150 sollicitations par semaine sans traçabilité, frustration et perte de confiance |
| Pilotage limité de l'activité | Aucun tableau de bord consolidé, indicateurs indisponibles en temps réel |

### Impacts mesurés (avant la plateforme)

| Indicateur | Valeur constatée |
|------------|-----------------|
| Délai moyen de traitement des dossiers | Supérieur à 7 jours (contre 24 à 48h chez les concurrents) |
| Taux d'abandon des demandes | 23 % |
| Coût opérationnel par dossier | 4 200 FCFA (non viable à l'échelle) |

---

## 3. Objectifs stratégiques

La plateforme répond à trois objectifs mesurables définis par la Direction Générale de COFINANCE CI :

| Objectif | Cible visée | Indicateur de mesure |
|----------|-------------|----------------------|
| Rapidité | Réduire le délai de traitement des demandes | De 7 jours à moins de 48 heures |
| Satisfaction client | Améliorer l'expérience et la fidélisation | Net Promoter Score (NPS) cible : 65 points |
| Pilotage | Tableau de bord décisionnel opérationnel | Indicateurs financiers et opérationnels en temps réel |

---

## 4. Fonctionnalités

### Module 01 — Authentification et gestion des profils

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Gestion des rôles | Trois rôles distincts : Client, Agent, Administrateur | `POST /api/auth/register/` |
| Authentification JWT | Connexion sécurisée avec token de rafraîchissement | `POST /api/auth/token/` |
| Consultation du profil | Lecture et mise à jour des informations personnelles | `GET /PUT /api/auth/profile/` |
| Changement de mot de passe | Modification sécurisée avec validation | `POST /api/auth/change-password/` |

### Module 02 — Gestion des microcrédits

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Dépôt de demande en ligne | Formulaire avec pièces justificatives jointes | `POST /api/credits/demandes/` |
| Workflow en 4 étapes | Soumise → En analyse → Approuvée → Décaissée | `POST /api/credits/demandes/{id}/statut/` |
| Score d'éligibilité automatique | Calcul sur 100 points intégré à la demande | Intégré à la soumission |
| Génération de l'échéancier | Création automatique des échéances à l'approbation | Intégré à l'approbation |

### Module 03 — Suivi des remboursements

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Enregistrement de paiement | Saisi par l'agent de terrain | `POST /api/credits/echeances/{id}/paiement/` |
| Historique du client | Consultation de l'ensemble des remboursements | `GET /api/credits/echeances/` |
| Calcul automatique des pénalités | 2 % par jour, plafonnées à 50 % | Automatique |
| Alertes d'échéance | Notifications à J-3 et J+1 | Notifications in-app |

### Module 04 — Produits d'assurance mobile

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Catalogue de produits | Liste des formules disponibles | `GET /api/assurances/produits/` |
| Souscription en ligne | Depuis l'espace personnel du client | `POST /api/assurances/souscriptions/` |
| Gestion des dates de validité | Suivi des dates d'expiration | `GET /api/assurances/souscriptions/` |
| Notification d'expiration | Alerte automatique 15 jours avant le terme | Automatique |

### Module 05 — Tableau de bord administrateur

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Indicateurs clés | Demandes par statut, taux de recouvrement | `GET /api/dashboard/admin/` |
| Filtres avancés | Par période, agent et région | `GET /api/dashboard/admin/?date_debut=...` |
| Performance des agents | Score et nombre de dossiers traités | `GET /api/dashboard/agent/stats/` |
| Exports Excel | Extraction des demandes et remboursements | `GET /export/demandes/`, `GET /export/remboursements/` |

### Module 06 — Notifications internes

| Fonctionnalité | Description | Endpoint API |
|----------------|-------------|--------------|
| Alertes in-app | Changement de statut, paiement enregistré, souscription confirmée | `GET /api/notifications/` |
| Marquage lu/non-lu | Gestion individuelle des notifications | `POST /api/notifications/{id}/read/` |
| Push en temps réel | Notifications via WebSocket | `ws://.../ws/notifications/` |

### Module 07 — Chat de support client en temps réel

Ce module constitue l'innovation majeure de la plateforme. Il répond directement au problème du support téléphonique non structuré identifié dans la problématique et représente un avantage concurrentiel fort face aux autres acteurs de la microfinance en Côte d'Ivoire.

| Fonctionnalité | Description | Endpoint / WebSocket |
|----------------|-------------|----------------------|
| Initiation de conversation | Depuis l'espace personnel du client | `POST /api/chat/conversations/` |
| Échange en temps réel | WebSocket bidirectionnel | `ws://.../ws/chat/{id}/` |
| Interface agent | Notifications et gestion des conversations | `GET /api/chat/conversations/` |
| Historique complet | Persistance des échanges en base de données | `GET /api/chat/conversations/{id}/messages/` |
| Indicateur de présence | Statut agent (en ligne / hors ligne) | Intégré WebSocket |
| Indicateur de frappe | Affichage « en train d'écrire... » | Intégré WebSocket |

---

## 5. Architecture technique

### Stack technologique

| Catégorie | Technologies | Version |
|-----------|--------------|---------|
| Backend | Django, Django REST Framework | 5.0 / 3.15 |
| Langage | Python | 3.11+ |
| Base de données | SQLite (développement), PostgreSQL (production) | — |
| Documentation API | drf-spectacular (Swagger + Redoc) | 0.27 |
| WebSocket | Django Channels, Channels Redis | 4.0 |
| Authentification | SimpleJWT | 5.3 |
| Frontend | HTML5, JavaScript | — |
| Exports | openpyxl | 3.1 |
| Gestion d'environnement | python-dotenv | 1.0 |

### Vue d'ensemble de l'architecture

```
Clients (navigateur web)
        |
        v
  [Interface HTML/JS]
        |
        v
  [API REST — Django REST Framework]
        |
   _____|_____
  |           |
[Auth JWT]  [WebSocket — Django Channels]
  |           |
  v           v
[Base de données — SQLite / PostgreSQL]
        |
        v
[Documentation — Swagger / Redoc — /api/docs/]
```

---

## 6. Installation

### Prérequis système

- Python 3.11 ou version supérieure
- Git
- pip (gestionnaire de paquets Python)

### Étape 1 — Cloner le dépôt

```bash
git clone https://github.com/micheloulai93-creator/Projet_Final_Python.git
cd Projet_Final_Python
```

### Étape 2 — Créer et activer l'environnement virtuel

Sous Windows :

```bash
python -m venv venv
venv\Scripts\activate
```

Sous Linux / macOS :

```bash
python3 -m venv venv
source venv/bin/activate
```

### Étape 3 — Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 4 — Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
# Django
DEBUG=True
SECRET_KEY=votre_cle_secrete_unique_et_complexe

# Base de données PostgreSQL (production uniquement)
# DATABASE_URL=postgres://user:password@localhost:5432/cofinance_db
```

### Étape 5 — Appliquer les migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Étape 6 — Charger les données de démonstration

```bash
python manage.py loaddata fixtures/demo_data.json
```

### Étape 7 — Initialiser les mots de passe des comptes de test

```bash
python manage.py shell
```

Dans le shell Python :

```python
from accounts.models import User
from django.contrib.auth.hashers import make_password

users_data = {
    'admin': 'admin123',
    'marie.agent': 'agent123',
    'jean.client': 'client123',
    'fatou.client': 'client123',
    'amadou.client': 'client123',
}

for username, password in users_data.items():
    try:
        user = User.objects.get(username=username)
        user.password = make_password(password)
        user.save()
        print(f"[OK] {username} — mis à jour")
    except User.DoesNotExist:
        print(f"[ERREUR] {username} — introuvable")

exit()
```

### Étape 8 — Lancer le serveur de développement

```bash
python manage.py runserver
```

L'application est accessible à l'adresse : `http://127.0.0.1:8000`

---

## 7. Configuration

### Passage en production avec PostgreSQL

Modifier le fichier `.env` comme suit :

```env
DATABASE_URL=postgres://user:password@localhost:5432/cofinance_db
```

### Référence des variables d'environnement

| Variable | Description | Valeur par défaut |
|----------|-------------|-------------------|
| `DEBUG` | Mode debug activé / désactivé | `True` |
| `SECRET_KEY` | Clé secrète Django (obligatoire en production) | — |
| `DATABASE_URL` | URL de connexion à la base de données | SQLite (développement) |
| `ALLOWED_HOSTS` | Liste des hôtes autorisés | `['*']` |

---

## 8. Comptes de démonstration

### Interfaces disponibles

| Interface | URL |
|-----------|-----|
| Documentation API (Swagger) | `http://127.0.0.1:8000/api/docs/` |
| Documentation API (Redoc) | `http://127.0.0.1:8000/api/redoc/` |
| Interface d'administration Django | `http://127.0.0.1:8000/admin/` |
| Dashboard Client | `http://127.0.0.1:8000/dashboard/` |
| Dashboard Agent | `http://127.0.0.1:8000/agent/` |
| Dashboard Administrateur | `http://127.0.0.1:8000/admin-dashboard/` |
| Chat Support | `http://127.0.0.1:8000/chat/` |

### Identifiants de test

| Rôle | Identifiant | Mot de passe | Description |
|------|-------------|--------------|-------------|
| Administrateur | `admin` | `admin123` | Accès complet : Django Admin et tableau de bord admin |
| Agent | `marie.agent` | `agent123` | Traitement des demandes et suivi des remboursements |
| Client 1 | `jean.client` | `client123` | Compte avec crédits actifs et échéances en cours |
| Client 2 | `fatou.client` | `client123` | Demandes en cours d'analyse |
| Client 3 | `amadou.client` | `client123` | Demandes récemment soumises |

---

## 9. Documentation API

L'API est entièrement documentée et accessible via :

- **Swagger UI** : `http://127.0.0.1:8000/api/docs/`
- **Redoc** : `http://127.0.0.1:8000/api/redoc/`

### Authentification

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/auth/register/` | POST | Inscription d'un nouveau client |
| `/api/auth/token/` | POST | Connexion et obtention du token JWT |
| `/api/auth/token/refresh/` | POST | Rafraîchissement du token |
| `/api/auth/token/verify/` | POST | Vérification du token |
| `/api/auth/profile/` | GET | Consultation du profil |
| `/api/auth/profile/` | PUT | Mise à jour du profil |
| `/api/auth/change-password/` | POST | Changement de mot de passe |

### Microcrédits

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/credits/demandes/` | GET | Liste des demandes (filtrée selon le rôle) |
| `/api/credits/demandes/` | POST | Création d'une demande de crédit |
| `/api/credits/demandes/{id}/` | GET | Détail d'une demande |
| `/api/credits/demandes/{id}/statut/` | POST | Mise à jour du statut |
| `/api/credits/echeances/` | GET | Liste des échéances |
| `/api/credits/echeances/{id}/paiement/` | POST | Enregistrement d'un paiement |

### Assurances

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/assurances/produits/` | GET | Catalogue des produits d'assurance |
| `/api/assurances/souscriptions/` | GET | Liste des souscriptions |
| `/api/assurances/souscriptions/` | POST | Souscription à un produit |
| `/api/assurances/souscriptions/{id}/` | GET | Détail d'une souscription |

### Chat

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/chat/conversations/` | GET | Liste des conversations |
| `/api/chat/conversations/` | POST | Ouverture d'une conversation |
| `/api/chat/conversations/{id}/messages/` | GET | Messages d'une conversation |
| `/api/chat/messages/` | POST | Envoi d'un message |
| `/api/chat/unread-count/` | GET | Nombre de messages non lus |

### Tableaux de bord

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/dashboard/client/` | GET | Statistiques du client connecté |
| `/api/dashboard/agent/` | GET | Statistiques de l'agent connecté |
| `/api/dashboard/admin/` | GET | Vue consolidée pour l'administrateur |

---

## 10. WebSocket — Temps réel

### Chat de support

Endpoint de connexion :

```
ws://localhost:8000/ws/chat/{conversation_id}/
```

Authentification : token JWT transmis dans l'URL ou via un cookie de session.

Envoi d'un message :

```json
{
  "message": "Bonjour, j'ai une question sur mon crédit."
}
```

Réception d'un message :

```json
{
  "message": "Bonjour, je vous écoute.",
  "username": "marie.agent",
  "user_role": "agent"
}
```

### Notifications push

Endpoint de connexion :

```
ws://localhost:8000/ws/notifications/
```

Événement reçu :

```json
{
  "type": "new_message",
  "title": "Nouveau message",
  "message": "Jean KONÉ a envoyé un message",
  "lien": "/chat/conversation/5/"
}
```

---

## 11. Structure du projet

```
Projet_Final_Python/
│
├── accounts/                    # Gestion des utilisateurs et authentification
│   ├── models.py                # Modèle utilisateur personnalisé
│   ├── serializers.py           # Sérialiseurs
│   ├── views.py                 # Vues API : register, token, profile
│   └── urls.py                  # Routes du module
│
├── assurances/                  # Produits et souscriptions d'assurance
│   ├── models.py                # ProduitAssurance, Souscription
│   ├── views.py                 # Vues API
│   └── urls.py                  # Routes du module
│
├── chat/                        # Messagerie en temps réel
│   ├── models.py                # Conversation, Message
│   ├── views.py                 # Vues API
│   ├── consumers.py             # WebSocket consumers
│   ├── routing.py               # WebSocket routing
│   └── urls.py                  # Routes HTTP
│
├── credits/                     # Demandes de crédit et échéances
│   ├── models.py                # DemandeMicrocredit, Echeance
│   ├── serializers.py           # Sérialiseurs
│   ├── views.py                 # Vues API et templates
│   └── urls.py                  # Routes du module
│
├── dashboard/                   # Tableaux de bord
│   ├── views.py                 # Client / Agent / Admin
│   └── urls.py                  # Routes du module
│
├── notifications/               # Notifications internes
│   ├── models.py                # Notification
│   ├── views.py                 # Vues API
│   └── urls.py                  # Routes du module
│
├── remboursements/              # Gestion des paiements
│   ├── models.py                # Modèles de paiement
│   ├── views.py                 # Vues API
│   └── urls.py                  # Routes du module
│
├── templates/                   # Templates HTML globaux
│   ├── base.html                # Template de base
│   ├── base_agent.html          # Template agent
│   ├── dashboard_client.html    # Dashboard client
│   ├── dashboard_agent.html     # Dashboard agent
│   └── dashboard_admin.html     # Dashboard admin
│
├── cofinci_platform/            # Configuration principale du projet
│   ├── settings.py              # Paramètres Django
│   ├── urls.py                  # Routes principales
│   ├── asgi.py                  # Configuration ASGI (WebSockets)
│   └── wsgi.py                  # Configuration WSGI standard
│
├── fixtures/                    # Données de démonstration
│   └── demo_data.json
│
├── static/                      # Fichiers statiques (CSS, JS)
├── media/                       # Fichiers uploadés par les utilisateurs
├── doc/                         # Documentation complémentaire
│
├── .env                         # Variables d'environnement (non versionné)
├── .gitignore                   # Fichiers exclus du dépôt
├── manage.py                    # Point d'entrée Django
├── requirements.txt             # Dépendances Python
└── README.md                    # Ce fichier
```

---

## 12. Conformité technique

| Exigence du cahier des charges | Statut | Justification |
|--------------------------------|--------|---------------|
| Python 3.11+ | Conforme | Spécifié dans `requirements.txt` |
| Django 5.x | Conforme | Django 5.0 utilisé |
| Django REST Framework | Conforme | DRF 3.15 installé et opérationnel |
| Documentation Swagger / Redoc | Conforme | Accessible sur `/api/docs/` et `/api/redoc/` |
| Base de données SQLite (développement) | Conforme | Configuration active par défaut |
| Base de données PostgreSQL (production) | Conforme | Configuration disponible via `.env` |
| Versionné sur GitHub | Conforme | Dépôt public disponible |
| Fichier `requirements.txt` | Conforme | À jour avec toutes les dépendances |
| README d'installation | Conforme | Ce document |
| Démonstration du chat en temps réel | Conforme | WebSocket fonctionnel (deux onglets simultanés) |
| Interface HTML du chat | Conforme | Template Django livré |

---

## 13. Livrables

| Livrable | Format | Statut |
|----------|--------|--------|
| Code source complet de la plateforme | Dépôt GitHub public | Livré |
| API documentée (Swagger) | Accessible sur `/api/docs/` | Livré |
| API documentée (Redoc) | Accessible sur `/api/redoc/` | Livré |
| Jeu de données de démonstration | `fixtures/demo_data.json` | Livré |
| README et instructions d'installation | Fichier Markdown dans le dépôt | Livré |
| Démonstration du chat en temps réel | WebSocket fonctionnel | Livré |
| Interface HTML du chat | `templates/chat.html` | Livré |
| Fichier `requirements.txt` | Dépendances à jour | Livré |

---

## 14. Équipe et contact

### Équipe projet

| Rôle | Nom | Contact |
|------|-----|---------|
| Développeur principal | Michel Oulai | GitHub |
| Client | COFINANCE CI | micheloulai93@gmail.com |

### Coordonnées client

- **Email** : micheloulai93@gmail.com
- **Téléphone** : +225 0174466722
- **Adresse** : Moossou Grand-Bassam Côte d'Ivoire

---

*Version 1.0.0 — Juin 2026*  
*COFINANCE CI — Construire l'Avenir Ensemble*