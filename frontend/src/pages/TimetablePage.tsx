import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Play, RefreshCw, Download, AlertTriangle, CheckCircle } from 'lucide-react';
import { schedulesApi, missionsApi, mahzorimApi } from '../api/client';
import type { Schedule, GenerateScheduleInput, Violation } from '../api/types';
import TimetableGrid from '../components/TimetableGrid';

function ScheduleSelector({
  schedules,
  selectedId,
  onSelect,
}: {
  schedules: Schedule[];
  selectedId: number | null;
  onSelect: (id: number | null) => void;
}) {
  return (
    <div className="flex items-center gap-4">
      <label className="font-medium text-gray-700">Schedule:</label>
      <select
        value={selectedId || ''}
        onChange={(e) => onSelect(e.target.value ? Number(e.target.value) : null)}
        className="w-64"
      >
        <option value="">Select a schedule...</option>
        {schedules.map((s) => (
          <option key={s.id} value={s.id}>
            {s.name} ({s.status})
          </option>
        ))}
      </select>
    </div>
  );
}

function GenerateForm({
  onGenerate,
  isGenerating,
}: {
  onGenerate: (input: GenerateScheduleInput) => void;
  isGenerating: boolean;
}) {
  const [nbDays, setNbDays] = useState(2);
  const [name, setName] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onGenerate({
      nb_days: nbDays,
      name: name || undefined,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="flex items-end gap-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Days</label>
        <input
          type="number"
          min="1"
          max="7"
          value={nbDays}
          onChange={(e) => setNbDays(Number(e.target.value))}
          className="w-20"
        />
      </div>
      <div className="flex-1">
        <label className="block text-sm font-medium text-gray-700 mb-1">Name (optional)</label>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Schedule name..."
        />
      </div>
      <button
        type="submit"
        disabled={isGenerating}
        className="btn btn-success flex items-center gap-2"
      >
        {isGenerating ? (
          <>
            <RefreshCw className="w-4 h-4 animate-spin" />
            Generating...
          </>
        ) : (
          <>
            <Play className="w-4 h-4" />
            AUTO-COMPLETE
          </>
        )}
      </button>
    </form>
  );
}

function ViolationsPanel({ violations }: { violations: Violation[] }) {
  if (violations.length === 0) {
    return (
      <div className="flex items-center gap-2 text-green-600">
        <CheckCircle className="w-5 h-5" />
        <span>No constraint violations detected</span>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2 text-amber-600">
        <AlertTriangle className="w-5 h-5" />
        <span className="font-medium">{violations.length} violation(s) detected</span>
      </div>
      <ul className="list-disc list-inside text-sm text-gray-600">
        {violations.map((v, idx) => (
          <li key={idx}>
            <span className="badge badge-yellow mr-2">{v.type}</span>
            {v.message}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default function TimetablePage() {
  const queryClient = useQueryClient();
  const [selectedScheduleId, setSelectedScheduleId] = useState<number | null>(null);

  const { data: schedules = [] } = useQuery({
    queryKey: ['schedules'],
    queryFn: schedulesApi.getAll,
  });

  const { data: selectedSchedule } = useQuery({
    queryKey: ['schedule', selectedScheduleId],
    queryFn: () => schedulesApi.get(selectedScheduleId!),
    enabled: !!selectedScheduleId,
  });

  const { data: missions = [] } = useQuery({
    queryKey: ['missions'],
    queryFn: missionsApi.getAll,
  });

  const { data: mahzorim = [] } = useQuery({
    queryKey: ['mahzorim'],
    queryFn: mahzorimApi.getAll,
  });

  const generateMutation = useMutation({
    mutationFn: schedulesApi.generate,
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['schedules'] });
      setSelectedScheduleId(data.schedule.id);
    },
  });

  const violations = selectedSchedule?.data?.violations || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Interactive Timetable</h1>
        <ScheduleSelector
          schedules={schedules}
          selectedId={selectedScheduleId}
          onSelect={setSelectedScheduleId}
        />
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Generate New Schedule</h2>
        <GenerateForm
          onGenerate={(input) => generateMutation.mutate(input)}
          isGenerating={generateMutation.isPending}
        />
        {generateMutation.isError && (
          <div className="mt-4 p-3 bg-red-50 text-red-700 rounded-md">
            Error: {(generateMutation.error as Error).message}
          </div>
        )}
      </div>

      {selectedSchedule && (
        <>
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-lg font-semibold">{selectedSchedule.name}</h2>
                <p className="text-sm text-gray-500">
                  {selectedSchedule.nb_days} days | Status: {selectedSchedule.status}
                </p>
              </div>
              <ViolationsPanel violations={violations} />
            </div>
          </div>

          <div className="card overflow-x-auto">
            <TimetableGrid
              schedule={selectedSchedule}
              missions={missions}
              mahzorim={mahzorim}
            />
          </div>
        </>
      )}

      {!selectedSchedule && schedules.length === 0 && (
        <div className="card text-center py-12 text-gray-500">
          <p className="text-lg mb-2">No schedules yet</p>
          <p>Use the AUTO-COMPLETE button above to generate your first schedule.</p>
        </div>
      )}
    </div>
  );
}
