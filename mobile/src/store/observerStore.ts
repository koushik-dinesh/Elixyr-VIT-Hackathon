import {create} from 'zustand';
import type {GameObservation, ObserverStatus} from '../types/observer';
import type {ScreenType} from '../types/api';

interface ObserverState {
  // Current observation from the pipeline
  currentObservation: GameObservation | null;

  // Status of the native observer (or replay runner)
  observerStatus: ObserverStatus;

  // History of observations (bounded ring buffer — last 20)
  observationHistory: GameObservation[];

  // Whether the observer is in replay/demo mode
  isReplayMode: boolean;

  // Actions
  setObservation: (obs: GameObservation) => void;
  setObserverStatus: (status: Partial<ObserverStatus>) => void;
  setReplayMode: (enabled: boolean) => void;
  clearObservations: () => void;
  incrementFrameCount: () => void;
}

const DEFAULT_STATUS: ObserverStatus = {
  is_running: false,
  current_screen: 'UNKNOWN' as ScreenType,
  session_id: undefined,
  frames_processed: 0,
  last_observation_at: undefined,
  is_replay: false,
  errors: [],
};

const MAX_HISTORY = 20;

export const useObserverStore = create<ObserverState>((set, get) => ({
  currentObservation: null,
  observerStatus: {...DEFAULT_STATUS},
  observationHistory: [],
  isReplayMode: false,

  setObservation: (obs: GameObservation) => {
    const history = get().observationHistory;
    const updatedHistory = [...history, obs].slice(-MAX_HISTORY);
    set({
      currentObservation: obs,
      observationHistory: updatedHistory,
      observerStatus: {
        ...get().observerStatus,
        current_screen: obs.screen_state,
        last_observation_at: obs.timestamp,
        is_replay: obs.is_replay,
        frames_processed: get().observerStatus.frames_processed + 1,
      },
    });
  },

  setObserverStatus: (partial: Partial<ObserverStatus>) => {
    set(state => ({
      observerStatus: {...state.observerStatus, ...partial},
    }));
  },

  setReplayMode: (enabled: boolean) => {
    set({isReplayMode: enabled});
  },

  clearObservations: () => {
    set({
      currentObservation: null,
      observationHistory: [],
      observerStatus: {...DEFAULT_STATUS},
    });
  },

  incrementFrameCount: () => {
    set(state => ({
      observerStatus: {
        ...state.observerStatus,
        frames_processed: state.observerStatus.frames_processed + 1,
      },
    }));
  },
}));
