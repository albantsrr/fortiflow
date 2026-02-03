# TypeScript Conventions

FortiFlow-specific TypeScript conventions for React components.

## Table of Contents

1. [Core Configuration](#core-configuration)
2. [Import Syntax](#import-syntax)
3. [Interface Naming](#interface-naming)
4. [Component Structure](#component-structure)
5. [Type Imports](#type-imports)
6. [Backend Field Mapping](#backend-field-mapping)
7. [Common Type Patterns](#common-type-patterns)

---

## Core Configuration

### verbatimModuleSyntax

FortiFlow uses `verbatimModuleSyntax: true` in `tsconfig.json`. This **requires explicit `import type` for type-only imports**.

**❌ Wrong:**
```tsx
import { FormEvent, ReactNode } from 'react';
import { User } from '../types';
```

**✅ Correct:**
```tsx
import type { FormEvent, ReactNode } from 'react';
import type { User } from '../types';
```

**Rule**: Use `import type` for all React types (`ReactNode`, `FormEvent`, `MouseEvent`, etc.) and custom types.

**Exception**: Regular imports for components, hooks, and functions:
```tsx
import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
```

---

## Import Syntax

### Type-Only Imports

Always use `import type` for types and interfaces:

```tsx
// React types
import type { ReactNode, FormEvent, MouseEvent, ChangeEvent } from 'react';

// Custom types
import type { Routine, User, RoutineStep } from '../types';
import type { ApiError } from '../services/api';
```

### Value Imports

Regular imports for hooks, functions, and components:

```tsx
// React hooks
import { useState, useEffect, useCallback } from 'react';

// React Router
import { useNavigate, useParams, Link } from 'react-router-dom';

// Context
import { useAuth } from '../contexts/AuthContext';

// Services
import { api } from '../services/api';

// Components
import Sidebar from '../components/Sidebar';
import RoutineCard from '../components/RoutineCard';
```

### Combined Imports

When importing both types and values from the same module, use separate import statements:

```tsx
import { useState } from 'react';
import type { FormEvent } from 'react';

// Or split by line for clarity
import { useNavigate } from 'react-router-dom';
import type { NavigateFunction } from 'react-router-dom';
```

---

## Interface Naming

### Props Interfaces

Component props interfaces should have the `Props` suffix:

**✅ Standard Pattern:**
```tsx
interface RoutineCardProps {
  routine: Routine;
  onAction?: (id: number) => void;
}

export default function RoutineCard({ routine, onAction }: RoutineCardProps) {
  // Component logic
}
```

**For nested or specific use cases:**
```tsx
interface StatsCardProps {
  title: string;
  value: number;
  icon: ReactNode;
}

interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
}
```

### Other Interface Names

Use descriptive names without special suffixes:

```tsx
// Form data
interface FormData {
  name: string;
  email: string;
  category: string;
}

// API responses (usually imported from types/index.ts)
interface ApiResponse<T> {
  data: T;
  message?: string;
}
```

---

## Component Structure

### Default Export Function

Always use the default export function pattern:

```tsx
import type { ReactNode } from 'react';

interface CardProps {
  title: string;
  children: ReactNode;
}

export default function Card({ title, children }: CardProps) {
  return (
    <div>
      <h2>{title}</h2>
      {children}
    </div>
  );
}
```

**Not:**
```tsx
// ❌ Avoid arrow functions for default exports
const Card = ({ title, children }: CardProps) => { ... };
export default Card;

// ❌ Avoid React.FC
const Card: React.FC<CardProps> = ({ title, children }) => { ... };
```

---

## Type Imports

### From types/index.ts

FortiFlow centralizes types in `frontend/src/types/index.ts`. Always import from there:

```tsx
import type { Routine, User, RoutineStep, Tag } from '../types';
import type { RoutineCreate, RoutineUpdate } from '../types';
import type { AuthResponse, LoginRequest } from '../types';
```

### Type Definitions

The `types/index.ts` file contains all shared types:

```typescript
// Domain types
export interface User {
  id?: number;
  username: string;
  email: string;
  subscription_tier: 'free' | 'premium';
}

export interface Routine {
  id?: number;
  nom: string;  // Backend uses French field names
  date: string;
  image_url?: string;
  is_public: boolean;
  author_name?: string;
}

// Request/Response types
export interface LoginRequest {
  username: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}
```

---

## Backend Field Mapping

### Field Name Convention

**Critical**: Backend/Database uses **French** field names, but frontend uses **English** everywhere (components, variables, UI text).

**Backend (API Response):**
```json
{
  "id": 1,
  "nom": "Warm Up Routine",
  "duree": 300,
  "code_map": "aim_trainer",
  "date": "2024-01-15"
}
```

**Frontend (TypeScript Interface):**
```typescript
interface Routine {
  id?: number;
  nom: string;        // Keep backend field names in type definitions
  duree?: number;
  code_map?: string;
  date: string;
}
```

**Frontend (Component Usage):**
```tsx
export default function RoutineCard({ routine }: RoutineCardProps) {
  return (
    <div>
      {/* Use backend field names when accessing data */}
      <h3>{routine.nom}</h3>
      <p>Duration: {routine.duree}s</p>

      {/* But UI text is in English */}
      <button>Start Routine</button>
    </div>
  );
}
```

### Common Backend Fields

| Backend (French) | Frontend Display | Type | Description |
|------------------|------------------|------|-------------|
| `nom` | Name | `string` | Name of routine/step/tag |
| `duree` | Duration | `number` | Duration in seconds |
| `code_map` | Map Code | `string` | Fortnite map code |
| `tips` | Tips | `string` | Training tips |
| `date` | Date | `string` | ISO date string |
| `author_name` | Author | `string` | Creator username |
| `is_public` | Public | `boolean` | Public visibility |

---

## Common Type Patterns

### Forms with Validation

```tsx
import { useState } from 'react';
import type { FormEvent } from 'react';

interface FormData {
  name: string;
  email: string;
  category: string;
}

export default function CreateForm() {
  const [formData, setFormData] = useState<FormData>({
    name: '',
    email: '',
    category: 'default'
  });
  const [errors, setErrors] = useState<Partial<FormData>>({});

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    // Validation and submission
  };

  const updateField = (field: keyof FormData, value: string) => {
    setFormData({ ...formData, [field]: value });
  };

  return <form onSubmit={handleSubmit}>...</form>;
}
```

### API Data Fetching

```tsx
import { useState, useEffect } from 'react';
import type { Routine } from '../types';
import { api } from '../services/api';

export default function RoutinesList() {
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

  return <div>...</div>;
}
```

### Event Handlers

```tsx
import type { FormEvent, ChangeEvent, MouseEvent } from 'react';

export default function MyForm() {
  // Form submission
  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    // Handle form
  };

  // Input change
  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    // Handle change
  };

  // Button click
  const handleClick = (e: MouseEvent<HTMLButtonElement>) => {
    e.stopPropagation();
    // Handle click
  };

  return <form onSubmit={handleSubmit}>...</form>;
}
```

### Optional Props and Callbacks

```tsx
import type { ReactNode } from 'react';

interface CardProps {
  title: string;
  subtitle?: string;           // Optional string
  children: ReactNode;         // Always present
  onAction?: (id: number) => void;  // Optional callback
  className?: string;          // Optional styling
}

export default function Card({
  title,
  subtitle,
  children,
  onAction,
  className = ''  // Default value
}: CardProps) {
  return (
    <div className={className}>
      <h2>{title}</h2>
      {subtitle && <p>{subtitle}</p>}
      {children}
      {onAction && (
        <button onClick={() => onAction(1)}>Action</button>
      )}
    </div>
  );
}
```

### Children Pattern

```tsx
import type { ReactNode } from 'react';

interface LayoutProps {
  children: ReactNode;  // Can be any valid React children
}

interface ModalProps {
  title: string;
  children: ReactNode;
  actions?: ReactNode;  // Optional children slot
}
```

### Generic Types

```tsx
// For components that work with multiple data types
interface ListProps<T> {
  items: T[];
  renderItem: (item: T) => ReactNode;
}

export default function List<T extends { id: number }>({
  items,
  renderItem
}: ListProps<T>) {
  return (
    <div>
      {items.map((item) => (
        <div key={item.id}>{renderItem(item)}</div>
      ))}
    </div>
  );
}

// Usage
<List<Routine>
  items={routines}
  renderItem={(routine) => <span>{routine.nom}</span>}
/>
```

---

## Auth Context Types

```tsx
import { useAuth } from '../contexts/AuthContext';

export default function ProfilePage() {
  const { user, logout, refreshUser } = useAuth();

  // Type inference from useAuth
  // user: User | null
  // logout: () => void
  // refreshUser: () => Promise<void>

  // Subscription tier check
  const isPremium = user?.subscription_tier === 'premium';

  return <div>...</div>;
}
```

---

## Best Practices

1. **Always use `import type`** for type-only imports (verbatimModuleSyntax requirement)
2. **Props interfaces use `Props` suffix** (e.g., `CardProps`, `ModalProps`)
3. **Export default function** pattern for components (not arrow functions)
4. **Centralize types** in `types/index.ts`
5. **Keep backend field names** in type definitions (nom, duree, etc.)
6. **Use English** for all component names, variables, and UI text
7. **Type event handlers** explicitly (`FormEvent`, `ChangeEvent`, `MouseEvent`)
8. **Use `ReactNode`** for children props
9. **Type API responses** with interfaces from `types/index.ts`
10. **Use `Partial<T>`** for optional/error state objects

---

## Common Mistakes

### ❌ Missing import type

```tsx
// Wrong - causes verbatimModuleSyntax error
import { FormEvent } from 'react';
import { User } from '../types';
```

### ✅ Correct

```tsx
import type { FormEvent } from 'react';
import type { User } from '../types';
```

---

### ❌ Using React.FC

```tsx
// Avoid - React.FC is deprecated pattern
const Card: React.FC<CardProps> = ({ title, children }) => {
  return <div>...</div>;
};
```

### ✅ Correct

```tsx
export default function Card({ title, children }: CardProps) {
  return <div>...</div>;
}
```

---

### ❌ Inline Props Typing

```tsx
// Avoid - hard to reuse and read
export default function Card({ title, children }: { title: string; children: ReactNode }) {
  return <div>...</div>;
}
```

### ✅ Correct

```tsx
interface CardProps {
  title: string;
  children: ReactNode;
}

export default function Card({ title, children }: CardProps) {
  return <div>...</div>;
}
```
