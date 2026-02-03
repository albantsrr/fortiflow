---
name: frontend-component
description: Create React TypeScript components for FortiFlow following project conventions. Use when adding UI components, creating pages, building forms, implementing modals, or need guidance on React+TypeScript+TailwindCSS patterns. Supports component generation (card/form/modal/page/utility), auth integration, API integration, dark mode, and FortiFlow styling conventions. Handles verbatimModuleSyntax, type imports, state management, and best practices.
---

# Frontend Component Creation

Generate production-ready React TypeScript components for FortiFlow with complete styling, authentication, and API integration.

## Quick Start

### Generate Component (Recommended)

Use the generator script for fast, consistent component creation:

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

When you need full control or custom variations:

1. **Copy template** - Start from [assets/templates/](assets/templates/)
2. **Follow patterns** - See [references/component-patterns.md](references/component-patterns.md)
3. **Apply conventions**:
   - [references/typescript-conventions.md](references/typescript-conventions.md) - Type imports, interface naming
   - [references/tailwind-conventions.md](references/tailwind-conventions.md) - Dark mode, gradients, transitions

## Component Types

### Card Components

Display data with images, badges, metadata, and actions.

**When to use:**
- Displaying items in a grid/list (routines, posts, profiles)
- Preview cards with images and actions
- Stat cards with animated numbers

**Template:** [assets/templates/card-component.tsx](assets/templates/card-component.tsx)

**Key features:**
- Image with fallback and hover effects
- Gradient overlays
- Floating badges
- Metadata (duration, author)
- Action button with gradient

**Pattern reference:** [component-patterns.md#card-components](references/component-patterns.md#card-components)

### Form Components

Forms with validation, loading states, error handling, and API integration.

**When to use:**
- Creating/editing resources
- Login/register pages
- Settings forms
- Multi-field data entry

**Template:** [assets/templates/form-page.tsx](assets/templates/form-page.tsx)

**Key features:**
- Validation with error display
- Loading states with disabled inputs
- Field-level error clearing
- Auth integration
- API submission with error handling
- Form data type safety

**Pattern reference:** [component-patterns.md#form-components](references/component-patterns.md#form-components)

### Modal Components

Overlays with close handlers, actions, and accessibility.

**When to use:**
- Confirmation dialogs
- Quick forms without navigation
- Information displays
- Content previews

**Template:** [assets/templates/modal-component.tsx](assets/templates/modal-component.tsx)

**Key features:**
- Click outside to close
- Escape key handling
- Body scroll prevention
- Destructive action styling
- Loading states
- Accessible close button

**Pattern reference:** [component-patterns.md#modal-components](references/component-patterns.md#modal-components)

### Page Components

Full pages with sidebar, data fetching, loading states, and auth checks.

**When to use:**
- List/index pages
- Dashboard pages
- Profile pages
- Any full-page view with data

**Template:** [assets/templates/protected-page.tsx](assets/templates/protected-page.tsx)

**Key features:**
- Sidebar integration
- Data fetching with useEffect
- Loading/error/empty states
- Search/filter functionality
- Premium tier checks
- Grid layout with responsive breakpoints

**Pattern reference:** [component-patterns.md#page-components](references/component-patterns.md#page-components)

### Utility Components

Small reusable components with variants (badges, tags, buttons).

**When to use:**
- Status indicators
- Tags/labels
- Small UI elements with variants
- Reusable design tokens

**Template:** [assets/templates/utility-component.tsx](assets/templates/utility-component.tsx)

**Key features:**
- Size variants (sm/md/lg)
- Color variants (blue/green/purple/red/yellow)
- Icon support
- Clickable variants
- Dark mode support

**Pattern reference:** [component-patterns.md#utility-components](references/component-patterns.md#utility-components)

## Key Conventions

### TypeScript

**verbatimModuleSyntax enabled** - MUST use `import type`:

```tsx
// ✅ Correct
import type { FormEvent, ReactNode } from 'react';
import type { Routine, User } from '../types';

// ❌ Wrong
import { FormEvent, ReactNode } from 'react';
```

**Interface naming:**
```tsx
interface ComponentNameProps {
  // Props definition
}
```

**Export pattern:**
```tsx
export default function ComponentName({ prop1, prop2 }: ComponentNameProps) {
  return <div>...</div>;
}
```

**Full guide:** [references/typescript-conventions.md](references/typescript-conventions.md)

### TailwindCSS

**Always provide dark mode:**
```tsx
className="bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
```

**Use gradients for primary actions:**
```tsx
className="bg-gradient-to-r from-indigo-600 to-purple-600"
```

**Add transitions:**
```tsx
className="transition-all duration-300 hover:shadow-xl hover:scale-105"
```

**Full guide:** [references/tailwind-conventions.md](references/tailwind-conventions.md)

### Auth Integration

```tsx
import { useAuth } from '../contexts/AuthContext';

const { user, logout } = useAuth();
const isPremium = user?.subscription_tier === 'premium';
```

**Pattern reference:** [component-patterns.md#auth-integration](references/component-patterns.md#auth-integration)

### API Integration

```tsx
import { api } from '../services/api';

const data = await api.getRoutines();
```

**Pattern reference:** [component-patterns.md#api-integration](references/component-patterns.md#api-integration)

### Backend Field Names

Backend uses **French** field names (nom, duree, code_map), but frontend uses **English** for all UI text:

```tsx
// Type definition - keep backend field names
interface Routine {
  nom: string;
  duree: number;
}

// Component - use backend fields, but English UI text
<h3>{routine.nom}</h3>
<button>Start Routine</button>
```

**Full guide:** [references/typescript-conventions.md#backend-field-mapping](references/typescript-conventions.md#backend-field-mapping)

## Generator Script Options

```bash
python scripts/generate-component.py ComponentName [OPTIONS]
```

**Options:**
- `--type` - Component type: card, form, modal, page, utility
- `--output-dir` - Output directory (default: frontend)
- `--with-auth` - Include authentication integration
- `--premium` - Mark as premium feature
- `--data-type` - TypeScript type name (e.g., Routine, User)
- `--api-method` - API method to call (e.g., getRoutines)

**Examples:**
```bash
# Card with custom data type
python scripts/generate-component.py PostCard --type card --data-type Post

# Form with auth and specific API method
python scripts/generate-component.py CreatePost --type form --with-auth --api-method createPost

# Premium page with auth
python scripts/generate-component.py Statistics --type page --with-auth --premium
```

## Common Patterns

### Data Fetching

```tsx
const [data, setData] = useState<Routine[]>([]);
const [loading, setLoading] = useState(true);
const [error, setError] = useState<string | null>(null);

useEffect(() => {
  loadData();
}, []);

const loadData = async () => {
  try {
    setLoading(true);
    setError(null);
    const result = await api.getRoutines();
    setData(result);
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Failed to load');
  } finally {
    setLoading(false);
  }
};
```

### Form Validation

```tsx
const [formData, setFormData] = useState({ name: '', email: '' });
const [errors, setErrors] = useState<Partial<typeof formData>>({});

const validateForm = (): boolean => {
  const newErrors: Partial<typeof formData> = {};
  if (!formData.name.trim()) newErrors.name = 'Name required';
  if (!formData.email.includes('@')) newErrors.email = 'Valid email required';
  setErrors(newErrors);
  return Object.keys(newErrors).length === 0;
};
```

### Premium Checks

```tsx
const { user } = useAuth();
const isPremium = user?.subscription_tier === 'premium';

if (!isPremium) {
  return <div>Upgrade to Premium to access this feature</div>;
}
```

## References

- **[component-patterns.md](references/component-patterns.md)** - Complete pattern library with copy-paste examples
- **[typescript-conventions.md](references/typescript-conventions.md)** - TypeScript standards, import types, interface naming
- **[tailwind-conventions.md](references/tailwind-conventions.md)** - Styling conventions, dark mode, gradients

## Templates

Copy-paste ready templates in [assets/templates/](assets/templates/):
- **card-component.tsx** - Card with image, badges, hover effects
- **form-page.tsx** - Form with validation, loading, error handling
- **modal-component.tsx** - Modal with close handlers, actions
- **protected-page.tsx** - Page with Sidebar, auth, data fetching
- **utility-component.tsx** - Badge component with variants

## Best Practices

1. **Always use `import type`** for type-only imports
2. **Provide dark mode variants** for all colors
3. **Add transitions** to interactive elements
4. **Type event handlers** explicitly (FormEvent, ChangeEvent)
5. **Use loading/error states** for async operations
6. **Validate forms** before submission
7. **Handle image fallbacks** with onError
8. **Use responsive breakpoints** (md:, lg:)
9. **Check subscription tier** for premium features
10. **Follow component naming** - PascalCase with descriptive names
