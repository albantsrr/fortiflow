# TailwindCSS Conventions

FortiFlow-specific TailwindCSS patterns and conventions.

## Table of Contents

1. [Color Scheme](#color-scheme)
2. [Dark Mode](#dark-mode)
3. [Gradients](#gradients)
4. [Hover Effects](#hover-effects)
5. [Transitions](#transitions)
6. [Shadows](#shadows)
7. [Layout Patterns](#layout-patterns)
8. [Responsive Design](#responsive-design)

---

## Color Scheme

### Brand Colors

```js
// tailwind.config.js
colors: {
  fortiflow: {
    primary: '#6366f1',   // Indigo-500
    secondary: '#8b5cf6',  // Purple-500
    dark: '#1e1b4b',      // Indigo-950
    light: '#e0e7ff',     // Indigo-100
  }
}
```

### Usage Patterns

**Primary Actions:**
```tsx
className="bg-gradient-to-r from-indigo-600 to-purple-600"
className="bg-gradient-to-r from-purple-600 to-pink-600"
```

**Secondary Actions:**
```tsx
className="bg-gray-200 dark:bg-gray-700"
```

**Destructive Actions:**
```tsx
className="bg-red-600 hover:bg-red-700"
```

**Success States:**
```tsx
className="bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300"
```

**Error States:**
```tsx
className="bg-red-500/10 border border-red-500/50 text-red-400"
```

---

## Dark Mode

FortiFlow uses **class-based dark mode**. Always provide dark mode variants.

### Background Colors

```tsx
// Page backgrounds
className="bg-gray-50 dark:bg-gray-900"

// Card backgrounds
className="bg-white dark:bg-gray-800"

// Input backgrounds
className="bg-gray-800 dark:bg-gray-700"

// Hover backgrounds
className="hover:bg-gray-100 dark:hover:bg-gray-700"
```

### Text Colors

```tsx
// Headings
className="text-gray-900 dark:text-white"

// Body text
className="text-gray-700 dark:text-gray-300"

// Muted text
className="text-gray-600 dark:text-gray-400"

// Placeholder text
className="placeholder-gray-500 dark:placeholder-gray-400"
```

### Border Colors

```tsx
// Default borders
className="border border-gray-200 dark:border-gray-700"

// Input borders
className="border border-gray-300 dark:border-gray-600"

// Focus borders
className="focus:border-purple-500 dark:focus:border-purple-400"
```

### Complete Dark Mode Example

```tsx
<div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg p-4">
  <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
    Title
  </h2>
  <p className="text-gray-600 dark:text-gray-400">
    Description text
  </p>
  <button className="bg-indigo-600 hover:bg-indigo-700 dark:bg-indigo-500 dark:hover:bg-indigo-600 text-white">
    Action
  </button>
</div>
```

---

## Gradients

FortiFlow uses gradients extensively for visual appeal.

### Background Gradients

**Full Page:**
```tsx
className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900"
```

**Card Headers:**
```tsx
className="bg-gradient-to-br from-indigo-500 to-purple-600"
```

**Subtle Overlays:**
```tsx
className="bg-gradient-to-t from-black/50 to-transparent"
```

### Button Gradients

**Primary:**
```tsx
className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700"
```

**Secondary:**
```tsx
className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700"
```

**Success:**
```tsx
className="bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700"
```

---

## Hover Effects

### Scale Transform

```tsx
// Cards
className="hover:scale-105 transition-transform duration-300"

// Small elements
className="hover:scale-110 transition-transform duration-200"

// Images
className="group-hover:scale-110 transition-transform duration-300"
```

### Shadow Effects

```tsx
// Cards
className="shadow-md hover:shadow-xl transition-shadow duration-300"

// Buttons
className="shadow-lg hover:shadow-xl transition-shadow"

// Floating effect
className="hover:shadow-2xl hover:-translate-y-1 transition-all duration-300"
```

### Opacity Effects

```tsx
// Buttons
className="hover:opacity-90 transition-opacity"

// Icons
className="hover:opacity-70 transition-opacity"
```

### Color Changes

```tsx
// Links
className="text-purple-400 hover:text-purple-300 transition-colors"

// Buttons
className="bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 transition-colors"
```

---

## Transitions

Always use transitions for smooth interactions.

### Standard Transitions

```tsx
// All properties
className="transition-all duration-300"

// Specific properties
className="transition-colors duration-200"
className="transition-transform duration-300"
className="transition-shadow duration-300"
```

### Timing Functions

```tsx
// Default (ease)
className="transition-all duration-300"

// Ease-in-out
className="transition-all duration-300 ease-in-out"

// Custom curve
className="transition-all duration-300 ease-out"
```

### Complete Hover Example

```tsx
<div className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl hover:scale-105 transition-all duration-300">
  {/* Card content */}
</div>
```

---

## Shadows

### Card Shadows

```tsx
// Default
className="shadow-md"

// Hover state
className="shadow-lg hover:shadow-xl"

// Prominent
className="shadow-2xl"
```

### Colored Shadows

```tsx
// Purple glow
className="shadow-lg hover:shadow-purple-500/50"

// Blue glow
className="shadow-lg hover:shadow-blue-500/30"
```

### Inner Shadows

```tsx
className="shadow-inner"
```

---

## Layout Patterns

### Page Layout

```tsx
<div className="flex min-h-screen bg-gray-50 dark:bg-gray-900">
  {/* Sidebar */}
  <Sidebar />

  {/* Main content */}
  <main className="flex-1 p-8">
    <div className="max-w-7xl mx-auto">
      {/* Content */}
    </div>
  </main>
</div>
```

### Grid Layouts

```tsx
// Responsive grid
className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"

// Auto-fit grid
className="grid grid-cols-[repeat(auto-fit,minmax(300px,1fr))] gap-6"
```

### Flex Layouts

```tsx
// Center content
className="flex items-center justify-center"

// Space between
className="flex items-center justify-between"

// Column with gap
className="flex flex-col gap-4"
```

### Centering

```tsx
// Full page center
className="min-h-screen flex items-center justify-center"

// Horizontal center
className="mx-auto max-w-7xl"
```

---

## Responsive Design

### Breakpoints

- `sm:` - 640px
- `md:` - 768px
- `lg:` - 1024px
- `xl:` - 1280px
- `2xl:` - 1536px

### Common Patterns

**Responsive Padding:**
```tsx
className="p-4 md:p-6 lg:p-8"
```

**Responsive Text:**
```tsx
className="text-2xl md:text-3xl lg:text-4xl"
```

**Responsive Grid:**
```tsx
className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4"
```

**Hide on Mobile:**
```tsx
className="hidden md:block"
```

**Show on Mobile Only:**
```tsx
className="block md:hidden"
```

---

## Common Component Classes

### Cards

```tsx
className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden"
```

### Buttons

**Primary:**
```tsx
className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 shadow-lg"
```

**Secondary:**
```tsx
className="bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-semibold py-2 px-4 rounded-lg transition-all"
```

**Icon Button:**
```tsx
className="p-2 text-gray-600 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
```

### Inputs

```tsx
className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
```

### Badges

```tsx
className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300"
```

### Error Messages

```tsx
className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm"
```

---

## Animation Classes

### Custom Animations

Add to global CSS or component:

```css
@keyframes slide-in-right {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.animate-slide-in-right {
  animation: slide-in-right 0.3s ease-out;
}
```

### Usage

```tsx
className="animate-slide-in-right"
className="animate-pulse"
className="animate-spin"
className="animate-bounce"
```

---

## Best Practices

1. **Always provide dark mode variants** for backgrounds, text, and borders
2. **Use transitions** on interactive elements (buttons, cards, links)
3. **Use gradients** for primary actions and visual interest
4. **Use hover effects** to indicate interactivity
5. **Use semantic spacing** (p-4, p-6, p-8 instead of p-5, p-7)
6. **Use rounded-lg or rounded-xl** for modern look (avoid rounded-sm)
7. **Use shadow-md and shadow-lg** for depth
8. **Mobile-first approach** - base classes for mobile, use md:/lg: for larger screens
9. **Consistent color palette** - stick to indigo/purple/pink gradients
10. **Use group-hover** for parent-child hover interactions

---

## Quick Reference

**Card:**
```tsx
className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl transition-all p-6"
```

**Button:**
```tsx
className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-semibold py-3 px-6 rounded-lg transition-all shadow-lg"
```

**Input:**
```tsx
className="w-full px-4 py-3 rounded-lg bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 focus:outline-none focus:ring-2 focus:ring-purple-500"
```

**Text:**
```tsx
// Heading
className="text-2xl font-bold text-gray-900 dark:text-white"

// Body
className="text-gray-600 dark:text-gray-400"
```
