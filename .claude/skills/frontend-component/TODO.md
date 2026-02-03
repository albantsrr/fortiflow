# Frontend-Component Skill - TODO

## Contexte

Nous créons le skill `frontend-component` pour générer des composants React TypeScript suivant les conventions FortiFlow (React 19 + TypeScript + TailwindCSS + Vite).

## ✅ Terminé

1. **Script generate-component.py** - Générateur de composants (card, form, modal, page, utility)
2. **component-patterns.md** - Patterns React complets avec exemples (card, form, modal, page, auth, API, state)
3. **tailwind-conventions.md** - Conventions TailwindCSS (dark mode, gradients, hover, transitions)

## ❌ Reste à Faire

### 1. Créer `references/typescript-conventions.md`

Documenter les conventions TypeScript FortiFlow:
- **verbatimModuleSyntax** requis → `import type { ReactNode, FormEvent } from 'react'`
- Interfaces avec suffixe `Props` (ex: `StatsCardProps`)
- Export default function pattern
- Type imports depuis `../types/index.ts`
- Backend field names (français: nom, duree) vs frontend (English)
- Exemples de typing: forms, API responses, state

### 2. Créer Templates dans `assets/templates/`

Créer des templates de composants complets et fonctionnels:

**assets/templates/card-component.tsx:**
- Card avec image, titre, badges, hover effects
- Props typées, dark mode, TailwindCSS

**assets/templates/form-page.tsx:**
- Form avec validation, loading, error handling
- useState, FormEvent, API call, navigation

**assets/templates/modal-component.tsx:**
- Modal overlay, close button, actions
- isOpen/onClose pattern

**assets/templates/protected-page.tsx:**
- Page avec Sidebar, useAuth, data fetching
- Loading/error states, grid layout

**assets/templates/utility-component.tsx:**
- Petit composant avec variants (size, color)
- Badge/Tag pattern

### 3. Écrire `SKILL.md`

Structure suggérée:

```markdown
---
name: frontend-component
description: Create React TypeScript components for FortiFlow following project conventions. Use when adding UI components, creating pages, building forms, implementing modals, or need guidance on React+TypeScript+TailwindCSS patterns. Supports component generation (card/form/modal/page/utility), auth integration, API integration, dark mode, and FortiFlow styling conventions. Handles verbatimModuleSyntax, type imports, state management, and best practices.
---

# Frontend Component Creation

## Quick Start

### Generate Component (Recommended)
```bash
# Card component
python .claude/skills/frontend-component/scripts/generate-component.py RoutineCard --type card --data-type Routine

# Form page with auth
python .claude/skills/frontend-component/scripts/generate-component.py CreatePost --type form --with-auth

# Modal
python .claude/skills/frontend-component/scripts/generate-component.py ConfirmModal --type modal

# Full page with data fetching
python .claude/skills/frontend-component/scripts/generate-component.py Dashboard --type page --with-auth
```

### Manual Creation

When you need full control:
1. **Read patterns**: See [component-patterns.md](references/component-patterns.md)
2. **Follow conventions**: [typescript-conventions.md](references/typescript-conventions.md) + [tailwind-conventions.md](references/tailwind-conventions.md)
3. **Use templates**: Copy from [assets/templates/](assets/templates/)

## Component Types

### Card Components
Display data with images, badges, actions, hover effects

### Form Components
Forms with validation, loading states, error handling, API integration

### Modal Components
Overlays with close handlers, confirmation dialogs

### Page Components
Full pages with Sidebar, auth checks, data fetching, loading/error states

### Utility Components
Small reusable components with variants (badges, tags, buttons)

## Key Conventions

### TypeScript
- `import type` required (verbatimModuleSyntax enabled)
- Interface naming: `ComponentNameProps`
- Export default function pattern

### TailwindCSS
- Dark mode: always provide `dark:` variants
- Gradients: `from-indigo-600 to-purple-600`
- Transitions: `transition-all duration-300`
- Hover: `hover:shadow-xl hover:scale-105`

### Auth Integration
```tsx
import { useAuth } from '../contexts/AuthContext';
const { user, isAuthenticated } = useAuth();
const isPremium = user?.subscription_tier === 'premium';
```

### API Integration
```tsx
import { api } from '../services/api';
const data = await api.getRoutines();
```

## References

- **[component-patterns.md](references/component-patterns.md)** - Complete pattern library
- **[typescript-conventions.md](references/typescript-conventions.md)** - TypeScript standards
- **[tailwind-conventions.md](references/tailwind-conventions.md)** - Styling conventions

## Scripts

- **generate-component.py** - Generate components with options
  - Types: card, form, modal, page, utility
  - Options: --with-auth, --premium, --data-type, --api-method

## Templates

- **[assets/templates/](assets/templates/)** - Copy-paste ready templates
```

### 4. Nettoyer les Fichiers d'Exemple

Supprimer:
- `scripts/example.py`
- `references/api_reference.md`
- `assets/example_asset.txt`

## Commande de Reprise

```
Continue la création du skill frontend-component. Il reste à faire:
1. typescript-conventions.md
2. Templates dans assets/templates/
3. SKILL.md complet
4. Nettoyage des exemples

Le contexte et le travail déjà fait sont dans .claude/skills/frontend-component/
```

## Notes Importantes

- Le projet utilise React 19 + TypeScript + Vite + TailwindCSS
- verbatimModuleSyntax activé → import type obligatoire
- Dark mode class-based (dark:)
- Backend fields en français (nom, duree) mais frontend en anglais
- Auth via useAuth() hook
- API centralisée dans services/api.ts
