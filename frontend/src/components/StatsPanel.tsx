import type { ScheduleStats } from '../api/types';

interface StatsPanelProps {
  stats: ScheduleStats;
  title?: string;
}

export default function StatsPanel({ stats, title = 'Schedule Statistics' }: StatsPanelProps) {
  const mahzorEntries = Object.entries(stats.by_mahzor || {});

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">{title}</h3>

      <div className="space-y-4">
        {/* Total assignments */}
        <div className="flex items-center justify-between p-3 bg-primary-50 rounded-lg">
          <span className="font-medium text-primary-800">Total Assignments</span>
          <span className="text-2xl font-bold text-primary-600">{stats.total_assignments}</span>
        </div>

        {/* Per mahzor stats */}
        {mahzorEntries.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-500 uppercase mb-2">By Unit</h4>
            <div className="space-y-2">
              {mahzorEntries.map(([mahzor, data]) => (
                <div key={mahzor} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                  <div>
                    <span className="font-medium">{mahzor}</span>
                    <span className="text-sm text-gray-500 ml-2">({data.soldiers} soldiers)</span>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold">{data.total_missions} missions</div>
                    <div className="text-sm text-gray-500">
                      Avg: {data.average.toFixed(1)} per soldier
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Fairness indicator */}
        {mahzorEntries.length > 1 && (
          <div>
            <h4 className="text-sm font-medium text-gray-500 uppercase mb-2">Fairness Index</h4>
            {(() => {
              const averages = mahzorEntries.map(([, data]) => data.average);
              const maxAvg = Math.max(...averages);
              const minAvg = Math.min(...averages);
              const fairness = maxAvg > 0 ? (1 - (maxAvg - minAvg) / maxAvg) * 100 : 100;

              return (
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Distribution fairness</span>
                    <span className="font-medium">{fairness.toFixed(0)}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        fairness >= 90 ? 'bg-green-500' : fairness >= 70 ? 'bg-yellow-500' : 'bg-red-500'
                      }`}
                      style={{ width: `${fairness}%` }}
                    />
                  </div>
                  <p className="text-xs text-gray-500">
                    {fairness >= 90
                      ? 'Excellent distribution across units'
                      : fairness >= 70
                      ? 'Good distribution, minor imbalance'
                      : 'Consider rebalancing workload'}
                  </p>
                </div>
              );
            })()}
          </div>
        )}
      </div>
    </div>
  );
}
