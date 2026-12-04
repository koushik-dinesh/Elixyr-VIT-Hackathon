import {create} from 'zustand';
import {ObserverState, GameSession, ResourceSnapshot, BattleSnapshot} from '../types/session';
import {ScreenType} from '../types/api';

interface SessionStoreState {
  observer: ObserverState;
  currentSession?: GameSession;
  resources?: ResourceSnapshot;
  battleSnapshot?: BattleSnapshot;
  setObserverMode: (mode: ObserverState['mode'], error?: string) => void;
  setCurrentSession: (session: GameSession | undefined) => void;
  setResources: (r: ResourceSnapshot) => void;
  setBattleSnapshot: (b: BattleSnapshot | undefined) => void;
  updateScreenType: (screen: ScreenType) => void;
  incrementFrameCount: () => void;
  reset: () => void;
}

const initialObserver: ObserverState = {
  mode: 'stopped',
  frames_captured: 0,
};

export const useSessionStore = create<SessionStoreState>(set => ({
  observer: initialObserver,
  currentSession: undefined,
  resources: undefined,
  battleSnapshot: undefined,

  setObserverMode: (mode, error) =>
    set(s => ({observer: {...s.observer, mode, error_message: error}})),

  setCurrentSession: session => set({currentSession: session}),

  setResources: r => set({resources: r}),

  setBattleSnapshot: b => set({battleSnapshot: b}),

  updateScreenType: screen =>
    set(s =>
      s.currentSession
        ? {currentSession: {...s.currentSession, current_screen: screen}}
        : {},
    ),

  incrementFrameCount: () =>
    set(s => ({
      observer: {
        ...s.observer,
        frames_captured: s.observer.frames_captured + 1,
        last_frame_at: new Date().toISOString(),
      },
    })),

  reset: () => set({observer: initialObserver, currentSession: undefined, resources: undefined, battleSnapshot: undefined}),
}));
