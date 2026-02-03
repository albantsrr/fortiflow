# Infrastructure FortiFlow

## Introduction

FortiFlow est une application desktop de coaching Fortnite qui repose sur une **architecture client-serveur centralisée**. Contrairement à une application purement locale, FortiFlow utilise un **backend cloud unique** déployé sur un serveur VPS (Virtual Private Server) auquel tous les clients se connectent.

Cette documentation clarifie l'architecture, les environnements, et les flux de données du projet.

---

## Vision d'ensemble : Une architecture centralisée

### Le principe de base

Imaginez FortiFlow comme un service Netflix ou Spotify :
- **Le backend** est le "serveur central" qui héberge toutes les données (utilisateurs, routines, statistiques, abonnements).
- **Le frontend** est l'application desktop installée sur les ordinateurs des utilisateurs.
- **Tous les clients** (peu importe qu'ils soient en développement local ou en production) se connectent **au même backend cloud**.

### Pourquoi cette architecture ?

Cette approche présente plusieurs avantages :
1. **Centralisation des données** : Toutes les routines, statistiques et abonnements sont synchronisés sur le serveur.
2. **Partage communautaire** : Les utilisateurs peuvent publier et consulter des routines créées par d'autres.
3. **Gestion des abonnements** : Stripe, système de paiement, nécessite un backend serveur pour valider les webhooks.
4. **Statistiques globales** : Le leaderboard et les classements nécessitent une base de données centralisée.

---

## Architecture technique

### Vue schématique

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENTS (Frontend)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Dev Local    │  │ Desktop Prod │  │ Desktop Prod │      │
│  │ (localhost)  │  │ (Windows)    │  │ (Windows)    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                            ▼                                 │
│                   HTTP Requests                              │
│                            │                                 │
└────────────────────────────┼─────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND (VPS Cloud - 72.61.166.22)             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  FastAPI (Python 3.12)                               │   │
│  │  - Authentification JWT                              │   │
│  │  - Gestion des routines                              │   │
│  │  - Abonnements Stripe                                │   │
│  │  - Statistiques et leaderboard                       │   │
│  └───────────────────┬──────────────────────────────────┘   │
│                      │                                       │
│                      ▼                                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  PostgreSQL (Base de données production)            │   │
│  │  - Tables : users, routines, subscriptions, etc.    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  Conteneurisé avec Docker Compose                           │
│  Nginx reverse proxy pour HTTP                              │
└──────────────────────────────────────────────────────────────┘
```

### Points critiques

🟢 **Deux modes de développement** :
- **Mode Local** (recommandé pour développer) : Backend sur `localhost:3000` avec SQLite, isolation complète
- **Mode Cloud** (pour tests d'intégration) : Backend sur VPS `72.61.166.22` avec PostgreSQL, environnement partagé

🔵 **Bases de données multiples** :
- **SQLite** (`fortiflow.db`) : Développement local et tests (`pytest`)
- **PostgreSQL** (VPS) : Production et staging, base centralisée pour tous les utilisateurs finaux

---

## Composants de l'infrastructure

### 1. Backend (API FastAPI)

**Localisation** : VPS Cloud à l'adresse `72.61.166.22`

**Technologies** :
- **FastAPI** : Framework Python moderne pour créer des APIs REST.
- **SQLAlchemy** : ORM pour interagir avec la base de données.
- **PostgreSQL** : Base de données relationnelle production.
- **SQLite** : Base de données légère pour les tests locaux uniquement.

**Endpoints principaux** :
- `/api/auth/*` : Inscription, connexion, gestion JWT.
- `/api/routines/*` : CRUD des routines d'entraînement.
- `/api/subscriptions/*` : Gestion des abonnements Stripe.
- `/api/statistics/*` : Statistiques utilisateur (heatmap, temps passé).
- `/api/leaderboard/*` : Classements globaux.
- `/api/community/*` : Routines publiques partagées.
- `/health` : Endpoint de santé pour monitoring.
- `/docs` : Documentation Swagger interactive.

**Déploiement** :
- Code synchronisé via **rsync** depuis le dépôt local.
- Conteneurisé avec **Docker Compose** (backend + PostgreSQL + Nginx).
- Migrations de base de données automatiques lors du déploiement.

**Commande de déploiement** :
```bash
cd backend
./scripts/deploy-backend.sh
```

ou utilisez la skill :
```
/backend-deploy
```

---

### 2. Frontend (Application Desktop)

**Technologies** :
- **React 19** : Framework UI moderne.
- **TypeScript** : Typage statique pour JavaScript.
- **Vite** : Bundler ultra-rapide.
- **TailwindCSS** : Framework CSS utilitaire.
- **React Router** : Gestion des routes côté client.
- **Tauri v2** : Framework pour créer des applications desktop cross-platform (Rust + WebView).

**Environnements** :
1. **Développement local** (`npm run dev`) :
   - Frontend tourne sur `http://localhost:5173`.
   - **Option A** : Backend local sur `localhost:3000` (recommandé pour développer).
   - **Option B** : Backend cloud `http://72.61.166.22` (pour tests d'intégration).

2. **Desktop dev** (`npm run tauri:dev`) :
   - Application Tauri en mode développement.
   - Peut se connecter au backend local ou cloud selon `VITE_API_URL`.

3. **Production** (`npm run tauri:build`) :
   - Génère un exécutable Windows (.msi, .exe).
   - Se connecte au backend cloud de production.

**Configuration API** :
Le frontend utilise une variable d'environnement `VITE_API_URL` pour pointer vers le backend :
```typescript
const API_URL = import.meta.env.VITE_API_URL || 'http://72.61.166.22';
```

**Authentification** :
- JWT stocké dans `localStorage` sous la clé `fortiflow_token`.
- Chaque requête API inclut le token dans le header `Authorization: Bearer <token>`.

---

### 3. Base de données

#### SQLite (Développement local - Tests uniquement)

**Usage** : Utilisé **uniquement** pour les tests backend (`pytest`).

**Fichier** : `backend/fortiflow.db` (ignoré par Git).

**Avantage** : Permet de tester les migrations et la logique métier sans toucher à la base production.

#### PostgreSQL (Production)

**Localisation** : VPS Cloud `72.61.166.22` (conteneur Docker `fortiflow_postgres`).

**Configuration** :
```bash
DATABASE_URL=postgresql://fortiflow:PASSWORD@postgres:5432/fortiflow
```

**Tables principales** :
- `users` : Utilisateurs (email, mot de passe hashé, subscription_tier).
- `routines` : Routines d'entraînement (nom, durée, difficulté, tags).
- `routine_steps` : Étapes d'une routine (instructions, durée, code map).
- `subscriptions` : Abonnements Stripe (user_id, stripe_subscription_id, statut).
- `routine_sessions` : Historique des sessions d'entraînement (pour statistiques).
- `tags` : Tags pour catégoriser les routines (Build, Aim, Edit, etc.).
- `routine_ratings` : Notes et commentaires sur les routines.

**Nommage** : Les champs de la base de données sont en **français** (`nom`, `duree`, `code_map`, `tips`), tandis que le frontend utilise l'**anglais**.

---

### 4. Déploiement et Infrastructure

#### VPS (Virtual Private Server)

**Adresse IP** : `72.61.166.22`

**Accès SSH** :
```bash
ssh root@72.61.166.22
```

**Structure des dossiers sur le VPS** :
```
/opt/fortiflow/
├── backend/
│   ├── main.py
│   ├── routers/
│   ├── models.py
│   ├── Dockerfile
│   ├── .env (variables sensibles)
│   └── backups/ (sauvegardes PostgreSQL)
├── docker-compose.yml
└── nginx/
    └── fortiflow.conf
```

#### Docker Compose

Le backend est conteneurisé avec trois services :
1. **fortiflow_backend** : Conteneur FastAPI (Python 3.12).
2. **fortiflow_postgres** : Conteneur PostgreSQL.
3. **fortiflow_nginx** : Reverse proxy Nginx pour exposer l'API sur le port 80.

**Commandes Docker courantes** :
```bash
# Voir les logs du backend
docker logs --tail 100 fortiflow_backend

# Redémarrer le backend
docker-compose restart backend

# Rebuild après changement de code
docker-compose build backend
docker-compose up -d backend
```

#### Workflow de déploiement

1. **Tests locaux** : `cd backend && pytest` (utilise SQLite).
2. **Synchronisation du code** : `rsync` vers le VPS.
3. **Rebuild Docker** : `docker-compose build backend`.
4. **Redémarrage** : `docker-compose up -d backend`.
5. **Migrations** : Exécution automatique des scripts `migrate_*.py`.
6. **Health check** : `curl http://72.61.166.22/health`.
7. **Rollback automatique** si le health check échoue.

---

## Environnements et configurations

### Variables d'environnement

#### Backend (`.env` sur le VPS)

```bash
# Base de données
DATABASE_URL=postgresql://fortiflow:PASSWORD@postgres:5432/fortiflow

# JWT
SECRET_KEY=<généré avec: openssl rand -hex 32>

# Email (SendGrid)
USE_REAL_EMAIL=true
SENDGRID_API_KEY=SG.xxx
FROM_EMAIL=noreply@fortiflow.com

# Frontend URL (pour liens dans emails)
FRONTEND_URL=https://fortiflow.com

# Stripe (paiements)
STRIPE_SECRET_KEY=sk_live_xxx
STRIPE_PUBLISHABLE_KEY=pk_live_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
STRIPE_PRICE_ID=price_xxx
```

#### Frontend (`.env` en local)

```bash
# URL du backend (optionnelle, par défaut 72.61.166.22)
VITE_API_URL=http://72.61.166.22
```

---

## Flux de données typiques

### Exemple 1 : Connexion utilisateur

1. **Utilisateur** : Entre email + mot de passe dans l'app desktop.
2. **Frontend** : Envoie une requête `POST /api/auth/login` au backend cloud.
3. **Backend** : Vérifie les credentials dans PostgreSQL, génère un JWT.
4. **Frontend** : Stocke le JWT dans `localStorage` (`fortiflow_token`).
5. **Toutes les requêtes suivantes** incluent le JWT dans le header `Authorization`.

### Exemple 2 : Création d'une routine

1. **Utilisateur** : Crée une routine dans l'interface (nom, étapes, durée).
2. **Frontend** : Vérifie le tier d'abonnement (Free = 2 routines max).
3. **Frontend** : Envoie `POST /api/routines` avec le JWT.
4. **Backend** : Valide le JWT, vérifie le tier, insère dans PostgreSQL.
5. **Frontend** : Affiche la nouvelle routine.

### Exemple 3 : Abonnement Premium via Stripe

1. **Utilisateur** : Clique sur "S'abonner à Premium".
2. **Frontend** : Redirige vers Stripe Checkout (session créée via `POST /api/subscriptions/create-checkout`).
3. **Stripe** : Traite le paiement, envoie un webhook au backend.
4. **Backend** : Reçoit le webhook, met à jour `subscription_tier` dans PostgreSQL.
5. **Frontend** : Rafraîchit le contexte auth, débloque les fonctionnalités Premium.

---

## Sécurité et bonnes pratiques

### Authentification

- **JWT** : Tokens signés avec `SECRET_KEY` (32 octets aléatoires).
- **Bcrypt** : Mots de passe hashés avant stockage.
- **Expiration** : Tokens JWT expirent après 7 jours (configurable).

### CORS (Cross-Origin Resource Sharing)

Le backend autorise toutes les origines (`allow_origins=["*"]`) car :
- Le backend est sur un VPS privé (pas exposé publiquement).
- Tauri utilise des protocoles custom (`tauri://`).
- En production, Nginx peut restreindre les accès.

### Backups

- **Automatiques** : Lors de chaque déploiement, snapshot PostgreSQL.
- **Manuels** : `ssh root@72.61.166.22 "docker exec fortiflow_postgres pg_dump -U fortiflow fortiflow > backup.sql"`.
- **Stockage** : `/opt/fortiflow/backend/backups/`.

### Secrets

⚠️ **NE JAMAIS COMMITTER** :
- `.env` (contient SECRET_KEY, clés Stripe, etc.).
- `fortiflow.db` (base SQLite locale).
- Backups PostgreSQL (contiennent des données utilisateur).

---

## Comprendre Nginx et CORS

Ces deux concepts sont fondamentaux pour l'infrastructure web de FortiFlow. Ils sont **liés** car Nginx peut gérer les règles CORS. Décortiquons-les.

### Qu'est-ce que CORS ?

**CORS** signifie **Cross-Origin Resource Sharing** (Partage de ressources entre origines différentes).

#### Le problème que CORS résout

Imaginez cette situation :
- Votre frontend tourne sur `http://localhost:5173` (en dev)
- Votre backend tourne sur `http://72.61.166.22` (le VPS)

Ces deux URLs ont des **origines différentes** :
- `localhost:5173` est une origine
- `72.61.166.22` en est une autre

**Par défaut, les navigateurs bloquent les requêtes HTTP entre origines différentes** pour des raisons de sécurité. C'est la **Same-Origin Policy** (Politique de même origine).

#### Pourquoi cette politique existe-t-elle ?

C'est une protection contre les attaques malveillantes. Sans elle :
1. Vous visitez un site malveillant `evil.com`
2. Ce site pourrait envoyer des requêtes à `facebook.com` en votre nom
3. Comme vous êtes connecté à Facebook, le site malveillant pourrait voler vos données

La Same-Origin Policy empêche ça : `evil.com` **ne peut pas** faire de requêtes vers `facebook.com`.

#### Comment CORS lève cette restriction

CORS est un mécanisme qui permet au **backend** d'autoriser explicitement certaines origines à faire des requêtes.

Voici comment ça fonctionne :

```
1. Frontend (localhost:5173) fait une requête vers le backend
   GET http://72.61.166.22/api/routines
   Origin: http://localhost:5173

2. Le backend répond avec des headers CORS spéciaux :
   HTTP/1.1 200 OK
   Access-Control-Allow-Origin: http://localhost:5173
   Access-Control-Allow-Credentials: true

3. Le navigateur voit ces headers et autorise la requête ✓
```

**Sans ces headers CORS**, le navigateur bloquerait la réponse et afficherait une erreur dans la console :
```
❌ CORS policy: No 'Access-Control-Allow-Origin' header is present
```

#### Configuration CORS dans FortiFlow

Dans `backend/main.py`, FastAPI configure CORS comme ceci :

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise TOUTES les origines
    allow_credentials=True,  # Autorise les cookies/JWT
    allow_methods=["*"],  # Autorise tous les verbes HTTP (GET, POST, etc.)
    allow_headers=["*"],  # Autorise tous les headers
)
```

**Pourquoi `allow_origins=["*"]` ?**
- En développement, le frontend peut tourner sur différents ports
- Tauri utilise des protocoles custom (`tauri://localhost`)
- Le backend n'est pas publiquement exposé (Nginx filtre)

⚠️ En production sécurisée, on devrait restreindre à des origines spécifiques :
```python
allow_origins=["https://fortiflow.com", "tauri://localhost"]
```

---

### Qu'est-ce que Nginx ?

**Nginx** (prononcé "engine-x") est un **serveur web** et **reverse proxy** ultra-performant.

#### Rôle 1 : Serveur Web

Un serveur web expose des fichiers (HTML, CSS, JS, images) sur Internet. Par exemple :
- Apache sert des pages PHP
- Nginx sert des sites statiques (React build, Next.js, etc.)

Dans FortiFlow, Nginx ne sert **pas** le frontend (c'est Tauri qui le fait), mais il **expose le backend**.

#### Rôle 2 : Reverse Proxy

C'est le rôle principal de Nginx dans FortiFlow.

**Sans Nginx (problème)** :
```
Internet → FastAPI (port 8000)
❌ FastAPI n'est pas conçu pour être exposé directement
❌ Vulnérabilités de sécurité
❌ Pas de cache, pas de compression, pas de SSL/HTTPS
```

**Avec Nginx (solution)** :
```
Internet → Nginx (port 80/443) → FastAPI (port 8000)
✓ Nginx filtre les requêtes malveillantes
✓ Nginx gère le SSL/HTTPS
✓ Nginx peut mettre en cache les réponses
✓ Nginx compresse les données (gzip)
✓ Nginx gère les headers CORS globalement
```

#### Analogie : Le portier d'un nightclub

Imaginez un nightclub :
- **FastAPI** = Le DJ et la piste de danse (le cœur du service)
- **Nginx** = Le portier à l'entrée (vérifie qui peut entrer, filtre les indésirables)

Le portier (Nginx) :
- Laisse entrer les clients autorisés
- Bloque les personnes suspectes (attaques DDoS, requêtes malformées)
- Redirige les clients vers la bonne salle (reverse proxy)
- Gère la file d'attente (load balancing)

#### Configuration Nginx dans FortiFlow

Dans `backend/nginx/fortiflow.conf` (sur le VPS) :

```nginx
server {
    listen 80;
    server_name 72.61.166.22;

    location / {
        # Reverse proxy vers FastAPI
        proxy_pass http://backend:8000;

        # Headers pour le proxy
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # CORS (si FastAPI ne le gère pas)
        add_header Access-Control-Allow-Origin *;
        add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS";
    }
}
```

**Explications ligne par ligne** :
1. `listen 80` : Nginx écoute sur le port 80 (HTTP standard)
2. `proxy_pass http://backend:8000` : Redirige toutes les requêtes vers FastAPI (port 8000)
3. `proxy_set_header Host $host` : Préserve le nom d'hôte original
4. `add_header Access-Control-Allow-Origin *` : Ajoute les headers CORS (si FastAPI ne le fait pas)

---

### Comment Nginx et CORS sont liés

#### Option 1 : CORS géré par FastAPI (FortiFlow actuel)

```
Client → Nginx (port 80) → FastAPI (ajoute headers CORS) → Réponse avec CORS ✓
```

FastAPI ajoute les headers CORS dans le code Python, Nginx les transmet au client.

#### Option 2 : CORS géré par Nginx (alternative)

```
Client → Nginx (ajoute headers CORS) → FastAPI → Réponse avec CORS ✓
```

Nginx peut ajouter les headers CORS **avant** de transmettre au backend. Utile si :
- Plusieurs services backend (FastAPI, Node.js, etc.)
- Politique CORS centralisée au niveau infrastructure

**Avantage de gérer CORS dans Nginx** :
- Configuration centralisée (pas besoin de modifier chaque backend)
- Meilleure performance (Nginx est en C, plus rapide que Python)

**Inconvénient** :
- Moins flexible (CORS dynamique impossible, comme autoriser uniquement les utilisateurs premium)

#### Cas réel dans FortiFlow

Actuellement, **FastAPI gère CORS** (`allow_origins=["*"]`), et **Nginx transmet simplement les headers**.

Si demain vous vouliez restreindre CORS à `https://fortiflow.com` uniquement, vous pourriez :
1. **Soit** changer `allow_origins` dans FastAPI
2. **Soit** configurer Nginx pour filtrer les origines :

```nginx
# Dans fortiflow.conf
if ($http_origin ~* (https://fortiflow\.com|tauri://localhost)) {
    add_header Access-Control-Allow-Origin $http_origin;
}
```

---

### Requête HTTP complète (avec Nginx + CORS)

Voici ce qui se passe **en détail** quand vous cliquez sur "Se connecter" dans FortiFlow :

#### 1. Requête OPTIONS (Preflight)

Avant d'envoyer la vraie requête, le navigateur envoie une **requête preflight** :

```http
OPTIONS /api/auth/login HTTP/1.1
Host: 72.61.166.22
Origin: tauri://localhost
Access-Control-Request-Method: POST
Access-Control-Request-Headers: Content-Type, Authorization
```

**Pourquoi ?** Le navigateur demande : "Est-ce que je peux faire un POST avec ces headers ?"

#### 2. Nginx reçoit et transmet à FastAPI

```
Navigateur → Nginx (port 80) → FastAPI (port 8000)
```

#### 3. FastAPI répond à la preflight

```http
HTTP/1.1 204 No Content
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, Authorization
```

FastAPI dit : "Oui, tu peux faire un POST avec ces headers".

#### 4. Requête réelle (POST)

```http
POST /api/auth/login HTTP/1.1
Host: 72.61.166.22
Origin: tauri://localhost
Content-Type: application/json

{"email": "user@example.com", "password": "secret"}
```

#### 5. FastAPI traite et répond

```http
HTTP/1.1 200 OK
Access-Control-Allow-Origin: *
Content-Type: application/json

{"access_token": "eyJhbGciOiJIUzI1...", "user": {...}}
```

#### 6. Nginx transmet la réponse au client

```
FastAPI → Nginx → Navigateur ✓
```

Le navigateur voit `Access-Control-Allow-Origin: *` et accepte la réponse.

---

### Résumé visuel

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT (Tauri/Browser)                    │
│  Origin: tauri://localhost ou http://localhost:5173         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP Request
                       │ Origin: tauri://localhost
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   NGINX (Reverse Proxy)                      │
│  Port 80 (public)                                           │
│  - Filtre les requêtes malveillantes                        │
│  - Peut ajouter headers CORS (optionnel)                    │
│  - Gère SSL/HTTPS                                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ proxy_pass http://backend:8000
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              FASTAPI BACKEND (Python 3.12)                   │
│  Port 8000 (interne Docker)                                 │
│  - CORSMiddleware ajoute headers :                          │
│    Access-Control-Allow-Origin: *                           │
│    Access-Control-Allow-Credentials: true                   │
│  - Traite la requête (JWT, DB, logique métier)              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Response + CORS headers
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                         CLIENT                               │
│  Navigateur voit Access-Control-Allow-Origin: *             │
│  ✓ Requête autorisée, données affichées                     │
└─────────────────────────────────────────────────────────────┘
```

---

### Cas d'erreurs fréquents

#### Erreur 1 : CORS bloqué

**Symptôme** :
```
❌ Access to fetch at 'http://72.61.166.22/api/routines' from origin 'http://localhost:5173'
   has been blocked by CORS policy
```

**Causes possibles** :
1. FastAPI `CORSMiddleware` pas configuré
2. Nginx ajoute des headers CORS conflictuels
3. Backend crash avant de répondre (pas de headers CORS envoyés)

**Solution** :
- Vérifier `backend/main.py` : `allow_origins=["*"]`
- Tester directement le backend sans Nginx : `curl http://72.61.166.22:8000/health`

#### Erreur 2 : Nginx ne répond pas

**Symptôme** :
```
❌ Failed to fetch
❌ ERR_CONNECTION_REFUSED
```

**Causes possibles** :
1. Nginx pas démarré : `docker ps` (vérifier `fortiflow_nginx`)
2. Firewall VPS bloque le port 80
3. Backend crash (Nginx ne peut pas proxy_pass)

**Solution** :
```bash
ssh root@72.61.166.22
docker ps  # Vérifier que fortiflow_nginx est "Up"
docker logs fortiflow_nginx  # Voir les logs d'erreur
docker-compose restart nginx  # Redémarrer
```

#### Erreur 3 : 502 Bad Gateway

**Symptôme** :
```
❌ 502 Bad Gateway
```

**Signification** : Nginx fonctionne, mais ne peut pas joindre FastAPI.

**Causes possibles** :
1. Backend crash : `docker logs fortiflow_backend`
2. Backend pas démarré : `docker-compose up -d backend`
3. Mauvaise config `proxy_pass` dans `fortiflow.conf`

**Solution** :
```bash
# Vérifier que le backend répond
docker exec fortiflow_backend curl http://localhost:8000/health

# Redémarrer le backend
docker-compose restart backend
```

---

### Pour aller plus loin

#### Activer HTTPS avec Nginx (production)

Actuellement, FortiFlow utilise HTTP (port 80). Pour sécuriser avec HTTPS :

1. Obtenir un certificat SSL (Let's Encrypt gratuit)
2. Modifier `fortiflow.conf` :

```nginx
server {
    listen 443 ssl;
    server_name fortiflow.com;

    ssl_certificate /etc/letsencrypt/live/fortiflow.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/fortiflow.com/privkey.pem;

    location / {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Rediriger HTTP vers HTTPS
server {
    listen 80;
    server_name fortiflow.com;
    return 301 https://$server_name$request_uri;
}
```

#### Load Balancing avec Nginx

Si demain FortiFlow a beaucoup d'utilisateurs, Nginx peut répartir les requêtes entre plusieurs backends :

```nginx
upstream backend_cluster {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

server {
    location / {
        proxy_pass http://backend_cluster;
    }
}
```

Nginx enverra automatiquement les requêtes vers le backend le moins chargé.

---

## Migrations de base de données

### Principe

Lorsque vous ajoutez une colonne ou modifiez la structure de la base, vous devez créer un **script de migration** dans `backend/scripts/migrate_*.py`.

### Compatibilité SQLite / PostgreSQL

FortiFlow supporte les deux types de bases :
- **SQLite** : Développement et tests locaux.
- **PostgreSQL** : Production cloud.

Les scripts de migration doivent être **idempotents** (peuvent être exécutés plusieurs fois sans erreur) et **compatibles avec les deux syntaxes**.

### Exemple de migration

```python
# backend/scripts/migrate_add_avatar.py
from sqlalchemy import text
from database import engine

def migrate():
    with engine.connect() as conn:
        # Check if column exists
        result = conn.execute(text("PRAGMA table_info(users)"))  # SQLite
        columns = [row[1] for row in result]

        if 'avatar' not in columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN avatar TEXT"))
            conn.commit()
            print("✓ Added avatar column")
        else:
            print("✓ Avatar column already exists")

if __name__ == "__main__":
    migrate()
```

### Exécution

**En local** :
```bash
cd backend
python scripts/migrate_add_avatar.py
```

**Sur le VPS** (automatique lors du déploiement) :
```bash
docker exec fortiflow_backend python scripts/migrate_add_avatar.py
```

---

## Monitoring et debugging

### Health check

**Endpoint** : `http://72.61.166.22/health`

**Réponse attendue** :
```json
{"status": "healthy"}
```

### Logs Docker

```bash
# Logs en temps réel
ssh root@72.61.166.22 "docker logs -f fortiflow_backend"

# 100 dernières lignes
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend"

# Recherche d'erreurs
ssh root@72.61.166.22 "docker logs --tail 500 fortiflow_backend | grep -i error"
```

### Statut des conteneurs

```bash
ssh root@72.61.166.22 "docker ps"
```

Tous les conteneurs doivent être "Up" :
- `fortiflow_backend`
- `fortiflow_postgres`
- `fortiflow_nginx`

### Documentation interactive (Swagger)

**URL** : `http://72.61.166.22/docs`

Interface Swagger pour tester les endpoints directement.

---

## Cas d'usage fréquents

### Je veux tester une nouvelle fonctionnalité en local

**Option 1 : Avec backend local (recommandé)** :
1. Lancer le backend : `cd backend && uvicorn main:app --reload --host 127.0.0.1 --port 3000`
2. Lancer le frontend : `cd frontend && npm run dev`
3. Le frontend se connecte automatiquement à `localhost:3000` (ou configurer `VITE_API_URL`)
4. Modifier le code, les changements se rechargent automatiquement

**Option 2 : Avec backend cloud** :
1. Configurer `VITE_API_URL=http://72.61.166.22` dans `.env.development`
2. Lancer le frontend : `cd frontend && npm run dev`
3. **Attention** : Modifications backend nécessitent un déploiement (`/backend-deploy`)

### Je veux déployer une mise à jour backend

```bash
cd backend
pytest  # Vérifier que les tests passent
/backend-deploy  # Déployer sur le VPS
```

### Je veux rollback un déploiement

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend/backups
ls -lh  # Lister les backups
# Restaurer un backup
docker exec -i fortiflow_postgres psql -U fortiflow fortiflow < backup_20240115_143022.sql
docker-compose restart backend
```

### Je veux créer une release desktop

```bash
cd frontend
npm run tauri:build
# Génère des installeurs dans src-tauri/target/release/bundle/
```

ou utilisez la skill :
```
/tauri-release
```

---

## À retenir

1. **Deux modes backend** : Local (`localhost:3000` + SQLite) pour développer, Cloud (VPS + PostgreSQL) pour la production.
2. **Développement isolé** : Chaque développeur peut lancer son backend local sans impacter les autres.
3. **Bases de données multiples** : SQLite (dev/tests), PostgreSQL (prod/staging).
4. **Déploiement Docker** : Backend de production conteneurisé avec Docker Compose sur VPS.
5. **Migrations automatiques** : Scripts `migrate_*.py` exécutés lors du déploiement.
6. **Authentification JWT** : Token stocké dans `localStorage`, expiré après 7 jours.
7. **Abonnements Stripe** : Webhooks nécessitent le backend cloud (testable avec Stripe CLI en local).

---

## Sources

- [CLAUDE.md](../CLAUDE.md) : Documentation principale du projet
- [backend/main.py](../backend/main.py) : Point d'entrée FastAPI
- [backend/database.py](../backend/database.py) : Configuration SQLite/PostgreSQL
- [.claude/skills/backend-deploy/references/deployment-workflow.md](../.claude/skills/backend-deploy/references/deployment-workflow.md) : Workflow de déploiement détaillé
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Tauri Documentation](https://tauri.app/)
