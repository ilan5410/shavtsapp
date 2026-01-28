import { useState } from 'react';
import { Trash2, Check, X, Edit2 } from 'lucide-react';
import type { Mission, MissionInput } from '../api/types';

interface MissionTableProps {
  missions: Mission[];
  onUpdate: (id: number, data: Partial<MissionInput>) => void;
  onDelete: (id: number) => void;
}

const DURATION_OPTIONS = [2, 3, 4, 6, 8, 12];

function EditableCell({
  value,
  type,
  options,
  onSave,
}: {
  value: string | number | boolean;
  type: 'text' | 'number' | 'select' | 'boolean';
  options?: { value: string | number | boolean; label: string }[];
  onSave: (value: string | number | boolean) => void;
}) {
  const [editing, setEditing] = useState(false);
  const [editValue, setEditValue] = useState(value);

  const handleSave = () => {
    onSave(editValue);
    setEditing(false);
  };

  const handleCancel = () => {
    setEditValue(value);
    setEditing(false);
  };

  if (!editing) {
    return (
      <div
        className="cursor-pointer hover:bg-gray-100 px-2 py-1 rounded group flex items-center justify-between"
        onClick={() => setEditing(true)}
      >
        <span>
          {type === 'boolean' ? (value ? 'Yes' : 'No') : String(value)}
        </span>
        <Edit2 className="w-3 h-3 opacity-0 group-hover:opacity-50" />
      </div>
    );
  }

  if (type === 'boolean' || type === 'select') {
    const selectOptions = type === 'boolean'
      ? [{ value: true, label: 'Yes' }, { value: false, label: 'No' }]
      : options || [];

    return (
      <div className="flex items-center gap-1">
        <select
          value={String(editValue)}
          onChange={(e) => {
            const val = e.target.value;
            if (type === 'boolean') {
              setEditValue(val === 'true');
            } else if (typeof selectOptions[0]?.value === 'number') {
              setEditValue(Number(val));
            } else {
              setEditValue(val);
            }
          }}
          autoFocus
          className="text-sm py-0.5"
        >
          {selectOptions.map((opt) => (
            <option key={String(opt.value)} value={String(opt.value)}>
              {opt.label}
            </option>
          ))}
        </select>
        <button onClick={handleSave} className="text-green-600 hover:text-green-800">
          <Check className="w-4 h-4" />
        </button>
        <button onClick={handleCancel} className="text-red-600 hover:text-red-800">
          <X className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-1">
      <input
        type={type}
        value={String(editValue)}
        onChange={(e) => setEditValue(type === 'number' ? Number(e.target.value) : e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter') handleSave();
          if (e.key === 'Escape') handleCancel();
        }}
        autoFocus
        className="text-sm py-0.5 w-full"
      />
      <button onClick={handleSave} className="text-green-600 hover:text-green-800">
        <Check className="w-4 h-4" />
      </button>
      <button onClick={handleCancel} className="text-red-600 hover:text-red-800">
        <X className="w-4 h-4" />
      </button>
    </div>
  );
}

export default function MissionTable({ missions, onUpdate, onDelete }: MissionTableProps) {
  if (missions.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No missions defined yet. Click "Add Mission" to create one.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full table-grid text-sm">
        <thead>
          <tr>
            <th>Name</th>
            <th>Duration (hrs)</th>
            <th>Night Ops</th>
            <th>Min Rest (hrs)</th>
            <th>Soldiers</th>
            <th>Commanders</th>
            <th>Drivers</th>
            <th>Radio Ops</th>
            <th>Same Unit</th>
            <th className="w-16">Actions</th>
          </tr>
        </thead>
        <tbody>
          {missions.map((mission) => (
            <tr key={mission.id}>
              <td>
                <EditableCell
                  value={mission.name}
                  type="text"
                  onSave={(v) => onUpdate(mission.id, { name: String(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.duration}
                  type="select"
                  options={DURATION_OPTIONS.map((d) => ({ value: d, label: `${d} hrs` }))}
                  onSave={(v) => onUpdate(mission.id, { duration: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.night_ops}
                  type="boolean"
                  onSave={(v) => onUpdate(mission.id, { night_ops: Boolean(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.min_rest}
                  type="number"
                  onSave={(v) => onUpdate(mission.id, { min_rest: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.nb_hapashim}
                  type="number"
                  onSave={(v) => onUpdate(mission.id, { nb_hapashim: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.nb_mefakdim}
                  type="number"
                  onSave={(v) => onUpdate(mission.id, { nb_mefakdim: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.nb_nahagim}
                  type="number"
                  onSave={(v) => onUpdate(mission.id, { nb_nahagim: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.nb_hamalistim}
                  type="number"
                  onSave={(v) => onUpdate(mission.id, { nb_hamalistim: Number(v) })}
                />
              </td>
              <td>
                <EditableCell
                  value={mission.same_mahzor}
                  type="boolean"
                  onSave={(v) => onUpdate(mission.id, { same_mahzor: Boolean(v) })}
                />
              </td>
              <td>
                <button
                  onClick={() => onDelete(mission.id)}
                  className="text-red-600 hover:text-red-800 p-1"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
