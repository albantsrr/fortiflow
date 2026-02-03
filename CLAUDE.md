# CLAUDE.md

This file provides guidance to Claude Code when working with FortiFlow. For detailed workflows, use the specialized **skills** listed below.

## Project Overview

FortiFlow is a desktop training application for Fortnite players built with:
- **Frontend**: React 19 + TypeScript + Vite + TailwindCSS + React Router
- **Backend**: FastAPI + SQLAlchemy (Python 3.10-3.12)
- **Desktop**: Tauri v2 (Rust)
- **Database**: SQLite (dev) / PostgreSQL (VPS prod at 72.61.166.22)

**Critical**: Backend runs ONLY on VPS (72.61.166.22). All environments connect to cloud backend.

## Essential Commands

```bash
# Frontend
cd frontend && npm run dev            # Dev at localhost:5173
npm run tauri:dev                     # Desktop dev
npm run tauri:build                   # Build release

# Backend Testing (Local)
cd backend && pytest                  # Run tests (Python 3.10-3.12 only)

# Deployment - Use /backend-deploy skill instead
cd backend && ./scripts/deploy-backend.sh
```

## Architecture

**Backend** ([backend/](backend/)):
- [main.py](backend/main.py): FastAPI app + CORS + router registration
- [routers/](backend/routers/): API endpoints (auth, routines, timer, community, subscriptions, statistics, leaderboard, tags, ratings)
- [models.py](backend/models.py): SQLAlchemy ORM + Pydantic schemas
- [database.py](backend/database.py): SQLite/PostgreSQL sessions
- [auth.py](backend/auth.py): JWT + bcrypt

**Frontend** ([frontend/src/](frontend/src/)):
- [App.tsx](frontend/src/App.tsx): React Router + protected routes
- [contexts/AuthContext.tsx](frontend/src/contexts/AuthContext.tsx): JWT auth + subscription tier
- [services/api.ts](frontend/src/services/api.ts): API client
- [pages/](frontend/src/pages/): Page components
- [components/](frontend/src/components/): Reusable UI

**Database**: French field names (nom, duree, code_map, tips). Main tables: users, routines, routine_steps, subscriptions, routine_sessions, tags, routine_ratings.

## Critical Conventions

**Python**: MUST be 3.10-3.12 (NOT 3.13)

**Naming**:
- Backend/Database: French (nom, duree, code_map, tips)
- Frontend: English everywhere

**Backend**: VPS only at `http://72.61.166.22` (docs: `/docs`, health: `/health`)

**Auth**: JWT in localStorage (`fortiflow_token`)

**Subscription Tiers**:
- Free: 2 routines max
- Premium (€3.99/month): Unlimited + community + stats + leaderboard
- Check: `user.subscription_tier === 'premium'` or `require_premium` dependency

**TypeScript**: `verbatimModuleSyntax` enabled → use `import type { ... } from 'react'`

**Migrations**: After pull, run `python backend/scripts/migrate_*.py` if needed

## Skills Disponibles

FortiFlow utilise des **skills modulaires** pour gérer les workflows complexes. Utilisez `/skill-name` pour les invoquer.

### Core Skills

**`/frontend-component`** - Créer des composants React TypeScript
- Génère des composants suivant les conventions FortiFlow
- Gère: card/form/modal/page/utility, auth, API, dark mode, TailwindCSS
- Fichier: [.claude/skills/frontend-component/SKILL.md](.claude/skills/frontend-component/SKILL.md)

**`/api-endpoint`** - Créer des endpoints FastAPI production-ready
- Architecture layered (Router-Service-Repository)
- Validation Pydantic, gestion d'erreurs, auth, tests
- Fichier: [.claude/skills/api-endpoint/SKILL.md](.claude/skills/api-endpoint/SKILL.md)

**`/database-migration`** - Migrations SQLite/PostgreSQL automatiques
- Compatibilité SQLite (dev) + PostgreSQL (prod)
- Opérations idempotentes, détection auto du type de DB
- Fichier: [.claude/skills/database-migration/SKILL.md](.claude/skills/database-migration/SKILL.md)

**`/backend-deploy`** - Déployer le backend sur VPS (72.61.166.22)
- Rsync + Docker rebuild, health checks, rollback auto
- Gestion des migrations et backups
- Fichier: [.claude/skills/backend-deploy/SKILL.md](.claude/skills/backend-deploy/SKILL.md)

**`/tauri-release`** - Build et release de l'app Tauri
- GitHub Actions workflow automatisé
- Version bump, build Windows MSI/EXE, signatures, GitHub Release
- Auto-updater support
- Fichier: [.claude/skills/tauri-release/SKILL.md](.claude/skills/tauri-release/SKILL.md)

### Skill Management

**`/skill-creator`** - Créer ou mettre à jour des skills
- Guide pour créer des skills efficaces
- Fichier: [.claude/skills/skill-creator/SKILL.md](.claude/skills/skill-creator/SKILL.md)

## Quick Reference

### Testing
```bash
cd backend && source venv/bin/activate && pytest  # All tests
pytest -v -s                                      # Verbose
pytest --cov=. --cov-report=html                  # Coverage
```

**Stripe Test Card**: `4242 4242 4242 4242` / Any future expiry / Any 3-digit CVC

### Environment Variables

Backend requires [.env](backend/.env.example):
```bash
SECRET_KEY=your-secret-key-here  # Required
DATABASE_URL=sqlite:///./fortiflow.db  # Dev (PostgreSQL on prod)

# Stripe (required for subscriptions)
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
STRIPE_PRICE_ID=price_xxx

# Email (optional)
USE_REAL_EMAIL=false
SENDGRID_API_KEY=sg_xxx
FROM_EMAIL=noreply@fortiflow.com
```

### Troubleshooting

**Backend won't start**: Check Python 3.10-3.12, SECRET_KEY in `.env`, kill port 3000 (`lsof -ti:3000 | xargs kill -9`)

**Frontend connection**: `curl http://72.61.166.22/health`, check VITE_API_URL, browser console CORS

**DB errors after pull**: Run `python backend/scripts/migrate_*.py`, or backup + delete `fortiflow.db`

**Tauri build fails**: Check Rust (`rustc --version`), Node v18/v20, clear `src-tauri/target`

## Additional Resources

- Backend API docs (Swagger): http://72.61.166.22/docs
- [Main documentation](docs/README.md) (French)
- [Technical infrastructure](docs/Utils.md) (French)
- Developer: Alban Teissier (alban.teissier.dev@gmail.com)
