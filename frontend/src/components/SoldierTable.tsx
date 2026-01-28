import { useState } from 'react';
import { Trash2, Plus, Users } from 'lucide-react';
import type { Mahzor, Soldier, SoldierInput } from '../api/types';

interface SoldierTableProps {
  mahzor: Mahzor;
  onAddSoldier: (soldier: SoldierInput) => void;
  onDeleteSoldier: (id: number) => void;
  onDeleteMahzor: () => void;
}

const SOLDIER_TYPES: { value: SoldierInput['soldier_type']; label: string; color: string }[] = [
  { value: 'hapash', label: 'Regular', color: 'bg-blue-100 text-blue-800' },
  { value: 'mefaked', label: 'Commander', color: 'bg-purple-100 text-purple-800' },
  { value: 'nahag', label: 'Driver', color: 'bg-green-100 text-green-800' },
  { value: 'hamal', label: 'Radio Op', color: 'bg-orange-100 text-orange-800' },
];

export default function SoldierTable({
  mahzor,
  onAddSoldier,
  onDeleteSoldier,
  onDeleteMahzor,
}: SoldierTableProps) {
  const [newName, setNewName] = useState('');
  const [newType, setNewType] = useState<SoldierInput['soldier_type']>('hapash');

  const handleAdd = () => {
    if (newName.trim()) {
      onAddSoldier({ name: newName.trim(), soldier_type: newType });
      setNewName('');
    }
  };

  const soldiers = mahzor.soldiers || [];
  const soldiersByType = SOLDIER_TYPES.map((type) => ({
    ...type,
    soldiers: soldiers.filter((s) => s.soldier_type === type.value),
  }));

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Users className="w-5 h-5 text-gray-400" />
          <h3 className="text-lg font-semibold">{mahzor.name}</h3>
          <span className="badge badge-gray">{soldiers.length} soldiers</span>
        </div>
        <button
          onClick={onDeleteMahzor}
          className="text-red-600 hover:text-red-800 p-1"
          title="Delete unit"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>

      {/* Add soldier form */}
      <div className="flex gap-2 mb-4">
        <input
          type="text"
          placeholder="Soldier name..."
          value={newName}
          onChange={(e) => setNewName(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleAdd()}
          className="flex-1"
        />
        <select
          value={newType}
          onChange={(e) => setNewType(e.target.value as SoldierInput['soldier_type'])}
          className="w-32"
        >
          {SOLDIER_TYPES.map((type) => (
            <option key={type.value} value={type.value}>
              {type.label}
            </option>
          ))}
        </select>
        <button onClick={handleAdd} className="btn btn-primary px-3">
          <Plus className="w-4 h-4" />
        </button>
      </div>

      {/* Soldiers grouped by type */}
      {soldiers.length === 0 ? (
        <div className="text-center py-4 text-gray-500 text-sm">
          No soldiers in this unit yet.
        </div>
      ) : (
        <div className="space-y-3">
          {soldiersByType
            .filter((group) => group.soldiers.length > 0)
            .map((group) => (
              <div key={group.value}>
                <div className="text-xs font-medium text-gray-500 uppercase mb-1">
                  {group.label}s ({group.soldiers.length})
                </div>
                <div className="flex flex-wrap gap-1">
                  {group.soldiers.map((soldier) => (
                    <div
                      key={soldier.id}
                      className={`inline-flex items-center gap-1 px-2 py-1 rounded text-sm ${group.color}`}
                    >
                      <span>{soldier.name}</span>
                      <button
                        onClick={() => onDeleteSoldier(soldier.id)}
                        className="hover:text-red-600 ml-1"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}
