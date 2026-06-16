# Documentation utilisateur - COFINANCE CI

## Introduction

COFINANCE CI est une plateforme de microfinance et d'assurance mobile. Elle permet aux clients de faire des demandes de credit en ligne, souscrire a des assurances, suivre leurs remboursements et communiquer avec les agents.

## Connexion

1. Ouvrez votre navigateur
2. Allez a l'adresse : http://127.0.0.1:8001/login/
3. Saisissez vos identifiants

### Identifiants par defaut

| Role | Identifiant | Mot de passe |
|------|-------------|--------------|
| Client | fatou.kone | password123 |
| Agent | agent.cofinci | password123 |
| Admin | admin | admin123 |

## Espace Client

### Tableau de bord

Le tableau de bord affiche :
- Le montant de votre credit en cours
- La prochaine echeance
- Le reste a payer
- Les dernieres transactions
- Vos assurances actives

### Demander un credit

1. Cliquez sur "Demande de credit" dans le menu
2. Remplissez le formulaire
3. Cliquez sur "Soumettre"

Le systeme calcule automatiquement votre score d'eligibilite.

### Mes assurances

1. Cliquez sur "Mes assurances"
2. Parcourez les produits disponibles
3. Cliquez sur "Souscrire"
4. Confirmez

## Espace Agent

### Tableau de bord

Le tableau de bord affiche les indicateurs cles :
- Demandes en attente
- Echeances impayees
- Taux de recouvrement
- Messages non lus

### Gerer les demandes

1. Allez dans "Demandes"
2. Filtrez par statut ou par client
3. Cliquez sur "Analyser", "Approuver" ou "Rejeter"

### Enregistrer un paiement

1. Allez dans "Remboursements"
2. Trouvez l'echeance
3. Cliquez sur "Encaisser"
4. Remplissez les informations

### Chat support

1. Allez dans "Messages"
2. Cliquez sur une conversation
3. Repondez en temps reel

## Espace Administrateur

Accedez a l'administration Django via /admin/ pour gerer :
- Les utilisateurs
- Les produits d'assurance
- Les demandes de credit
- Les paiements

## Notifications

Types de notifications :
- Credit approuve / rejete
- Paiement enregistre
- Nouvelle demande (agent)
- Nouveau message
- Expiration assurance
- Echeance imminente

## Export de donnees (agent)

1. Allez dans "Demandes"
2. Cliquez sur "Exporter Excel"

## Support

En cas de probleme :
- Utilisez le chat support
- Contactez votre agent
- Email : support@cofinci.ci

---

**Documentation version 1.0 - Juin 2026**