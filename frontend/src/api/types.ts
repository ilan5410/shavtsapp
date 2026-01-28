// API Types

export interface Mission {
  id: number;
  name: string;
  duration: number;
  night_ops: boolean;
  min_rest: number;
  nb_hapashim: number;
  nb_mefakdim: number;
  nb_nahagim: number;
  nb_hamalistim: number;
  same_mahzor: boolean;
}

export interface MissionInput {
  name: string;
  duration: number;
  night_ops?: boolean;
  min_rest?: number;
  nb_hapashim?: number;
  nb_mefakdim?: number;
  nb_nahagim?: number;
  nb_hamalistim?: number;
  same_mahzor?: boolean;
}

export interface Mahzor {
  id: number;
  name: string;
  soldiers?: Soldier[];
}

export interface Soldier {
  id: number;
  name: string;
  mahzor_id: number;
  mahzor_name?: string;
  soldier_type: 'hapash' | 'mefaked' | 'nahag' | 'hamal';
}

export interface SoldierInput {
  name: string;
  soldier_type: 'hapash' | 'mefaked' | 'nahag' | 'hamal';
}

export interface Unavailability {
  id: number;
  soldier_id: number;
  soldier_name?: string;
  day: number;
  start_hour: number;
  end_hour: number;
}

export interface UnavailabilityInput {
  soldier_id: number;
  day: number;
  start_hour: number;
  end_hour: number;
}

export interface Schedule {
  id: number;
  name: string;
  created_at: string;
  start_date?: string;
  nb_days: number;
  status: 'draft' | 'generated' | 'finalized';
  data?: ScheduleData;
}

export interface ScheduleData {
  assignments: Record<string, string>;
  stats: ScheduleStats;
  violations: Violation[];
}

export interface ScheduleStats {
  total_assignments: number;
  by_soldier: Record<string, number>;
  by_mahzor: Record<string, MahzorStats>;
}

export interface MahzorStats {
  total_missions: number;
  soldiers: number;
  average: number;
}

export interface Violation {
  type: 'rest' | 'same_mahzor' | 'unavailable';
  mission: string;
  soldiers: string[];
  message: string;
}

export interface TimetableSlot {
  position: string;
  soldier: string;
  time: string;
  key: string;
}

export interface DaySlots {
  day: number;
  slots: Record<string, TimetableSlot[]>;
}

export interface Timetable {
  days: DaySlots[];
  missions: string[];
}

export interface Stats {
  missions: number;
  mahzorim: number;
  soldiers: number;
  schedules: number;
  soldiers_by_type: Record<string, number>;
  soldiers_by_mahzor: Record<string, number>;
}

export interface GenerateScheduleInput {
  nb_days: number;
  name?: string;
  pre_assigned?: Record<string, string>;
}

export interface GenerateScheduleResponse {
  schedule: Schedule;
  stats: ScheduleStats;
  violations: Violation[];
}

export interface BulkResponse<T> {
  created: T[];
  errors: { index: number; error: string }[];
}
