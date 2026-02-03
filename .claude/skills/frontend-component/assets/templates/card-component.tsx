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

        {/* Floating Badge */}
        <div className="absolute top-4 right-4">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-medium bg-white/90 dark:bg-gray-800/90 text-gray-900 dark:text-white backdrop-blur-sm">
            ⭐ Featured
          </span>
        </div>
      </div>

      {/* Content */}
      <div className="p-6 space-y-4">
        <div>
          <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            {routine.nom}
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Created on {new Date(routine.date).toLocaleDateString()}
          </p>
        </div>

        {/* Metadata */}
        <div className="flex items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
          <span className="flex items-center gap-1">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {routine.duree ? `${routine.duree}s` : 'N/A'}
          </span>
          {routine.author_name && (
            <span className="flex items-center gap-1">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
              {routine.author_name}
            </span>
          )}
        </div>

        {/* Action Button */}
        {onAction && (
          <button
            onClick={() => onAction(routine.id!)}
            className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white font-bold py-3 rounded-lg transition-all duration-200 shadow-lg hover:shadow-xl"
          >
            Start Training
          </button>
        )}
      </div>
    </div>
  );
}
