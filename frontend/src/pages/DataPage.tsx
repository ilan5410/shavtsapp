import { useQuery } from '@tanstack/react-query';
import { Users, Calendar, Shield, ClipboardList } from 'lucide-react';
import { statsApi, schedulesApi } from '../api/client';
import StatsPanel from '../components/StatsPanel';

function StatCard({
  title,
  value,
  icon: Icon,
  color,
}: {
  title: string;
  value: number | string;
  icon: React.ElementType;
  color: string;
}) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
      <div>
        <p className="text-sm text-gray-500">{title}</p>
        <p className="text-2xl font-bold">{value}</p>
      </div>
    </div>
  );
}

function SoldierTypeChart({ data }: { data: Record<string, number> }) {
  const total = Object.values(data).reduce((a, b) => a + b, 0);
  const colors: Record<string, string> = {
    hapash: 'bg-blue-500',
    mefaked: 'bg-purple-500',
    nahag: 'bg-green-500',
    hamal: 'bg-orange-500',
  };

  const labels: Record<string, string> = {
    hapash: 'Regular Soldiers',
    mefaked: 'Commanders',
    nahag: 'Drivers',
    hamal: 'Radio Operators',
  };

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Soldiers by Type</h3>
      <div className="space-y-3">
        {Object.entries(data).map(([type, count]) => (
          <div key={type}>
            <div className="flex justify-between text-sm mb-1">
              <span>{labels[type] || type}</span>
              <span className="font-medium">{count}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className={`${colors[type] || 'bg-gray-500'} h-2 rounded-full transition-all`}
                style={{ width: `${total > 0 ? (count / total) * 100 : 0}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function SoldiersByMahzorChart({ data }: { data: Record<string, number> }) {
  const max = Math.max(...Object.values(data), 1);

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Soldiers by Unit</h3>
      <div className="space-y-3">
        {Object.entries(data).map(([mahzor, count]) => (
          <div key={mahzor}>
            <div className="flex justify-between text-sm mb-1">
              <span>{mahzor}</span>
              <span className="font-medium">{count}</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-primary-500 h-2 rounded-full transition-all"
                style={{ width: `${(count / max) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function ScheduleHistory() {
  const { data: schedules = [], isLoading } = useQuery({
    queryKey: ['schedules'],
    queryFn: schedulesApi.getAll,
  });

  if (isLoading) {
    return <div className="card">Loading schedules...</div>;
  }

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Recent Schedules</h3>
      {schedules.length === 0 ? (
        <p className="text-gray-500">No schedules generated yet.</p>
      ) : (
        <div className="space-y-2">
          {schedules.slice(0, 5).map((schedule) => (
            <div
              key={schedule.id}
              className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
            >
              <div>
                <p className="font-medium">{schedule.name}</p>
                <p className="text-sm text-gray-500">
                  {new Date(schedule.created_at).toLocaleDateString()} | {schedule.nb_days} days
                </p>
              </div>
              <span
                className={`badge ${
                  schedule.status === 'generated'
                    ? 'badge-green'
                    : schedule.status === 'finalized'
                    ? 'badge-blue'
                    : 'badge-gray'
                }`}
              >
                {schedule.status}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default function DataPage() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['stats'],
    queryFn: statsApi.get,
  });

  const { data: schedules = [] } = useQuery({
    queryKey: ['schedules'],
    queryFn: schedulesApi.getAll,
  });

  // Get the most recent generated schedule for detailed stats
  const latestSchedule = schedules.find((s) => s.status === 'generated');

  const { data: scheduleDetails } = useQuery({
    queryKey: ['schedule', latestSchedule?.id],
    queryFn: () => schedulesApi.get(latestSchedule!.id),
    enabled: !!latestSchedule,
  });

  if (isLoading) {
    return <div className="text-center py-8">Loading statistics...</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Data & Statistics</h1>

      {/* Overview Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Missions"
          value={stats?.missions || 0}
          icon={ClipboardList}
          color="bg-blue-500"
        />
        <StatCard
          title="Units"
          value={stats?.mahzorim || 0}
          icon={Shield}
          color="bg-purple-500"
        />
        <StatCard
          title="Soldiers"
          value={stats?.soldiers || 0}
          icon={Users}
          color="bg-green-500"
        />
        <StatCard
          title="Schedules"
          value={stats?.schedules || 0}
          icon={Calendar}
          color="bg-orange-500"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {stats?.soldiers_by_type && Object.keys(stats.soldiers_by_type).length > 0 && (
          <SoldierTypeChart data={stats.soldiers_by_type} />
        )}
        {stats?.soldiers_by_mahzor && Object.keys(stats.soldiers_by_mahzor).length > 0 && (
          <SoldiersByMahzorChart data={stats.soldiers_by_mahzor} />
        )}
      </div>

      {/* Schedule Details */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ScheduleHistory />
        {scheduleDetails?.data?.stats && (
          <StatsPanel stats={scheduleDetails.data.stats} title="Latest Schedule Stats" />
        )}
      </div>

      {/* Per-soldier stats from latest schedule */}
      {scheduleDetails?.data?.stats?.by_soldier && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Assignments per Soldier (Latest Schedule)</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-2">
            {Object.entries(scheduleDetails.data.stats.by_soldier)
              .sort(([, a], [, b]) => b - a)
              .map(([soldier, count]) => (
                <div
                  key={soldier}
                  className="flex items-center justify-between p-2 bg-gray-50 rounded"
                >
                  <span className="text-sm truncate">{soldier}</span>
                  <span className="badge badge-blue ml-2">{count}</span>
                </div>
              ))}
          </div>
        </div>
      )}
    </div>
  );
}
