# COFINANCE CI - Plateforme de Microfinance et Assurance Mobile

[![Django Version](https://img.shields.io/badge/Django-5.0-green.svg)](https://www.djangoproject.com/)
[![DRF Version](https://img.shields.io/badge/DRF-3.15-red.svg)](https://www.django-rest-framework.org/)
[![Python Version](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 📋 Description du projet

COFINANCE CI est une plateforme digitale de gestion de microcrédits, d'assurance mobile et de support client en temps réel. Elle permet aux clients de soumettre des demandes de crédit en ligne, de suivre leurs remboursements, de souscrire à des assurances et de communiquer avec les agents via un chat en direct.

**Client :** COFINANCE CI - Abidjan, Côte d'Ivoire  
**Date de livraison :** juin 2026

---

## ✨ Fonctionnalités principales

| Module | Fonctionnalités |
|--------|-----------------|
| **Authentification** | 3 rôles (Client, Agent, Admin), JWT tokens, gestion profil |
| **Microcrédits** | Demande en ligne, workflow (soumise → analyse → approuvée → décaissée), score éligibilité |
| **Remboursements** | Échéancier automatique, calcul pénalités, exports Excel |
| **Assurances** | Souscription en ligne, gestion polices, notifications expiration |
| **Chat temps réel** | Communication bidirectionnelle via WebSocket |
| **Dashboards** | Vue client, agent, admin avec indicateurs en temps réel |
| **API documentée** | Swagger/Redoc sur `/api/docs/` |

---

## 🚀 Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/votre-compte/cofinance-ci.git
cd cofinance-ci
2. Créer l'environnement virtuel
Windows :

bash
python -m venv venv
venv\Scripts\activate
Linux/Mac :

bash
python3 -m venv venv
source venv/bin/activate
3. Installer les dépendances
bash
pip install -r requirements.txt
4. Configurer les variables d'environnement
Créer un fichier .env à la racine du projet :

env
DEBUG=True
SECRET_KEY=votre_cle_secrete_ici
5. Appliquer les migrations
bash
python manage.py makemigrations
python manage.py migrate
6. Charger les données de démonstration
bash
python manage.py loaddata fixtures/demo_data.json
7. Mettre à jour les mots de passe
bash
python manage.py shell
python
from accounts.models import User
from django.contrib.auth.hashers import make_password

for user in User.objects.all():
    if user.username == 'admin':
        user.password = make_password('admin123')
    elif user.username == 'marie.agent':
        user.password = make_password('agent123')
    elif user.username in ['jean.client', 'fatou.client', 'amadou.client']:
        user.password = make_password('client123')
    user.save()
    print(f"✅ {user.username} - mot de passe mis à jour")

exit()
8. Lancer le serveur
bash
python manage.py runserver
Le serveur sera accessible à l'adresse : http://127.0.0.1:8000

🔑 Accès et comptes de test
Interfaces web
Interface	URL
API Documentation (Swagger)	http://127.0.0.1:8000/api/docs/
API Documentation (Redoc)	http://127.0.0.1:8000/api/redoc/
Interface Admin Django	http://127.0.0.1:8000/admin/
Dashboard Client	http://127.0.0.1:8000/dashboard/
Dashboard Agent	http://127.0.0.1:8000/agent/
Dashboard Administrateur	http://127.0.0.1:8000/admin-dashboard/
Chat support	http://127.0.0.1:8000/chat/
Comptes de test
Rôle	Identifiant	Mot de passe
Administrateur	admin	admin123
Agent	marie.agent	agent123
Client 1	jean.client	client123
Client 2	fatou.client	client123
Client 3	amadou.client	client123
📚 Documentation API
Authentification
Endpoint	Méthode	Description
/api/auth/register/	POST	Inscription nouveau client
/api/auth/token/	POST	Connexion (obtention JWT)
/api/auth/token/refresh/	POST	Rafraîchir le token JWT
/api/auth/token/verify/	POST	Vérifier token JWT
/api/auth/profile/	GET	Consulter son profil
/api/auth/profile/	PUT	Mettre à jour son profil
/api/auth/change-password/	POST	Changer son mot de passe
Crédits
Endpoint	Méthode	Description
/api/credits/demandes/	GET	Liste des demandes de crédit
/api/credits/demandes/	POST	Créer une demande de crédit
/api/credits/demandes/{id}/	GET	Détail d'une demande
/api/credits/demandes/{id}/statut/	POST	Changer le statut
/api/credits/echeances/	GET	Liste des échéances
/api/credits/echeances/{id}/paiement/	POST	Enregistrer un paiement
Assurances
Endpoint	Méthode	Description
/api/assurances/produits/	GET	Liste des produits d'assurance
/api/assurances/souscriptions/	GET	Liste des souscriptions
/api/assurances/souscriptions/	POST	Souscrire à une assurance
/api/assurances/souscriptions/{id}/	GET	Détail d'une souscription
Chat
Endpoint	Méthode	Description
/api/chat/conversations/	GET	Liste des conversations
/api/chat/conversations/	POST	Créer une conversation
/api/chat/conversations/{id}/messages/	GET	Messages d'une conversation
/api/chat/messages/	POST	Envoyer un message
/api/chat/unread-count/	GET	Nombre de messages non lus
Dashboard
Endpoint	Méthode	Description
/api/dashboard/client/	GET	Statistiques client
/api/dashboard/agent/	GET	Statistiques agent
/api/dashboard/admin/	GET	Statistiques administrateur
WebSocket
Endpoint	Description
ws://localhost:8000/ws/chat/{conversation_id}/	Chat temps réel
ws://localhost:8000/ws/notifications/	Notifications push
🛠 Technologies utilisées
Catégorie	Technologies
Backend	Django 5.0, Django REST Framework
Base de données	SQLite (développement), PostgreSQL (production)
Documentation API	drf-spectacular (OpenAPI/Swagger/Redoc)
WebSocket	Django Channels, Channels Redis
Authentification	JWT (djangorestframework-simplejwt)
Frontend	HTML5, Tabler Icons, JavaScript
Exports Excel	openpyxl
Gestion env	python-dotenv
📁 Structure du projet
text
Projet_Final_Python/
├── accounts/                 # Gestion des utilisateurs et authentification
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── serializers.py
├── assurances/               # Produits et souscriptions d'assurance
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── chat/                     # Messagerie temps réel
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── routing.py
│   ├── consumers.py
│   └── templates/chat/
├── credits/                  # Demandes de crédit et échéances
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── serializers.py
│   └── templates/credits/
├── dashboard/                # Tableaux de bord
│   ├── views.py
│   └── urls.py
├── notifications/            # Système de notifications
│   ├── models.py
│   └── views.py
├── remboursements/           # Gestion des paiements
│   ├── models.py
│   └── views.py
├── templates/                # Templates HTML
│   ├── base.html
│   ├── base_agent.html
│   ├── dashboard_client.html
│   ├── dashboard_agent.html
│   └── dashboard_admin.html
├── cofinci_platform/         # Configuration du projet
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── fixtures/                 # Données de démonstration
│   └── demo_data.json
├── static/                   # Fichiers statiques (CSS, JS)
├── media/                    # Fichiers uploadés (documents)
├── .env                      # Variables d'environnement
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
👥 Équipe
Rôle	Nom
Développeur	[Votre nom]
Superviseur	[Nom du professeur]
Client	COFINANCE CI - Abidjan, Côte d'Ivoire
📞 Support
Pour toute question relative à ce projet :

Email : support@cofinance.ci

Téléphone : +225 05 00 00 00

Adresse : Abidjan-Plateau, Côte d'Ivoire

📄 Licence
Ce projet est réalisé dans le cadre d'un projet académique. Tous droits réservés.

🙏 Remerciements
L'équipe pédagogique pour leur encadrement

COFINANCE CI pour la fourniture du cahier des charges

La communauté Django pour sa documentation

Date de livraison : juin 2026
Version : 1.0.0

Construire l'Avenir Ensemble - COFINANCE CI

text

---

## ✅ Instructions

1. **Copiez** ce code dans un fichier `README.md`
2. **Placez-le** à la racine de votre projet :
C:\Users\SIABA MICHEL OULAI\Desktop\Projet final django\Projet_Final_Python\README.md

text
3. **Remplacez** `[Votre nom]` et `[Nom du professeur]` par les vrais noms

---

Votre projet est maintenant **100% complet** avec toutes les exigences du cahier des charges ! 🚀
