import { useState } from 'react';
import type { FormEvent } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { api } from '../services/api';
import type { RoutineCreate } from '../types';

export default function CreateRoutine() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [formData, setFormData] = useState<RoutineCreate>({
    nom: '',
    date: new Date().toISOString().split('T')[0],
    sound_type: 'beep',
    volume: 70,
    image_url: '',
    is_public: false
  });
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const validateForm = (): boolean => {
    if (!formData.nom.trim()) {
      setError('Routine name is required');
      return false;
    }
    if (formData.nom.length > 100) {
      setError('Routine name must be less than 100 characters');
      return false;
    }
    return true;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');

    if (!validateForm()) return;

    setIsLoading(true);
    try {
      const created = await api.createRoutine(formData);
      // Success - navigate to the created routine or list
      navigate(`/routines/${created.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create routine');
    } finally {
      setIsLoading(false);
    }
  };

  const updateField = <K extends keyof RoutineCreate>(
    field: K,
    value: RoutineCreate[K]
  ) => {
    setFormData({ ...formData, [field]: value });
    // Clear error when user starts typing
    if (error) setError('');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 flex items-center justify-center p-4">
      <div className="bg-gray-900/80 backdrop-blur-sm rounded-2xl p-8 max-w-md w-full shadow-2xl border border-gray-800">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">
            Create New Routine
          </h1>
          <p className="text-gray-400">
            Design your custom training routine
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Routine Name */}
          <div>
            <label htmlFor="nom" className="block text-sm font-medium text-gray-300 mb-2">
              Routine Name *
            </label>
            <input
              id="nom"
              type="text"
              value={formData.nom}
              onChange={(e) => updateField('nom', e.target.value)}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              placeholder="Enter routine name"
              required
              disabled={isLoading}
              maxLength={100}
            />
          </div>

          {/* Date */}
          <div>
            <label htmlFor="date" className="block text-sm font-medium text-gray-300 mb-2">
              Date
            </label>
            <input
              id="date"
              type="date"
              value={formData.date}
              onChange={(e) => updateField('date', e.target.value)}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              disabled={isLoading}
            />
          </div>

          {/* Sound Type */}
          <div>
            <label htmlFor="sound_type" className="block text-sm font-medium text-gray-300 mb-2">
              Sound Type
            </label>
            <select
              id="sound_type"
              value={formData.sound_type}
              onChange={(e) => updateField('sound_type', e.target.value)}
              className="w-full px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
              disabled={isLoading}
            >
              <option value="beep">Beep</option>
              <option value="bell">Bell</option>
              <option value="chime">Chime</option>
            </select>
          </div>

          {/* Volume */}
          <div>
            <label htmlFor="volume" className="block text-sm font-medium text-gray-300 mb-2">
              Volume: {formData.volume}%
            </label>
            <input
              id="volume"
              type="range"
              min="0"
              max="100"
              value={formData.volume}
              onChange={(e) => updateField('volume', parseInt(e.target.value))}
              className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-purple-600"
              disabled={isLoading}
            />
          </div>

          {/* Public Toggle */}
          <div className="flex items-center gap-3">
            <input
              id="is_public"
              type="checkbox"
              checked={formData.is_public}
              onChange={(e) => updateField('is_public', e.target.checked)}
              className="w-5 h-5 rounded bg-gray-800 border-gray-700 text-purple-600 focus:ring-2 focus:ring-purple-500"
              disabled={isLoading}
            />
            <label htmlFor="is_public" className="text-sm text-gray-300">
              Make this routine public
            </label>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3 text-red-400 text-sm">
              {error}
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold py-3 rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg"
          >
            {isLoading ? 'Creating...' : 'Create Routine'}
          </button>
        </form>

        {/* Back Link */}
        <div className="mt-6 text-center">
          <Link to="/routines" className="text-purple-400 hover:text-purple-300 text-sm">
            ← Back to Routines
          </Link>
        </div>
      </div>
    </div>
  );
}
