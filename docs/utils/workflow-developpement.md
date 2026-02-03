# Workflow de Développement FortiFlow

Guide pratique step-by-step pour développer une fonctionnalité de zéro jusqu'à la production.

---

## Table des matières

1. [Setup initial](#setup-initial)
2. [Développement en local](#développement-en-local)
3. [Tests et validation](#tests-et-validation)
4. [Déploiement en production](#déploiement-en-production)
5. [Release desktop](#release-desktop)
6. [Rollback en cas de problème](#rollback-en-cas-de-problème)
7. [Cas d'usage courants](#cas-dusage-courants)

---

## Setup initial

### Première fois uniquement

#### 1. Cloner le repository

```bash
git clone https://github.com/albantsrr/ftn-grind.git
cd ftn-grind
```

#### 2. Setup Backend (Python 3.10-3.12)

```bash
cd backend

# Créer l'environnement virtuel
python3 -m venv venv

# Activer l'environnement
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Créer le fichier .env (copier depuis .env.example)
cp .env.example .env

# Éditer .env et configurer au minimum :
# SECRET_KEY=<générer avec: openssl rand -hex 32>
nano .env
```

**Variables .env minimales pour développement local** :
```bash
SECRET_KEY=your_secret_key_here_use_openssl_rand_hex_32
DATABASE_URL=sqlite:///./fortiflow.db
USE_REAL_EMAIL=false
FRONTEND_URL=http://localhost:5173

# Stripe (optionnel pour développement, requis pour tester abonnements)
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
```

#### 3. Setup Frontend (Node.js v18/v20)

```bash
cd frontend

# Installer les dépendances
npm install

# Créer .env.development (optionnel, par défaut utilise localhost:3000)
echo "VITE_API_URL=http://localhost:3000" > .env.development
```

#### 4. Vérifier que tout fonctionne

```bash
# Terminal 1 : Backend
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 127.0.0.1 --port 3000

# Terminal 2 : Frontend
cd frontend
npm run dev

# Ouvrir http://localhost:5173 dans le navigateur
```

✅ Si vous voyez l'interface FortiFlow et pouvez créer un compte, le setup est OK !

---

## Développement en local

### Workflow quotidien

#### 1. Démarrer l'environnement de développement

**Terminal 1 - Backend** :
```bash
cd backend
source venv/bin/activate  # Si pas déjà fait
uvicorn main:app --reload --host 127.0.0.1 --port 3000
```

Le flag `--reload` recharge automatiquement le serveur quand vous modifiez le code Python.

**Terminal 2 - Frontend** :
```bash
cd frontend
npm run dev
```

Vite recharge automatiquement la page quand vous modifiez le code React.

**URL** : http://localhost:5173

#### 2. Créer une nouvelle fonctionnalité

##### Exemple : Ajouter un champ "niveau" aux routines

**Étape A : Base de données (Migration)**

1. Créer un script de migration dans `backend/scripts/` :

```bash
touch backend/scripts/migrate_add_niveau.py
```

2. Écrire la migration (compatible SQLite + PostgreSQL) :

```python
# backend/scripts/migrate_add_niveau.py
from sqlalchemy import text, inspect
from database import engine

def migrate():
    with engine.connect() as conn:
        # Vérifier si la colonne existe déjà
        inspector = inspect(engine)
        columns = [col['name'] for col in inspector.get_columns('routines')]

        if 'niveau' not in columns:
            # SQLite et PostgreSQL compatible
            conn.execute(text(
                "ALTER TABLE routines ADD COLUMN niveau VARCHAR(20) DEFAULT 'Débutant'"
            ))
            conn.commit()
            print("✓ Colonne 'niveau' ajoutée à la table routines")
        else:
            print("✓ Colonne 'niveau' existe déjà")

if __name__ == "__main__":
    migrate()
```

3. Exécuter la migration localement :

```bash
cd backend
python scripts/migrate_add_niveau.py
```

4. Mettre à jour le modèle SQLAlchemy dans `backend/models.py` :

```python
class Routine(Base):
    __tablename__ = "routines"
    # ... champs existants ...
    niveau = Column(String, default="Débutant")  # Nouveau champ
```

5. Mettre à jour le schéma Pydantic :

```python
class RoutineCreate(BaseModel):
    # ... champs existants ...
    niveau: Optional[str] = "Débutant"

class RoutineResponse(BaseModel):
    # ... champs existants ...
    niveau: str
```

**Étape B : Backend (API)**

Si besoin de logique métier, modifier le router approprié (ex: `backend/routers/routines.py`).

**Étape C : Frontend (UI)**

1. Mettre à jour le type TypeScript dans `frontend/src/types/index.ts` :

```typescript
export interface Routine {
  // ... champs existants ...
  niveau: string;
}

export interface RoutineCreate {
  // ... champs existants ...
  niveau?: string;
}
```

2. Ajouter le champ dans le formulaire (`frontend/src/pages/CreateRoutine.tsx` ou composant approprié) :

```tsx
<select
  value={formData.niveau}
  onChange={(e) => setFormData({...formData, niveau: e.target.value})}
>
  <option value="Débutant">Débutant</option>
  <option value="Intermédiaire">Intermédiaire</option>
  <option value="Avancé">Avancé</option>
</select>
```

3. Afficher le champ dans les cartes de routine.

#### 3. Tester en temps réel

- Modifier le code → Le serveur/navigateur recharge automatiquement
- Utiliser les DevTools du navigateur (F12) pour voir les requêtes API
- Utiliser Swagger pour tester l'API : http://localhost:3000/docs

#### 4. Débugger

**Backend** :
- Logs dans le terminal du backend
- Ajouter des `logger.info()` / `logger.error()` dans le code Python
- Utiliser un debugger Python (pdb, VS Code debugger)

**Frontend** :
- `console.log()` dans le code React
- React DevTools (extension Chrome/Firefox)
- Network tab pour voir les requêtes HTTP

---

## Tests et validation

### 1. Tests backend (pytest)

```bash
cd backend
source venv/bin/activate

# Tous les tests
pytest

# Tests avec détails
pytest -v -s

# Un seul fichier de test
pytest tests/test_auth.py

# Une seule fonction de test
pytest tests/test_auth.py::test_register_user

# Avec couverture de code
pytest --cov=. --cov-report=html
# Ouvrir htmlcov/index.html dans un navigateur
```

**Créer un nouveau test** :

```python
# backend/tests/test_routines.py
def test_create_routine_with_niveau(client, auth_headers):
    response = client.post(
        "/api/routines",
        json={
            "nom": "Test Routine",
            "duree": 30,
            "niveau": "Avancé"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["niveau"] == "Avancé"
```

### 2. Tests frontend (manuels)

**Checklist de test** :
- [ ] L'interface s'affiche correctement
- [ ] Le formulaire fonctionne (validation, soumission)
- [ ] Les données s'affichent après création/mise à jour
- [ ] Les erreurs sont gérées (messages d'erreur clairs)
- [ ] Fonctionne sur différentes résolutions (responsive)
- [ ] Dark mode fonctionne (si applicable)
- [ ] Navigation entre pages fonctionne

### 3. Tests d'intégration (backend cloud)

Avant de déployer en production, tester avec le backend cloud pour valider :
- Compatibilité PostgreSQL (vs SQLite en local)
- Latence réseau
- Gestion des erreurs

```bash
# Configurer frontend pour utiliser le backend cloud
echo "VITE_API_URL=http://72.61.166.22" > frontend/.env.development

# Relancer le frontend
npm run dev
```

---

## Déploiement en production

### 1. Pré-déploiement : Vérifications

```bash
# 1. Tous les tests passent
cd backend && pytest
# ✓ Tous les tests en vert

# 2. Pas d'erreurs de linting
cd frontend && npm run lint
# ✓ Pas d'erreurs

# 3. Le build frontend fonctionne
npm run build
# ✓ Build réussi

# 4. Commits propres
git status
git add .
git commit -m "feat: Add niveau field to routines"
git push origin main
```

### 2. Déployer le backend sur le VPS

**Option A : Via le script de déploiement**

```bash
cd backend
./scripts/deploy-backend.sh
```

**Option B : Via la skill Claude**

```
/backend-deploy
```

**Ce qui se passe automatiquement** :
1. Synchronisation du code vers le VPS (rsync)
2. Backup de la base PostgreSQL
3. Exécution des migrations (`migrate_*.py`)
4. Rebuild du conteneur Docker backend
5. Redémarrage du backend
6. Health check (`/health`)
7. Rollback automatique si le health check échoue

**Vérifier le déploiement** :

```bash
# Health check
curl http://72.61.166.22/health
# {"status": "healthy"}

# Voir les logs
ssh root@72.61.166.22 "docker logs --tail 50 fortiflow_backend"

# Tester un endpoint
curl http://72.61.166.22/api/routines
```

### 3. Déployer le frontend (si modifications)

Le frontend est embarqué dans l'application desktop Tauri. Pas de déploiement séparé nécessaire, mais vous devez créer une nouvelle release.

Voir [Release desktop](#release-desktop).

---

## Release desktop

### Quand créer une release ?

- Nouvelle fonctionnalité majeure
- Corrections de bugs critiques
- Mise à jour de dépendances (React, Tauri, etc.)

### Workflow de release

#### 1. Bumper la version

```bash
cd frontend

# Éditer package.json et src-tauri/tauri.conf.json
# Incrémenter la version : 1.1.9 → 1.1.10 (patch)
#                        ou 1.1.9 → 1.2.0 (minor)
#                        ou 1.1.9 → 2.0.0 (major)

# Avec la skill :
/tauri-release
```

La skill gère automatiquement :
- Bump de version
- Git tag
- GitHub Actions build (Windows MSI + EXE)
- Génération de signatures pour l'auto-updater
- Publication de la GitHub Release

#### 2. Vérifier le build local (optionnel)

```bash
cd frontend
npm run tauri:build

# Les installeurs sont dans :
# frontend/src-tauri/target/release/bundle/msi/FortiFlow_1.1.10_x64_en-US.msi
# frontend/src-tauri/target/release/bundle/nsis/FortiFlow_1.1.10_x64-setup.exe
```

#### 3. Tester l'installeur

- Installer l'application sur une machine Windows
- Vérifier que l'auto-updater fonctionne
- Tester les fonctionnalités principales

#### 4. Release sur GitHub

Si vous utilisez la skill `/tauri-release`, la release est automatiquement publiée sur GitHub.

Sinon, manuellement :
1. Aller sur https://github.com/albantsrr/ftn-grind/releases
2. "Draft a new release"
3. Tag version : `v1.1.10`
4. Upload les `.msi`, `.exe`, `latest.json`, `.sig` depuis `frontend/src-tauri/target/release/bundle/`
5. Publish release

**Important** : L'auto-updater nécessite :
- `latest.json` (manifeste de mise à jour)
- `.sig` (signatures des installeurs)

---

## Rollback en cas de problème

### Backend cassé après déploiement

#### Option 1 : Rollback automatique (inclus dans le script de déploiement)

Si le health check échoue après déploiement, le script restore automatiquement le backup.

#### Option 2 : Rollback manuel

```bash
# 1. Se connecter au VPS
ssh root@72.61.166.22

# 2. Lister les backups disponibles
cd /opt/fortiflow/backend/backups
ls -lh

# 3. Identifier le backup à restaurer (avant le déploiement problématique)
# Exemple : backup_20250203_143022.sql

# 4. Restaurer la base de données
docker exec -i fortiflow_postgres psql -U fortiflow fortiflow < backup_20250203_143022.sql

# 5. Revenir au commit précédent
cd /opt/fortiflow
git log --oneline  # Trouver le commit OK
git reset --hard <commit_hash>

# 6. Rebuild et redémarrer
docker-compose build backend
docker-compose up -d backend

# 7. Vérifier
curl http://localhost/health
```

### Desktop release cassée

#### Option 1 : Publier un hotfix

1. Corriger le bug en local
2. Bumper la version (ex: 1.1.10 → 1.1.11)
3. Créer une nouvelle release

Les utilisateurs avec auto-update recevront la nouvelle version.

#### Option 2 : Supprimer la release GitHub (pas recommandé)

Attention : Les utilisateurs qui ont déjà téléchargé garderont la version cassée.

---

## Cas d'usage courants

### 1. Ajouter une colonne à une table existante

Voir [Exemple : Ajouter un champ "niveau"](#exemple--ajouter-un-champ-niveau-aux-routines).

### 2. Créer une nouvelle table

**Backend** :

1. Ajouter le modèle dans `backend/models.py` :

```python
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    message = Column(String)
    lu = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
```

2. Créer la table (au prochain démarrage du backend) :

```python
# backend/main.py (déjà présent)
Base.metadata.create_all(bind=engine)
```

3. Créer un router dans `backend/routers/notifications.py`

4. Enregistrer le router dans `backend/main.py` :

```python
from routers import notifications
app.include_router(notifications.router, prefix="/api/notifications", tags=["notifications"])
```

### 3. Ajouter un nouvel endpoint API

Utiliser la skill `/api-endpoint` pour générer un endpoint production-ready avec :
- Validation Pydantic
- Gestion d'erreurs
- Tests
- Documentation

### 4. Créer un nouveau composant React

Utiliser la skill `/frontend-component` pour générer un composant suivant les conventions FortiFlow.

### 5. Tester les webhooks Stripe en local

Stripe nécessite une URL publique pour les webhooks. En local, utiliser Stripe CLI :

```bash
# Installer Stripe CLI
# https://stripe.com/docs/stripe-cli

# Se connecter
stripe login

# Forward les webhooks vers votre backend local
stripe listen --forward-to localhost:3000/api/subscriptions/webhook

# Dans un autre terminal, lancer le backend
cd backend && uvicorn main:app --reload --port 3000

# Tester un paiement dans l'application
# Les webhooks seront forwarded vers votre backend local
```

### 6. Débugger un problème en production

```bash
# 1. Voir les logs backend
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_backend"

# 2. Voir les logs Nginx
ssh root@72.61.166.22 "docker logs --tail 100 fortiflow_nginx"

# 3. Vérifier les conteneurs
ssh root@72.61.166.22 "docker ps"

# 4. Se connecter au conteneur backend
ssh root@72.61.166.22 "docker exec -it fortiflow_backend bash"

# 5. Tester la DB depuis le conteneur
ssh root@72.61.166.22 "docker exec fortiflow_postgres psql -U fortiflow fortiflow -c 'SELECT COUNT(*) FROM users;'"
```

### 7. Seed des données de test

```bash
cd backend

# Exécuter le script de seed
python scripts/seed_routines.py

# Ou seed des ratings
python scripts/seed_ratings.py
```

---

## Récapitulatif : Workflow complet d'une feature

```
1. Développement Local
   ├─ Backend : uvicorn main:app --reload --port 3000
   ├─ Frontend : npm run dev
   └─ Itération rapide (hot reload)

2. Tests
   ├─ pytest (backend)
   ├─ Tests manuels (frontend)
   └─ Tests d'intégration (backend cloud optionnel)

3. Commit & Push
   ├─ git add .
   ├─ git commit -m "feat: Description"
   └─ git push origin main

4. Déploiement Backend
   ├─ /backend-deploy (skill)
   ├─ Migrations automatiques
   ├─ Health check
   └─ Rollback auto si erreur

5. Release Desktop (si nécessaire)
   ├─ /tauri-release (skill)
   ├─ Bump version
   ├─ GitHub Actions build
   └─ GitHub Release + Auto-updater

6. Monitoring
   ├─ Vérifier logs VPS
   ├─ Tester en prod
   └─ Surveiller les erreurs utilisateurs
```

---

## Ressources

- [Infrastructure FortiFlow](infrastructure.md) - Architecture technique détaillée
- [CLAUDE.md](../CLAUDE.md) - Documentation principale du projet
- [Skills disponibles](.claude/skills/) - Skills Claude pour automatiser les workflows
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [Tauri Docs](https://tauri.app/)
- [Stripe CLI](https://stripe.com/docs/stripe-cli)

---

## Bonnes pratiques

### Code

- **Backend** : Nommage en français (nom, duree, code_map)
- **Frontend** : Nommage en anglais
- **TypeScript** : Utiliser `import type { ... }` (verbatimModuleSyntax activé)
- **Commits** : Messages descriptifs en anglais (`feat:`, `fix:`, `refactor:`, `docs:`)

### Sécurité

- ⚠️ Ne JAMAIS committer :
  - `.env` (clés API, secrets)
  - `fortiflow.db` (données utilisateurs)
  - Backups PostgreSQL
- Utiliser `.env.example` comme template
- Générer `SECRET_KEY` avec `openssl rand -hex 32`

### Performance

- Utiliser le backend local pour développer (latence zéro)
- Tester avec le backend cloud avant de déployer (valider PostgreSQL)
- Profiler les requêtes lentes (logs FastAPI)
- Optimiser les requêtes SQL (indexes, jointures)

### Tests

- Écrire des tests pour toute logique métier critique
- Tester les migrations sur SQLite ET PostgreSQL
- Tester les cas d'erreur (validation, auth, permissions)
- Utiliser des données de test réalistes

---

**Dernière mise à jour** : 2025-02-03
**Auteur** : Alban Teissier (alban.teissier.dev@gmail.com)
