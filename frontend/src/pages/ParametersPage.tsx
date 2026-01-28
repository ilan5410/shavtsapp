import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { ChevronRight, ChevronLeft, Plus, Trash2, Save } from 'lucide-react';
import { missionsApi, mahzorimApi, soldiersApi, unavailabilitiesApi } from '../api/client';
import type { Mission, MissionInput, Mahzor, Soldier, SoldierInput, UnavailabilityInput } from '../api/types';
import MissionTable from '../components/MissionTable';
import SoldierTable from '../components/SoldierTable';

type Step = 1 | 2 | 3;

const STEPS = [
  { num: 1, title: 'Missions', description: 'Define duty types and requirements' },
  { num: 2, title: 'Soldiers', description: 'Add personnel by unit' },
  { num: 3, title: 'Unavailabilities', description: 'Specify when soldiers cannot work' },
];

function StepIndicator({ currentStep, onStepClick }: { currentStep: Step; onStepClick: (step: Step) => void }) {
  return (
    <div className="flex items-center justify-center mb-8">
      {STEPS.map((step, idx) => (
        <div key={step.num} className="flex items-center">
          <button
            onClick={() => onStepClick(step.num as Step)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-colors ${
              currentStep === step.num
                ? 'bg-primary-600 text-white'
                : currentStep > step.num
                ? 'bg-green-100 text-green-800'
                : 'bg-gray-100 text-gray-600'
            }`}
          >
            <span className="w-6 h-6 rounded-full bg-white/20 flex items-center justify-center text-sm font-bold">
              {step.num}
            </span>
            <span className="font-medium">{step.title}</span>
          </button>
          {idx < STEPS.length - 1 && (
            <ChevronRight className="w-5 h-5 mx-2 text-gray-400" />
          )}
        </div>
      ))}
    </div>
  );
}

function Step1Missions() {
  const queryClient = useQueryClient();
  const { data: missions = [], isLoading } = useQuery({
    queryKey: ['missions'],
    queryFn: missionsApi.getAll,
  });

  const createMutation = useMutation({
    mutationFn: missionsApi.create,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['missions'] }),
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<MissionInput> }) =>
      missionsApi.update(id, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['missions'] }),
  });

  const deleteMutation = useMutation({
    mutationFn: missionsApi.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['missions'] }),
  });

  const handleAdd = () => {
    createMutation.mutate({
      name: `Mission ${missions.length + 1}`,
      duration: 4,
      night_ops: true,
      min_rest: 4,
      nb_hapashim: 1,
      nb_mefakdim: 0,
      nb_nahagim: 0,
      nb_hamalistim: 0,
      same_mahzor: true,
    });
  };

  if (isLoading) {
    return <div className="text-center py-8">Loading missions...</div>;
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold">Missions</h2>
        <button onClick={handleAdd} className="btn btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Add Mission
        </button>
      </div>
      <MissionTable
        missions={missions}
        onUpdate={(id, data) => updateMutation.mutate({ id, data })}
        onDelete={(id) => deleteMutation.mutate(id)}
      />
    </div>
  );
}

function Step2Soldiers() {
  const queryClient = useQueryClient();
  const [newMahzorName, setNewMahzorName] = useState('');

  const { data: mahzorim = [], isLoading } = useQuery({
    queryKey: ['mahzorim'],
    queryFn: mahzorimApi.getAll,
  });

  const createMahzorMutation = useMutation({
    mutationFn: mahzorimApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['mahzorim'] });
      setNewMahzorName('');
    },
  });

  const deleteMahzorMutation = useMutation({
    mutationFn: mahzorimApi.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mahzorim'] }),
  });

  const addSoldierMutation = useMutation({
    mutationFn: ({ mahzorId, soldier }: { mahzorId: number; soldier: SoldierInput }) =>
      mahzorimApi.addSoldier(mahzorId, soldier),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mahzorim'] }),
  });

  const deleteSoldierMutation = useMutation({
    mutationFn: soldiersApi.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mahzorim'] }),
  });

  const handleAddMahzor = () => {
    if (newMahzorName.trim()) {
      createMahzorMutation.mutate(newMahzorName.trim());
    }
  };

  if (isLoading) {
    return <div className="text-center py-8">Loading soldiers...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="flex items-center gap-4 mb-4">
          <input
            type="text"
            placeholder="New unit name (e.g., Mahzor 1)"
            value={newMahzorName}
            onChange={(e) => setNewMahzorName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAddMahzor()}
            className="flex-1"
          />
          <button onClick={handleAddMahzor} className="btn btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            Add Unit
          </button>
        </div>
      </div>

      {mahzorim.length === 0 ? (
        <div className="card text-center py-8 text-gray-500">
          No units defined yet. Add a unit above to get started.
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {mahzorim.map((mahzor) => (
            <SoldierTable
              key={mahzor.id}
              mahzor={mahzor}
              onAddSoldier={(soldier) => addSoldierMutation.mutate({ mahzorId: mahzor.id, soldier })}
              onDeleteSoldier={(id) => deleteSoldierMutation.mutate(id)}
              onDeleteMahzor={() => deleteMahzorMutation.mutate(mahzor.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}

function Step3Unavailabilities() {
  const queryClient = useQueryClient();
  const [newUnavail, setNewUnavail] = useState<Partial<UnavailabilityInput>>({
    day: 1,
    start_hour: 8,
    end_hour: 20,
  });

  const { data: soldiers = [] } = useQuery({
    queryKey: ['soldiers'],
    queryFn: soldiersApi.getAll,
  });

  const { data: unavailabilities = [], isLoading } = useQuery({
    queryKey: ['unavailabilities'],
    queryFn: unavailabilitiesApi.getAll,
  });

  const createMutation = useMutation({
    mutationFn: unavailabilitiesApi.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['unavailabilities'] });
      setNewUnavail({ day: 1, start_hour: 8, end_hour: 20 });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: unavailabilitiesApi.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['unavailabilities'] }),
  });

  const clearMutation = useMutation({
    mutationFn: unavailabilitiesApi.clear,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['unavailabilities'] }),
  });

  const handleAdd = () => {
    if (newUnavail.soldier_id && newUnavail.day && newUnavail.start_hour !== undefined && newUnavail.end_hour !== undefined) {
      createMutation.mutate(newUnavail as UnavailabilityInput);
    }
  };

  if (isLoading) {
    return <div className="text-center py-8">Loading unavailabilities...</div>;
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold">Unavailabilities</h2>
        {unavailabilities.length > 0 && (
          <button onClick={() => clearMutation.mutate()} className="btn btn-danger flex items-center gap-2">
            <Trash2 className="w-4 h-4" />
            Clear All
          </button>
        )}
      </div>

      <div className="grid grid-cols-5 gap-4 mb-4 p-4 bg-gray-50 rounded-lg">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Soldier</label>
          <select
            value={newUnavail.soldier_id || ''}
            onChange={(e) => setNewUnavail({ ...newUnavail, soldier_id: Number(e.target.value) })}
          >
            <option value="">Select soldier...</option>
            {soldiers.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name} ({s.mahzor_name})
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Day</label>
          <input
            type="number"
            min="1"
            max="7"
            value={newUnavail.day || 1}
            onChange={(e) => setNewUnavail({ ...newUnavail, day: Number(e.target.value) })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Start Hour</label>
          <input
            type="number"
            min="0"
            max="23"
            value={newUnavail.start_hour || 0}
            onChange={(e) => setNewUnavail({ ...newUnavail, start_hour: Number(e.target.value) })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">End Hour</label>
          <input
            type="number"
            min="0"
            max="23"
            value={newUnavail.end_hour || 0}
            onChange={(e) => setNewUnavail({ ...newUnavail, end_hour: Number(e.target.value) })}
          />
        </div>
        <div className="flex items-end">
          <button onClick={handleAdd} className="btn btn-primary w-full flex items-center justify-center gap-2">
            <Plus className="w-4 h-4" />
            Add
          </button>
        </div>
      </div>

      {unavailabilities.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          No unavailabilities defined. Add unavailabilities above when soldiers cannot work.
        </div>
      ) : (
        <table className="w-full table-grid">
          <thead>
            <tr>
              <th>Soldier</th>
              <th>Day</th>
              <th>Hours</th>
              <th className="w-20">Actions</th>
            </tr>
          </thead>
          <tbody>
            {unavailabilities.map((u) => (
              <tr key={u.id}>
                <td>{u.soldier_name}</td>
                <td>Day {u.day}</td>
                <td>{String(u.start_hour).padStart(2, '0')}:00 - {String(u.end_hour).padStart(2, '0')}:00</td>
                <td>
                  <button
                    onClick={() => deleteMutation.mutate(u.id)}
                    className="text-red-600 hover:text-red-800"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default function ParametersPage() {
  const [currentStep, setCurrentStep] = useState<Step>(1);

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Parameters</h1>

      <StepIndicator currentStep={currentStep} onStepClick={setCurrentStep} />

      {currentStep === 1 && <Step1Missions />}
      {currentStep === 2 && <Step2Soldiers />}
      {currentStep === 3 && <Step3Unavailabilities />}

      <div className="flex justify-between mt-6">
        <button
          onClick={() => setCurrentStep((s) => Math.max(1, s - 1) as Step)}
          disabled={currentStep === 1}
          className="btn btn-secondary flex items-center gap-2 disabled:opacity-50"
        >
          <ChevronLeft className="w-4 h-4" />
          Previous
        </button>
        <button
          onClick={() => setCurrentStep((s) => Math.min(3, s + 1) as Step)}
          disabled={currentStep === 3}
          className="btn btn-primary flex items-center gap-2 disabled:opacity-50"
        >
          Next
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
