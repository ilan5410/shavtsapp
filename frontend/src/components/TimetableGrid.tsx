import { useMemo } from 'react';
import type { Schedule, Mission, Mahzor } from '../api/types';

interface TimetableGridProps {
  schedule: Schedule;
  missions: Mission[];
  mahzorim: Mahzor[];
}

// Time slots for different durations
const TIME_SLOTS: Record<number, string[]> = {
  2: ['08:00-10:00', '10:00-12:00', '12:00-14:00', '14:00-16:00', '16:00-18:00', '18:00-20:00',
      '20:00-22:00', '22:00-24:00', '00:00-02:00', '02:00-04:00', '04:00-06:00', '06:00-08:00'],
  3: ['08:00-11:00', '11:00-14:00', '14:00-17:00', '17:00-20:00', '20:00-23:00', '23:00-02:00',
      '02:00-05:00', '05:00-08:00'],
  4: ['08:00-12:00', '12:00-16:00', '16:00-20:00', '20:00-24:00', '00:00-04:00', '04:00-08:00'],
  6: ['08:00-14:00', '14:00-20:00', '20:00-02:00', '02:00-08:00'],
  8: ['08:00-16:00', '16:00-24:00', '00:00-08:00'],
  12: ['08:00-20:00', '20:00-08:00'],
};

// Convert assignment key to readable time
function parseAssignmentKey(key: string): { mission: string; day: number; time: string; position: string } | null {
  // Format: MISSION_position_DD_HHMM_HHMM
  const parts = key.split('_');
  if (parts.length < 4) return null;

  const timeIdx = parts.findIndex(p => /^\d{4}$/.test(p));
  if (timeIdx === -1) return null;

  const mission = parts.slice(0, timeIdx - 2).join('_');
  const position = parts[timeIdx - 2];
  const day = parseInt(parts[timeIdx - 1], 10);
  const startTime = parts[timeIdx];
  const endTime = parts[timeIdx + 1];

  const formatTime = (t: string) => `${t.slice(0, 2)}:${t.slice(2)}`;
  const time = `${formatTime(startTime)}-${formatTime(endTime === '0800' && startTime > '0800' ? '0800' : endTime)}`;

  return { mission, day, time, position };
}

// Get color for soldier based on mahzor
function getSoldierColor(soldierName: string, mahzorim: Mahzor[]): string {
  const colors = [
    'bg-blue-100 text-blue-800 border-blue-200',
    'bg-green-100 text-green-800 border-green-200',
    'bg-purple-100 text-purple-800 border-purple-200',
    'bg-orange-100 text-orange-800 border-orange-200',
    'bg-pink-100 text-pink-800 border-pink-200',
  ];

  for (let i = 0; i < mahzorim.length; i++) {
    const soldiers = mahzorim[i].soldiers || [];
    if (soldiers.some(s => s.name === soldierName)) {
      return colors[i % colors.length];
    }
  }
  return 'bg-gray-100 text-gray-800 border-gray-200';
}

export default function TimetableGrid({ schedule, missions, mahzorim }: TimetableGridProps) {
  const assignments = schedule.data?.assignments || {};

  // Organize assignments by mission, day, and time
  const organized = useMemo(() => {
    const result: Record<string, Record<number, Record<string, { position: string; soldier: string }[]>>> = {};

    for (const [key, soldier] of Object.entries(assignments)) {
      const parsed = parseAssignmentKey(key);
      if (!parsed) continue;

      if (!result[parsed.mission]) result[parsed.mission] = {};
      if (!result[parsed.mission][parsed.day]) result[parsed.mission][parsed.day] = {};
      if (!result[parsed.mission][parsed.day][parsed.time]) result[parsed.mission][parsed.day][parsed.time] = [];

      result[parsed.mission][parsed.day][parsed.time].push({
        position: parsed.position,
        soldier,
      });
    }

    return result;
  }, [assignments]);

  // Get unique days
  const days = useMemo(() => {
    const daySet = new Set<number>();
    for (const missionData of Object.values(organized)) {
      for (const day of Object.keys(missionData)) {
        daySet.add(parseInt(day, 10));
      }
    }
    return Array.from(daySet).sort((a, b) => a - b);
  }, [organized]);

  if (missions.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No missions defined. Go to Parameters to add missions.
      </div>
    );
  }

  if (Object.keys(assignments).length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No assignments in this schedule. Generate a schedule using AUTO-COMPLETE.
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Legend */}
      <div className="flex flex-wrap gap-2 text-sm">
        <span className="font-medium">Units:</span>
        {mahzorim.map((m, idx) => {
          const colors = ['bg-blue-100', 'bg-green-100', 'bg-purple-100', 'bg-orange-100', 'bg-pink-100'];
          return (
            <span key={m.id} className={`px-2 py-0.5 rounded ${colors[idx % colors.length]}`}>
              {m.name}
            </span>
          );
        })}
      </div>

      {/* Grid per day */}
      {days.map((day) => (
        <div key={day} className="border rounded-lg overflow-hidden">
          <div className="bg-gray-100 px-4 py-2 font-semibold border-b">
            Day {day}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50">
                  <th className="text-left px-3 py-2 border-r font-medium min-w-[120px]">Mission</th>
                  <th className="text-left px-3 py-2 font-medium">Assignments</th>
                </tr>
              </thead>
              <tbody>
                {missions.map((mission) => {
                  const missionData = organized[mission.name]?.[day] || {};
                  const slots = TIME_SLOTS[mission.duration] || [];

                  return (
                    <tr key={mission.id} className="border-t">
                      <td className="px-3 py-2 border-r font-medium align-top bg-gray-50">
                        {mission.name}
                        <div className="text-xs text-gray-500 font-normal">
                          {mission.duration}h
                        </div>
                      </td>
                      <td className="px-3 py-2">
                        <div className="flex flex-wrap gap-2">
                          {slots.map((slot) => {
                            const slotAssignments = missionData[slot] || [];
                            if (slotAssignments.length === 0) {
                              return (
                                <div
                                  key={slot}
                                  className="border border-dashed border-gray-300 rounded p-2 min-w-[100px] text-center text-gray-400"
                                >
                                  <div className="text-xs">{slot}</div>
                                  <div className="text-xs">-</div>
                                </div>
                              );
                            }

                            return (
                              <div
                                key={slot}
                                className="border border-gray-200 rounded p-2 min-w-[100px]"
                              >
                                <div className="text-xs text-gray-500 mb-1">{slot}</div>
                                <div className="space-y-1">
                                  {slotAssignments.map((a, idx) => (
                                    <div
                                      key={idx}
                                      className={`px-2 py-0.5 rounded text-xs border ${getSoldierColor(a.soldier, mahzorim)}`}
                                    >
                                      <span className="font-medium">{a.soldier}</span>
                                      <span className="text-gray-500 ml-1">({a.position})</span>
                                    </div>
                                  ))}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </div>
  );
}
