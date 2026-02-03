interface BadgeProps {
  label: string | number;
  size?: 'sm' | 'md' | 'lg';
  color?: 'blue' | 'green' | 'purple' | 'red' | 'yellow' | 'gray';
  icon?: React.ReactNode;
  onClick?: () => void;
}

export default function Badge({
  label,
  size = 'md',
  color = 'blue',
  icon,
  onClick
}: BadgeProps) {
  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-sm px-3 py-1',
    lg: 'text-base px-4 py-1.5'
  };

  const colorClasses = {
    blue: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800',
    green: 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300 border-green-200 dark:border-green-800',
    purple: 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 border-purple-200 dark:border-purple-800',
    red: 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 border-red-200 dark:border-red-800',
    yellow: 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300 border-yellow-200 dark:border-yellow-800',
    gray: 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 border-gray-200 dark:border-gray-700'
  };

  const baseClasses = `inline-flex items-center gap-1.5 rounded-full font-medium border transition-all ${sizeClasses[size]} ${colorClasses[color]}`;
  const clickableClasses = onClick
    ? 'cursor-pointer hover:opacity-80 hover:scale-105 active:scale-95'
    : '';

  const Component = onClick ? 'button' : 'span';

  return (
    <Component
      onClick={onClick}
      className={`${baseClasses} ${clickableClasses}`}
      type={onClick ? 'button' : undefined}
    >
      {icon && <span className="flex items-center">{icon}</span>}
      <span>{label}</span>
    </Component>
  );
}

// Usage Examples:
/*
// Basic badge
<Badge label="New" color="green" />

// With icon
<Badge
  label="Premium"
  color="purple"
  icon={<svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
    <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
  </svg>}
/>

// Clickable badge
<Badge
  label="Remove"
  color="red"
  size="sm"
  onClick={() => console.log('Badge clicked')}
/>

// With different sizes
<Badge label="Small" size="sm" color="blue" />
<Badge label="Medium" size="md" color="green" />
<Badge label="Large" size="lg" color="purple" />

// Status badges
<Badge label="Active" color="green" />
<Badge label="Pending" color="yellow" />
<Badge label="Inactive" color="gray" />
<Badge label="Error" color="red" />
*/
