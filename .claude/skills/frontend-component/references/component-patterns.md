# Component Patterns

Copy-paste ready patterns for common FortiFlow component types.

## Table of Contents

1. [Card Components](#card-components)
2. [Form Components](#form-components)
3. [Modal Components](#modal-components)
4. [Page Components](#page-components)
5. [Utility Components](#utility-components)
6. [Auth Integration](#auth-integration)
7. [API Integration](#api-integration)
8. [State Management](#state-management)

---

## Card Components

Display data with images, badges, and actions.

### Basic Card Pattern

```tsx
import type { Routine } from '../types';

interface RoutineCardProps {
  routine: Routine;
  onAction?: (id: number) => void;
}

export default function RoutineCard({ routine, onAction }: RoutineCardProps) {
  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group">
      {/* Image Header */}
      <div className="h-48 w-full overflow-hidden bg-gradient-to-br from-indigo-500 to-purple-600 relative">
        <img
          src={routine.image_url || '/default_image.jpg'}
          alt={routine.nom}
          className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
          onError={(e) => {
            (e.target as HTMLImageElement).src = '/default_image.jpg';
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
      </div>

      {/* Content */}
      <div className="p-6 space-y-4">
        <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
          {routine.nom}
        </h3>

        {/* Action Button */}
        {onAction && (
          <button
            onClick={() => onAction(routine.id!)}
            className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-bold py-3 rounded-lg transition-all duration-200 shadow-lg"
          >
            Start Training
          </button>
        )}
      </div>
    </div>
  );
}
```

### Stat Card with Animation

```tsx
import { useEffect, useState } from 'react';

interface StatsCardProps {
  title: string;
  value: number;
  icon: React.ReactNode;
  color: 'green' | 'blue' | 'purple';
}

export default function StatsCard({ title, value, icon, color }: StatsCardProps) {
  const [displayValue, setDisplayValue] = useState(0);

  // Animate number counting
  useEffect(() => {
    const duration = 1000;
    const steps = 30;
    const increment = value / steps;
    let current = 0;

    const counter = setInterval(() => {
      current += increment;
      if (current >= value) {
        setDisplayValue(value);
        clearInterval(counter);
      } else {
        setDisplayValue(Math.floor(current));
      }
    }, duration / steps);

    return () => clearInterval(counter);
  }, [value]);

  const colorClasses = {
    green: 'bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400',
    blue: 'bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400',
    purple: 'bg-purple-100 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400'
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 transition-all hover:scale-105">
      <div className="flex items-center gap-4">
        <div className={`w-16 h-16 ${colorClasses[color]} rounded-xl flex items-center justify-center`}>
          {icon}
        </div>
        <div className="flex-1">
          <p className="text-gray-600 dark:text-gray-400 text-sm font-medium">{title}</p>
          <p className="text-4xl font-bold text-gray-900 dark:text-white">{displayValue}</p>
        </div>
      </div>
    </div>
  );
}
```

---

## Form Components

Forms with validation, loading states, and error handling.

### Login Form Pattern

```tsx
import { useState } from 'react';
import type { FormEvent } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';

export default function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      const response = await api.login({ username, password });
      login(response);
      navigate('/');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 flex items-center justify-center p-4">
      <div className="bg-gray-900/80 backdrop-blur-sm rounded-2xl p-8 max-w-md w-full shadow-2xl border border-gray-800">
        <h1 className="text-3xl font-bold text-white mb-6 text-center">Login</h1>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label htmlFor="username" className="block text-sm font-medium text-gray-300 mb-2">
              Username
            </label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              placeholder="Enter your username"
              required
              disabled={isLoading}
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-300 mb-2">
              Password
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              placeholder="Enter your password"
              required
              disabled={isLoading}
            />
          </div>

          {error && (
            <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-3 rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
          >
            {isLoading ? 'Logging in...' : 'Login'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <Link to="/register" className="text-purple-400 hover:text-purple-300">
            Don't have an account? Register here
          </Link>
        </div>
      </div>
    </div>
  );
}
```

### Form with Multiple Fields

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
  const [isLoading, setIsLoading] = useState(false);

  const validateForm = (): boolean => {
    const newErrors: Partial<FormData> = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }

    if (!formData.email.includes('@')) {
      newErrors.email = 'Valid email is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();

    if (!validateForm()) return;

    setIsLoading(true);
    try {
      // API call
      await api.createItem(formData);
      // Success handling
    } catch (err) {
      // Error handling
    } finally {
      setIsLoading(false);
    }
  };

  const updateField = (field: keyof FormData, value: string) => {
    setFormData({ ...formData, [field]: value });
    // Clear error when user starts typing
    if (errors[field]) {
      setErrors({ ...errors, [field]: undefined });
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Text Input */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Name
        </label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => updateField('name', e.target.value)}
          className={`w-full px-4 py-2 rounded-lg border ${
            errors.name
              ? 'border-red-500 focus:ring-red-500'
              : 'border-gray-300 dark:border-gray-600 focus:ring-purple-500'
          } bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2`}
        />
        {errors.name && <p className="mt-1 text-sm text-red-500">{errors.name}</p>}
      </div>

      {/* Select Dropdown */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Category
        </label>
        <select
          value={formData.category}
          onChange={(e) => updateField('category', e.target.value)}
          className="w-full px-4 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
        >
          <option value="default">Default</option>
          <option value="premium">Premium</option>
          <option value="custom">Custom</option>
        </select>
      </div>

      {/* Submit Button */}
      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold py-3 rounded-lg transition-all disabled:opacity-50"
      >
        {isLoading ? 'Creating...' : 'Create'}
      </button>
    </form>
  );
}
```

---

## Modal Components

Overlays with close handlers and actions.

### Basic Modal Pattern

```tsx
import type { ReactNode } from 'react';

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
}

export default function Modal({ isOpen, onClose, title, children }: ModalProps) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-50">
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full p-6 relative">
        {/* Close button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>

        {/* Title */}
        {title && (
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            {title}
          </h2>
        )}

        {/* Content */}
        <div className="text-gray-600 dark:text-gray-400">
          {children}
        </div>

        {/* Actions */}
        <div className="mt-6 flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-semibold py-2 px-4 rounded-lg transition-all"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
```

### Confirmation Modal

```tsx
interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmText?: string;
  cancelText?: string;
  isDestructive?: boolean;
}

export default function ConfirmModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  isDestructive = false
}: ConfirmModalProps) {
  if (!isOpen) return null;

  const handleConfirm = () => {
    onConfirm();
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-50">
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full p-6">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
          {title}
        </h2>

        <p className="text-gray-600 dark:text-gray-400 mb-6">
          {message}
        </p>

        <div className="flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-semibold py-2 px-4 rounded-lg transition-all"
          >
            {cancelText}
          </button>
          <button
            onClick={handleConfirm}
            className={`flex-1 font-semibold py-2 px-4 rounded-lg transition-all ${
              isDestructive
                ? 'bg-red-600 hover:bg-red-700 text-white'
                : 'bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white'
            }`}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}
```

---

## Page Components

Full pages with sidebar, loading, and data fetching.

### Page with Data Fetching

```tsx
import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
import type { Routine } from '../types';
import Sidebar from '../components/Sidebar';
import RoutineCard from '../components/RoutineCard';

export default function RoutinesList() {
  const { user } = useAuth();
  const [routines, setRoutines] = useState<Routine[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadRoutines();
  }, []);

  const loadRoutines = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getRoutines();
      setRoutines(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load routines');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen bg-gray-50 dark:bg-gray-900">
      <Sidebar />

      <main className="flex-1 p-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              My Routines
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Manage your training routines
            </p>
          </div>

          {/* Loading */}
          {loading && (
            <div className="text-center py-12">
              <div className="text-gray-600 dark:text-gray-400">Loading...</div>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-4 text-red-400">
              {error}
            </div>
          )}

          {/* Data Grid */}
          {!loading && !error && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {routines.map((routine) => (
                <RoutineCard key={routine.id} routine={routine} />
              ))}
            </div>
          )}

          {/* Empty State */}
          {!loading && !error && routines.length === 0 && (
            <div className="text-center py-12">
              <p className="text-gray-500 dark:text-gray-400 mb-4">
                No routines yet. Create your first one!
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
```

---

## Utility Components

Small reusable components with variants.

### Badge Component

```tsx
interface BadgeProps {
  label: string;
  size?: 'sm' | 'md' | 'lg';
  color?: 'blue' | 'green' | 'purple' | 'red' | 'yellow';
}

export default function Badge({ label, size = 'md', color = 'blue' }: BadgeProps) {
  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-sm px-3 py-1',
    lg: 'text-base px-4 py-1.5'
  };

  const colorClasses = {
    blue: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300',
    green: 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300',
    purple: 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300',
    red: 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300',
    yellow: 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300'
  };

  return (
    <span className={`inline-flex items-center rounded-full font-medium ${sizeClasses[size]} ${colorClasses[color]}`}>
      {label}
    </span>
  );
}
```

---

## Auth Integration

Patterns for authentication.

### Using useAuth Hook

```tsx
import { useAuth } from '../contexts/AuthContext';

export default function ProfilePage() {
  const { user, logout, refreshUser } = useAuth();

  // Check subscription tier
  const isPremium = user?.subscription_tier === 'premium';

  // Access user info
  const username = user?.username;
  const email = user?.email;

  return (
    <div>
      <h1>Welcome, {username}!</h1>
      {isPremium && <span>⭐ Premium User</span>}

      <button onClick={logout}>Logout</button>
    </div>
  );
}
```

### Protected Component

```tsx
import { useAuth } from '../contexts/AuthContext';

export default function PremiumFeature() {
  const { user } = useAuth();

  if (user?.subscription_tier !== 'premium') {
    return (
      <div className="bg-yellow-100 dark:bg-yellow-900/30 p-4 rounded-lg">
        <p>This is a Premium feature. Upgrade to access.</p>
      </div>
    );
  }

  return (
    <div>
      {/* Premium content */}
    </div>
  );
}
```

---

## API Integration

Patterns for API calls.

### Basic API Call

```tsx
import { useState, useEffect } from 'react';
import { api } from '../services/api';
import type { Routine } from '../types';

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

  // Render based on state
  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  return <div>{/* Render data */}</div>;
}
```

### Create/Update API Call

```tsx
const handleCreate = async (formData: RoutineCreate) => {
  try {
    setIsLoading(true);
    setError(null);

    const created = await api.createRoutine(formData);

    // Success - navigate or show toast
    navigate('/');
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Failed to create');
  } finally {
    setIsLoading(false);
  }
};
```

### Delete with Confirmation

```tsx
const handleDelete = async (id: number) => {
  if (!confirm('Are you sure you want to delete this item?')) {
    return;
  }

  try {
    await api.deleteRoutine(id);
    // Refresh list or remove from state
    setData(data.filter(item => item.id !== id));
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Failed to delete');
  }
};
```

---

## State Management

Common state patterns.

### Form State Pattern

```tsx
const [formData, setFormData] = useState({
  field1: '',
  field2: '',
  field3: 'default'
});

const updateField = (field: string, value: string) => {
  setFormData({ ...formData, [field]: value });
};

// In JSX:
<input
  value={formData.field1}
  onChange={(e) => updateField('field1', e.target.value)}
/>
```

### Loading/Error Pattern

```tsx
const [isLoading, setIsLoading] = useState(false);
const [error, setError] = useState<string | null>(null);

try {
  setIsLoading(true);
  setError(null);
  // Do operation
} catch (err) {
  setError(err instanceof Error ? err.message : 'Operation failed');
} finally {
  setIsLoading(false);
}
```

### List State with CRUD

```tsx
const [items, setItems] = useState<Item[]>([]);

// Create
const addItem = (newItem: Item) => {
  setItems([...items, newItem]);
};

// Update
const updateItem = (id: number, updates: Partial<Item>) => {
  setItems(items.map(item =>
    item.id === id ? { ...item, ...updates } : item
  ));
};

// Delete
const deleteItem = (id: number) => {
  setItems(items.filter(item => item.id !== id));
};
```
