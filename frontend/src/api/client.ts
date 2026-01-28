import axios from 'axios';
import type {
  Mission,
  MissionInput,
  Mahzor,
  Soldier,
  SoldierInput,
  Unavailability,
  UnavailabilityInput,
  Schedule,
  Timetable,
  Stats,
  GenerateScheduleInput,
  GenerateScheduleResponse,
  BulkResponse,
} from './types';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Missions API
export const missionsApi = {
  getAll: async (): Promise<Mission[]> => {
    const { data } = await api.get('/missions');
    return data;
  },

  get: async (id: number): Promise<Mission> => {
    const { data } = await api.get(`/missions/${id}`);
    return data;
  },

  create: async (mission: MissionInput): Promise<Mission> => {
    const { data } = await api.post('/missions', mission);
    return data;
  },

  update: async (id: number, mission: Partial<MissionInput>): Promise<Mission> => {
    const { data } = await api.put(`/missions/${id}`, mission);
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/missions/${id}`);
  },

  bulkCreate: async (missions: MissionInput[]): Promise<BulkResponse<Mission>> => {
    const { data } = await api.post('/missions/bulk', missions);
    return data;
  },
};

// Mahzorim API
export const mahzorimApi = {
  getAll: async (): Promise<Mahzor[]> => {
    const { data } = await api.get('/mahzorim');
    return data;
  },

  get: async (id: number): Promise<Mahzor> => {
    const { data } = await api.get(`/mahzorim/${id}`);
    return data;
  },

  create: async (name: string): Promise<Mahzor> => {
    const { data } = await api.post('/mahzorim', { name });
    return data;
  },

  update: async (id: number, name: string): Promise<Mahzor> => {
    const { data } = await api.put(`/mahzorim/${id}`, { name });
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/mahzorim/${id}`);
  },

  addSoldier: async (mahzorId: number, soldier: SoldierInput): Promise<Soldier> => {
    const { data } = await api.post(`/mahzorim/${mahzorId}/soldiers`, soldier);
    return data;
  },

  bulkAddSoldiers: async (mahzorId: number, soldiers: SoldierInput[]): Promise<BulkResponse<Soldier>> => {
    const { data } = await api.post(`/mahzorim/${mahzorId}/soldiers/bulk`, soldiers);
    return data;
  },
};

// Soldiers API
export const soldiersApi = {
  getAll: async (): Promise<Soldier[]> => {
    const { data } = await api.get('/soldiers');
    return data;
  },

  get: async (id: number): Promise<Soldier> => {
    const { data } = await api.get(`/soldiers/${id}`);
    return data;
  },

  update: async (id: number, soldier: Partial<SoldierInput & { mahzor_id: number }>): Promise<Soldier> => {
    const { data } = await api.put(`/soldiers/${id}`, soldier);
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/soldiers/${id}`);
  },
};

// Unavailabilities API
export const unavailabilitiesApi = {
  getAll: async (): Promise<Unavailability[]> => {
    const { data } = await api.get('/unavailabilities');
    return data;
  },

  create: async (unavailability: UnavailabilityInput): Promise<Unavailability> => {
    const { data } = await api.post('/unavailabilities', unavailability);
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/unavailabilities/${id}`);
  },

  bulkCreate: async (unavailabilities: UnavailabilityInput[]): Promise<BulkResponse<Unavailability>> => {
    const { data } = await api.post('/unavailabilities/bulk', unavailabilities);
    return data;
  },

  clear: async (): Promise<void> => {
    await api.delete('/unavailabilities/clear');
  },
};

// Schedules API
export const schedulesApi = {
  getAll: async (): Promise<Schedule[]> => {
    const { data } = await api.get('/schedules');
    return data;
  },

  get: async (id: number): Promise<Schedule> => {
    const { data } = await api.get(`/schedules/${id}`);
    return data;
  },

  create: async (schedule: { name?: string; nb_days?: number; start_date?: string }): Promise<Schedule> => {
    const { data } = await api.post('/schedules', schedule);
    return data;
  },

  update: async (id: number, schedule: Partial<Schedule>): Promise<Schedule> => {
    const { data } = await api.put(`/schedules/${id}`, schedule);
    return data;
  },

  delete: async (id: number): Promise<void> => {
    await api.delete(`/schedules/${id}`);
  },

  generate: async (input: GenerateScheduleInput): Promise<GenerateScheduleResponse> => {
    const { data } = await api.post('/schedule/generate', input);
    return data;
  },

  getTimetable: async (id: number): Promise<Timetable> => {
    const { data } = await api.get(`/schedule/${id}/timetable`);
    return data;
  },
};

// Stats API
export const statsApi = {
  get: async (): Promise<Stats> => {
    const { data } = await api.get('/stats');
    return data;
  },
};

export default api;
