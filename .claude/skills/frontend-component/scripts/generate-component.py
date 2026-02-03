#!/usr/bin/env python3
"""
FortiFlow Frontend Component Generator

Generates React TypeScript components following FortiFlow conventions:
- TypeScript with verbatimModuleSyntax
- TailwindCSS with dark mode
- Auth integration patterns
- API integration patterns
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Optional

# Component type templates
TEMPLATES = {
    'card': '''import type {{ {type_import} }} from '../types';

interface {name}Props {{
  data: {type_name};
  onAction?: (id: number) => void;
}}

export default function {name}({{ data, onAction }}: {name}Props) {{
  return (
    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group">
      {/* Image Header */}
      <div className="h-48 w-full overflow-hidden bg-gradient-to-br from-indigo-500 to-purple-600 relative">
        <img
          src={{data.image_url || '/default_image.jpg'}}
          alt={{data.nom}}
          className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
          onError={{(e) => {{
            (e.target as HTMLImageElement).src = '/default_image.jpg';
          }}}}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
      </div>

      {/* Content */}
      <div className="p-6 space-y-4">
        <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
          {{data.nom}}
        </h3>

        {/* Action Button */}
        {{onAction && (
          <button
            onClick={{() => onAction(data.id!)}}
            className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-bold py-3 rounded-lg transition-all duration-200 shadow-lg"
          >
            Action
          </button>
        )}}
      </div>
    </div>
  );
}}
''',

    'form': '''import {{ useState }} from 'react';
import type {{ FormEvent }} from 'react';
import {{ useNavigate }} from 'react-router-dom';{auth_import}
import {{ api }} from '../services/api';
import type {{ {type_import} }} from '../types';

export default function {name}() {{
  const navigate = useNavigate();{auth_hook}
  const [formData, setFormData] = useState<{type_name}>({{
    // TODO: Add form fields
  }});
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {{
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {{
      // TODO: Add validation
      const result = await api.{api_method}(formData);
      // Success - navigate or show success message
      navigate('/success');
    }} catch (err) {{
      setError(err instanceof Error ? err.message : 'Operation failed');
    }} finally {{
      setIsLoading(false);
    }}
  }};

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 flex items-center justify-center p-4">
      <div className="bg-gray-900/80 backdrop-blur-sm rounded-2xl p-8 max-w-md w-full shadow-2xl border border-gray-800">
        <h1 className="text-3xl font-bold text-white mb-6 text-center">
          {display_name}
        </h1>

        <form onSubmit={{handleSubmit}} className="space-y-6">
          {/* TODO: Add form fields */}
          <div>
            <label htmlFor="field" className="block text-sm font-medium text-gray-300 mb-2">
              Field Label
            </label>
            <input
              id="field"
              type="text"
              value={{formData.field || ''}}
              onChange={{(e) => setFormData({{ ...formData, field: e.target.value }})}}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              placeholder="Enter value"
              required
              disabled={{isLoading}}
            />
          </div>

          {{error && (
            <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm">
              {{error}}
            </div>
          )}}

          <button
            type="submit"
            disabled={{isLoading}}
            className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-3 rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
          >
            {{isLoading ? 'Processing...' : 'Submit'}}
          </button>
        </form>
      </div>
    </div>
  );
}}
''',

    'modal': '''import type {{ ReactNode }} from 'react';

interface {name}Props {{
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: ReactNode;
}}

export default function {name}({{ isOpen, onClose, title, children }}: {name}Props) {{
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black bg-opacity-50">
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full p-6 relative">
        {/* Close button */}
        <button
          onClick={{onClose}}
          className="absolute top-4 right-4 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={{2}} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>

        {/* Title */}
        {{title && (
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white text-center mb-4">
            {{title}}
          </h2>
        )}}

        {/* Content */}
        <div className="text-gray-600 dark:text-gray-400">
          {{children}}
        </div>

        {/* Actions */}
        <div className="mt-6 flex gap-3">
          <button
            onClick={{onClose}}
            className="flex-1 bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 font-semibold py-2 px-4 rounded-lg transition-all"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}}
''',

    'page': '''import {{ useState, useEffect }} from 'react';
import {{ Link }} from 'react-router-dom';{auth_import}
import {{ api }} from '../services/api';
import type {{ {type_import} }} from '../types';
import Sidebar from '../components/Sidebar';

export default function {name}() {{{auth_hook}
  const [data, setData] = useState<{type_name}[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {{
    loadData();
  }}, []);

  const loadData = async () => {{
    try {{
      setLoading(true);
      setError(null);
      const result = await api.{api_method}();
      setData(result);
    }} catch (err) {{
      setError(err instanceof Error ? err.message : 'Failed to load data');
    }} finally {{
      setLoading(false);
    }}
  }};

  return (
    <div className="flex min-h-screen bg-gray-50 dark:bg-gray-900">
      <Sidebar />

      <main className="flex-1 p-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
              {display_name}
            </h1>
            <p className="text-gray-600 dark:text-gray-400">
              Description of this page
            </p>
          </div>

          {/* Loading State */}
          {{loading && (
            <div className="text-center py-12">
              <div className="text-gray-600 dark:text-gray-400">Loading...</div>
            </div>
          )}}

          {/* Error State */}
          {{error && (
            <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-4 text-red-400">
              {{error}}
            </div>
          )}}

          {/* Data Display */}
          {{!loading && !error && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {{data.map((item) => (
                <div
                  key={{item.id}}
                  className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6"
                >
                  <h3 className="text-xl font-bold text-gray-900 dark:text-white">
                    {{item.nom}}
                  </h3>
                </div>
              ))}}
            </div>
          )}}
        </div>
      </main>
    </div>
  );
}}
''',

    'utility': '''interface {name}Props {{
  value: string | number;
  size?: 'sm' | 'md' | 'lg';
  color?: 'blue' | 'green' | 'purple' | 'red';
}}

export default function {name}({{ value, size = 'md', color = 'blue' }}: {name}Props) {{
  const sizeClasses = {{
    sm: 'text-xs px-2 py-0.5',
    md: 'text-sm px-3 py-1',
    lg: 'text-base px-4 py-1.5'
  }};

  const colorClasses = {{
    blue: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300',
    green: 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300',
    purple: 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300',
    red: 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300'
  }};

  return (
    <span className={{`inline-flex items-center gap-1.5 rounded-full font-medium ${{sizeClasses[size]}} ${{colorClasses[color]}}`}}>
      {{value}}
    </span>
  );
}}
'''
}


def generate_component(
    name: str,
    component_type: str,
    output_dir: str,
    with_auth: bool = False,
    premium: bool = False,
    type_name: Optional[str] = None,
    api_method: Optional[str] = None
) -> str:
    """Generate a React component file."""

    # Determine output path
    if component_type == 'page':
        output_path = Path(output_dir) / 'src' / 'pages' / f'{name}.tsx'
    else:
        output_path = Path(output_dir) / 'src' / 'components' / f'{name}.tsx'

    # Get template
    template = TEMPLATES.get(component_type)
    if not template:
        raise ValueError(f"Unknown component type: {component_type}")

    # Prepare template variables
    auth_import = "\nimport { useAuth } from '../contexts/AuthContext';" if with_auth else ""
    auth_hook = "\n  const { user } = useAuth();" if with_auth else ""

    # Type handling
    if not type_name:
        type_name = name.replace('Page', '').replace('Card', '').replace('Modal', '')

    type_import = type_name if component_type in ['card', 'page'] else 'any'

    # API method
    if not api_method:
        api_method = f"get{type_name}s" if component_type == 'page' else f"create{type_name}"

    # Format component
    content = template.format(
        name=name,
        type_name=type_name,
        type_import=type_import,
        auth_import=auth_import,
        auth_hook=auth_hook,
        api_method=api_method,
        display_name=name.replace('Page', '').replace('Card', '').replace('Modal', '')
    )

    # Create directory if needed
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write file
    output_path.write_text(content)

    return str(output_path)


def main():
    parser = argparse.ArgumentParser(
        description='Generate FortiFlow React components',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Generate a card component
  python generate-component.py RoutineCard --type card --data-type Routine

  # Generate a form page with auth
  python generate-component.py CreatePost --type form --with-auth

  # Generate a page with data fetching
  python generate-component.py Dashboard --type page --with-auth --api-method getDashboardStats

  # Generate a modal
  python generate-component.py ConfirmModal --type modal

  # Generate a utility component
  python generate-component.py StatusBadge --type utility
        '''
    )

    parser.add_argument('name', help='Component name (PascalCase)')
    parser.add_argument(
        '--type',
        choices=['card', 'form', 'modal', 'page', 'utility'],
        default='card',
        help='Component type'
    )
    parser.add_argument(
        '--output-dir',
        default='frontend',
        help='Output directory (default: frontend)'
    )
    parser.add_argument(
        '--with-auth',
        action='store_true',
        help='Include authentication integration'
    )
    parser.add_argument(
        '--premium',
        action='store_true',
        help='Mark as premium feature'
    )
    parser.add_argument(
        '--data-type',
        help='TypeScript type name for data (e.g., Routine, User)'
    )
    parser.add_argument(
        '--api-method',
        help='API method to call (e.g., getRoutines, createPost)'
    )

    args = parser.parse_args()

    # Validate component name
    if not args.name[0].isupper():
        print("Error: Component name must be PascalCase (start with uppercase)")
        sys.exit(1)

    try:
        output_path = generate_component(
            name=args.name,
            component_type=args.type,
            output_dir=args.output_dir,
            with_auth=args.with_auth,
            premium=args.premium,
            type_name=args.data_type,
            api_method=args.api_method
        )

        print(f"✅ Component generated: {output_path}")
        print(f"\nNext steps:")
        print(f"1. Review and customize the generated component")
        print(f"2. Add the component to your page/route")
        if args.type == 'page':
            print(f"3. Add route in App.tsx: <Route path='/path' element={{<{args.name} />}} />")
        print(f"4. Import and use: import {args.name} from './components/{args.name}';")

    except Exception as e:
        print(f"❌ Error generating component: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
