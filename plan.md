# Plan de Sécurisation Infrastructure FortiFlow

**Date**: 2026-02-03
**Priorités**: CORS sécurisé (URGENT) + HTTPS dev (IMPORTANT)
**Statut Production**: Phase de développement (aucun utilisateur actif)
**Domaine**: fortiflow.pro
**Timeline**: Cette semaine

---

## 🎯 Objectif

Corriger les failles de sécurité critiques identifiées dans l'infrastructure FortiFlow :
1. **CORS wildcard** exposant le backend à des attaques CSRF
2. **HTTP en développement** transmettant les JWT en clair
3. **IPs hardcodées** dans le code

---

## 📋 Phase 1: CORS Sécurisé (URGENT - 1-2h)

### Problème Identifié

**Fichier**: `backend/main.py` lignes 62-68
**Issue**: `allow_origins=["*"]` permet à n'importe quel site web de faire des requêtes authentifiées
**Sévérité**: 🔴 CRITIQUE (9/10)

### Solution

Remplacer la configuration CORS par une liste restreinte d'origines autorisées via variable d'environnement.

### Modifications à Effectuer

#### 1. Backend - Configuration CORS

**Fichier**: `backend/main.py`

**Avant** (lignes 59-68):
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins since API is localhost-only
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Après**:
```python
# Configure CORS - Restrict to known origins
import os

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "https://fortiflow.pro,tauri://localhost,http://tauri.localhost"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Restricted to known origins
    allow_credentials=True,  # Enable for future cookie-based auth
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
    expose_headers=["Content-Type", "Authorization"],
)
```

#### 2. Backend - Fichier .env (Production)

**Fichier**: `backend/.env` (sur le VPS)

**Ajouter**:
```bash
# CORS Configuration
# Comma-separated list of allowed origins (no spaces, no trailing slashes)
ALLOWED_ORIGINS=https://fortiflow.pro,tauri://localhost,http://tauri.localhost
```

#### 3. Backend - Fichier .env.example

**Fichier**: `backend/.env.example`

**Ajouter** (après ligne 11 - SECRET_KEY):
```bash
# CORS Configuration (Critical Security Setting)
# Production: Only HTTPS domain and Tauri protocols
# Development: Include localhost for testing
# Format: https://domain.com,tauri://localhost,http://localhost:5173
ALLOWED_ORIGINS=https://fortiflow.pro,tauri://localhost,http://tauri.localhost
```

#### 4. Backend - Docker Compose Dev

**Fichier**: `backend/docker-compose.dev.yml`

**Ajouter** dans la section `environment` du service `backend_dev` (après ligne 43):
```yaml
      ALLOWED_ORIGINS: "http://72.61.166.22:3001,http://localhost:5173,tauri://localhost,http://tauri.localhost"
```

#### 5. Backend - Validation de Configuration

**Fichier**: `backend/config.py`

**Ajouter** (après les imports existants):
```python
import os

# CORS Security Configuration
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "https://fortiflow.pro,tauri://localhost,http://tauri.localhost"
).split(",")

# Environment detection
ENVIRONMENT = os.getenv("ENVIRONMENT", "production")

# Security check: Prevent wildcard CORS in production
if ENVIRONMENT == "production" and "*" in ALLOWED_ORIGINS:
    raise ValueError("❌ SECURITY ERROR: Wildcard CORS not allowed in production")
```

### Tests à Effectuer

```bash
# 1. Test CORS avec origine valide (devrait réussir)
curl -H "Origin: https://fortiflow.pro" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS http://72.61.166.22/api/auth/login

# Attendu: 200 OK avec header Access-Control-Allow-Origin: https://fortiflow.pro

# 2. Test CORS avec origine invalide (devrait échouer)
curl -H "Origin: https://malicious-site.com" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS http://72.61.166.22/api/auth/login

# Attendu: Pas de header CORS ou 403 Forbidden

# 3. Test application Tauri en production
# Lancer l'app desktop, login, vérifier que tout fonctionne

# 4. Test développement frontend
cd frontend && npm run dev
# Login sur localhost:5173, vérifier que les appels API fonctionnent
```

### Déploiement

```bash
# 1. Tests locaux
cd backend
pytest

# 2. Déployer sur VPS
/backend-deploy
# Ou manuellement:
# cd backend && ./scripts/deploy-backend.sh

# 3. Vérifier la santé
curl http://72.61.166.22/health

# 4. Monitorer les logs pendant 5 minutes
ssh root@72.61.166.22 "docker logs -f --tail 100 fortiflow_backend"

# 5. Tester l'application immédiatement
```

### Rollback si Problème

**Si CORS bloque les requêtes légitimes** :

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend

# Ajouter temporairement les origines manquantes
docker exec fortiflow_backend bash -c \
  'echo "ALLOWED_ORIGINS=https://fortiflow.pro,tauri://localhost,http://tauri.localhost,http://localhost:5173" >> .env'

docker-compose restart backend

# Vérifier
curl http://localhost/health
```

**Si échec total** :

```bash
# Restaurer la version précédente
cd /opt/fortiflow/backend
git checkout HEAD -- main.py
docker-compose build backend
docker-compose up -d backend
```

---

## 📋 Phase 2: HTTPS pour le Développement (IMPORTANT - 3-4h)

### Problème Identifié

**Fichier**: `frontend/.env.development` ligne 4
**Issue**: `VITE_API_URL=http://72.61.166.22:3001` transmet les JWT en clair
**Sévérité**: 🟠 ÉLEVÉ (7/10)

### Solution

Configurer un sous-domaine `dev.fortiflow.pro` avec certificat SSL Let's Encrypt pour le backend de développement.

### Prérequis

1. Accès DNS pour ajouter un enregistrement A
2. Port 443 ouvert sur le VPS (devrait déjà être le cas)
3. Certbot installé sur le VPS

### Modifications à Effectuer

#### 1. Configuration DNS

**Action**: Ajouter un enregistrement A dans votre provider DNS

```
Type: A
Nom: dev.fortiflow.pro (ou dev)
Valeur: 72.61.166.22
TTL: 3600 (1h)
```

**Vérification** (attendre 5-10 minutes pour la propagation):
```bash
nslookup dev.fortiflow.pro
# Devrait retourner: 72.61.166.22
```

#### 2. Docker Compose - Partage de Réseau

**Fichier**: `backend/docker-compose.dev.yml`

**Modifier** la section networks du service `backend_dev` (ligne 51):

**Avant**:
```yaml
    networks:
      - fortiflow_dev_network
```

**Après**:
```yaml
    networks:
      - fortiflow_dev_network
      - fortiflow_network  # Partage avec nginx pour SSL
```

**Ajouter** à la fin du fichier:
```yaml
networks:
  fortiflow_dev_network:
    driver: bridge
  fortiflow_network:
    external: true  # Réseau de production pour accès nginx
```

#### 3. Nginx - Configuration HTTPS Dev

**Fichier**: `backend/nginx/nginx.conf`

**Ajouter** après le server block existant (après ligne 56):

```nginx
    # Development backend with HTTPS
    upstream backend_dev {
        server backend_dev:8000;
    }

    server {
        listen 443 ssl http2;
        server_name dev.fortiflow.pro;

        # SSL certificates (Let's Encrypt)
        ssl_certificate /etc/letsencrypt/live/dev.fortiflow.pro/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/dev.fortiflow.pro/privkey.pem;

        # SSL configuration
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;

        client_max_body_size 10M;

        location / {
            proxy_pass http://backend_dev;
            proxy_http_version 1.1;

            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }
    }

    # Redirect HTTP to HTTPS for dev
    server {
        listen 80;
        server_name dev.fortiflow.pro;
        return 301 https://$server_name$request_uri;
    }
```

#### 4. Docker Compose Production - Exposition Port 443

**Fichier**: `backend/docker-compose.yml`

**Modifier** la section ports de nginx (lignes 50-51):

**Avant**:
```yaml
    ports:
      - "80:80"
```

**Après**:
```yaml
    ports:
      - "80:80"
      - "443:443"
```

#### 5. Frontend - Configuration Dev

**Fichier**: `frontend/.env.development`

**Avant**:
```bash
VITE_API_URL=http://72.61.166.22:3001
```

**Après**:
```bash
# Development Environment
# Uses VPS dev backend with HTTPS
VITE_API_URL=https://dev.fortiflow.pro
```

#### 6. Tests - Mise à Jour des URLs

**Fichier**: `frontend/test-vps-connection.js`

**Ligne 4** - Remplacer:
```javascript
const VPS_URL = 'http://72.61.166.22';
```

Par:
```javascript
const VPS_URL = process.env.VITE_API_URL || 'https://dev.fortiflow.pro';
```

**Fichier**: `frontend/test-crud-vps.js`

**Ligne 4** - Même modification

### Procédure de Déploiement

#### Étape 1: Préparer l'Infrastructure

```bash
# 1. SSH sur le VPS
ssh root@72.61.166.22

# 2. Vérifier que certbot est installé
certbot --version
# Si pas installé: apt-get install certbot python3-certbot-nginx -y

# 3. Démarrer le backend dev (si pas déjà fait)
cd /opt/fortiflow/backend
docker-compose -f docker-compose.dev.yml up -d

# 4. Vérifier que les conteneurs sont actifs
docker ps | grep fortiflow
# Devrait voir: fortiflow_backend_dev, fortiflow_postgres_dev
```

#### Étape 2: Appliquer les Modifications Nginx

```bash
# Sur le VPS
cd /opt/fortiflow/backend

# Backup de la config actuelle
cp nginx/nginx.conf nginx/nginx.conf.backup

# Éditer nginx.conf (via rsync depuis local ou nano)
# Ajouter la configuration HTTPS dev (voir section 3 ci-dessus)

# Tester la configuration nginx
docker exec fortiflow_nginx nginx -t
# Devrait retourner: syntax is ok, test is successful
```

#### Étape 3: Obtenir le Certificat SSL

```bash
# Sur le VPS
cd /opt/fortiflow/backend

# Obtenir le certificat Let's Encrypt
certbot --nginx -d dev.fortiflow.pro

# Répondre aux questions:
# - Email: votre@email.com
# - Terms of Service: A (Agree)
# - Redirect HTTP to HTTPS: 2 (Redirect)

# Vérifier que le certificat est créé
ls -la /etc/letsencrypt/live/dev.fortiflow.pro/
# Devrait voir: fullchain.pem, privkey.pem
```

#### Étape 4: Redémarrer les Services

```bash
# Redémarrer nginx pour appliquer la config SSL
docker-compose restart nginx

# Vérifier les logs
docker logs --tail 50 fortiflow_nginx
# Ne devrait pas voir d'erreurs

# Redémarrer le backend dev avec le réseau partagé
docker-compose -f docker-compose.dev.yml down
docker-compose -f docker-compose.dev.yml up -d
```

#### Étape 5: Tests de Validation

```bash
# Test 1: Health check HTTPS
curl -I https://dev.fortiflow.pro/health
# Attendu: HTTP/2 200 OK

# Test 2: Vérifier le certificat SSL
curl -vI https://dev.fortiflow.pro 2>&1 | grep -E "SSL|subject|issuer"
# Devrait montrer: Let's Encrypt certificate

# Test 3: Vérifier la redirection HTTP -> HTTPS
curl -I http://dev.fortiflow.pro/health
# Attendu: 301 Moved Permanently, Location: https://dev.fortiflow.pro

# Test 4: Tester depuis votre machine locale
# Sur votre machine
curl https://dev.fortiflow.pro/health
# Attendu: {"status":"healthy"}

# Test 5: Grade SSL
# Aller sur https://www.ssllabs.com/ssltest/
# Analyser: dev.fortiflow.pro
# Objectif: Grade A ou A+
```

#### Étape 6: Mettre à Jour le Frontend Local

```bash
# Sur votre machine locale
cd frontend

# Mettre à jour .env.development
echo "VITE_API_URL=https://dev.fortiflow.pro" > .env.development

# Tester le frontend dev
npm run dev

# Ouvrir http://localhost:5173
# Login, créer une routine, vérifier que tout fonctionne
# Inspecter Network tab: toutes les requêtes devraient être HTTPS
```

### Tests de Vérification

```bash
# 1. Vérifier que le trafic est chiffré
# Network tab du navigateur: toutes les requêtes /api/* devraient être https://

# 2. Vérifier le certificat dans le navigateur
# https://dev.fortiflow.pro -> Clic sur le cadenas -> Certificat valide

# 3. Test de sécurité
curl -vI https://dev.fortiflow.pro 2>&1 | grep "TLS"
# Devrait voir: TLSv1.2 ou TLSv1.3

# 4. Test Tauri dev
cd frontend
npm run tauri:dev
# Login, vérifier que l'app fonctionne avec HTTPS

# 5. Vérifier les logs backend
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend_dev"
# Ne devrait pas voir d'erreurs CORS ou SSL
```

### Rollback si Problème

**Si le certificat SSL échoue** :

```bash
ssh root@72.61.166.22
cd /opt/fortiflow/backend

# Restaurer la config nginx d'origine
mv nginx/nginx.conf.backup nginx/nginx.conf

# Redémarrer nginx
docker-compose restart nginx

# Frontend: revenir à HTTP
# frontend/.env.development: VITE_API_URL=http://72.61.166.22:3001
```

**Si le backend dev n'est pas accessible** :

```bash
# Vérifier les réseaux Docker
docker network ls | grep fortiflow

# Recréer le réseau si nécessaire
docker network create fortiflow_network

# Redémarrer tous les services
docker-compose down && docker-compose up -d
docker-compose -f docker-compose.dev.yml down && docker-compose -f docker-compose.dev.yml up -d
```

---

## 📁 Fichiers Critiques à Modifier

### Phase 1: CORS Sécurisé

| Fichier | Lignes | Action |
|---------|--------|--------|
| `backend/main.py` | 59-68 | Remplacer CORS wildcard par ALLOWED_ORIGINS |
| `backend/config.py` | Début | Ajouter validation ALLOWED_ORIGINS |
| `backend/.env.example` | Après L11 | Documenter ALLOWED_ORIGINS |
| `backend/docker-compose.dev.yml` | Env L43+ | Ajouter ALLOWED_ORIGINS pour dev |

### Phase 2: HTTPS Dev

| Fichier | Lignes | Action |
|---------|--------|--------|
| `backend/nginx/nginx.conf` | Après L56 | Ajouter config SSL dev.fortiflow.pro |
| `backend/docker-compose.yml` | 50-51 | Exposer port 443 |
| `backend/docker-compose.dev.yml` | 51+ | Ajouter fortiflow_network |
| `frontend/.env.development` | 4 | Changer URL vers https://dev.fortiflow.pro |
| `frontend/test-vps-connection.js` | 4 | Utiliser variable d'environnement |
| `frontend/test-crud-vps.js` | 4 | Utiliser variable d'environnement |

---

## ✅ Checklist de Vérification Finale

### Phase 1 - CORS
- [ ] `allow_origins=["*"]` remplacé par `allow_origins=ALLOWED_ORIGINS`
- [ ] Variable `ALLOWED_ORIGINS` ajoutée dans `.env` du VPS
- [ ] Backend redéployé sur VPS avec succès
- [ ] Health check `/health` répond 200 OK
- [ ] Test CORS avec origine valide passe
- [ ] Test CORS avec origine invalide échoue
- [ ] Application Tauri desktop fonctionne (login + CRUD)
- [ ] Frontend dev localhost:5173 fonctionne
- [ ] Aucune erreur CORS dans les logs backend

### Phase 2 - HTTPS Dev
- [ ] DNS `dev.fortiflow.pro` pointe vers 72.61.166.22
- [ ] Certificat SSL Let's Encrypt obtenu avec succès
- [ ] Nginx configuré avec SSL pour dev.fortiflow.pro
- [ ] Port 443 exposé dans docker-compose.yml
- [ ] Backend dev accessible via https://dev.fortiflow.pro/health
- [ ] Redirection HTTP -> HTTPS fonctionne
- [ ] Certificat valide dans le navigateur (cadenas vert)
- [ ] Grade SSL A ou A+ sur SSL Labs
- [ ] Frontend .env.development utilise https://dev.fortiflow.pro
- [ ] `npm run dev` fonctionne avec HTTPS
- [ ] `npm run tauri:dev` fonctionne avec HTTPS
- [ ] Toutes les requêtes API dans Network tab sont HTTPS

---

## 🚀 Commandes Rapides

### Déploiement Complet Phase 1

```bash
# 1. Tests locaux
cd backend && pytest

# 2. Déployer
/backend-deploy

# 3. Vérifier
curl http://72.61.166.22/health
ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_backend"
```

### Configuration HTTPS Phase 2

```bash
# 1. SSH VPS
ssh root@72.61.166.22

# 2. Obtenir SSL
cd /opt/fortiflow/backend
certbot --nginx -d dev.fortiflow.pro

# 3. Redémarrer
docker-compose restart nginx
docker-compose -f docker-compose.dev.yml restart

# 4. Tester
curl -I https://dev.fortiflow.pro/health
```

### Debug Rapide

```bash
# Logs backend production
ssh root@72.61.166.22 "docker logs -f --tail 100 fortiflow_backend"

# Logs backend dev
ssh root@72.61.166.22 "docker logs -f --tail 100 fortiflow_backend_dev"

# Logs nginx
ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_nginx"

# Tester CORS
curl -H "Origin: https://fortiflow.pro" -X OPTIONS http://72.61.166.22/api/auth/login

# Tester SSL
curl -vI https://dev.fortiflow.pro 2>&1 | grep -E "SSL|TLS|subject"

# Statut containers
ssh root@72.61.166.22 "docker ps"
```

---

## 📊 Métriques de Succès

### Sécurité
- ✅ Faille CORS éliminée (score 9/10 -> 0/10)
- ✅ Transmission JWT chiffrée en dev (score 7/10 -> 1/10)
- ✅ Aucune IP hardcodée dans les configurations
- ✅ Grade SSL A ou A+ sur tous les domaines

### Qualité
- ✅ Documentation CLAUDE.md et infrastructure.md cohérentes
- ✅ Variables d'environnement documentées dans .env.example
- ✅ Rollback testé et documenté

### Performance
- ✅ Aucun downtime pendant le déploiement
- ✅ Health checks passent immédiatement après déploiement
- ✅ Temps de réponse API inchangé

---

## 📝 Documentation Mise à Jour

Après implémentation, mettre à jour :

1. **`docs/utils/infrastructure.md`** - Ligne 73
   - Supprimer "Le backend NE TOURNE JAMAIS en local"
   - Clarifier l'architecture hybride (prod cloud / dev local possible)

2. **`CLAUDE.md`** - Section Environment Variables
   - Ajouter documentation ALLOWED_ORIGINS
   - Documenter https://dev.fortiflow.pro pour le dev

3. **`.claude/skills/backend-deploy/`**
   - Ajouter section sur la validation CORS post-déploiement

---

## 🔄 Prochaines Étapes (Futures)

**Non prioritaires pour cette semaine, à planifier plus tard :**

1. **Environnement Staging Séparé** (2-3h)
   - Créer `staging.fortiflow.pro` avec base de données isolée
   - Déploiement automatique via CI/CD sur staging avant prod

2. **Migration JWT vers Cookies httpOnly** (8-12h)
   - Éliminer vulnérabilité XSS du localStorage
   - Nécessite modifications backend + frontend + release Tauri

3. **CI/CD Pipeline** (4-6h)
   - GitHub Actions pour tests automatiques
   - Déploiement automatique sur staging
   - Security checks (CORS, IPs hardcodées)

4. **Monitoring & Alertes** (3-4h)
   - Intégration Sentry pour tracking d'erreurs
   - Uptime monitoring (UptimeRobot)
   - Alertes email sur erreurs critiques

---

## 📞 Support & Questions

En cas de problème pendant l'implémentation :

1. **Vérifier les logs** en premier (commandes dans section Debug Rapide)
2. **Rollback immédiat** si service down > 2 minutes
3. **Consulter cette documentation** pour les procédures de rollback
4. **Tester en local** avec docker-compose.dev.yml avant de déployer sur VPS

---

**Dernière mise à jour**: 2026-02-03
**Auteur**: Claude Code
**Statut**: 📋 Plan prêt pour implémentation
