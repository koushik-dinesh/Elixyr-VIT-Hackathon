import {create} from 'zustand';

interface SettingsState {
  backendUrl: string;
  replayMode: boolean;
  voiceEnabled: boolean;
  notificationsEnabled: boolean;
  showAnnotations: boolean;
  dataRetentionDays: number;

  setBackendUrl: (url: string) => void;
  setReplayMode: (v: boolean) => void;
  setVoiceEnabled: (v: boolean) => void;
  setNotificationsEnabled: (v: boolean) => void;
  setShowAnnotations: (v: boolean) => void;
  setDataRetentionDays: (days: number) => void;
}

export const useSettingsStore = create<SettingsState>(set => ({
  backendUrl: 'http://10.0.2.2:8000',
  replayMode: false,
  voiceEnabled: true,
  notificationsEnabled: true,
  showAnnotations: true,
  dataRetentionDays: 30,

  setBackendUrl: url => set({backendUrl: url}),
  setReplayMode: v => set({replayMode: v}),
  setVoiceEnabled: v => set({voiceEnabled: v}),
  setNotificationsEnabled: v => set({notificationsEnabled: v}),
  setShowAnnotations: v => set({showAnnotations: v}),
  setDataRetentionDays: days => set({dataRetentionDays: days}),
}));
