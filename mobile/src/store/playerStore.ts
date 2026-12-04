import {create} from 'zustand';
import {PlayerProfile} from '../types/api';

interface PlayerState {
  player: PlayerProfile | null;
  setPlayer: (player: PlayerProfile | null) => void;
  clearPlayer: () => void;
}

export const usePlayerStore = create<PlayerState>(set => ({
  player: null,
  setPlayer: player => set({player}),
  clearPlayer: () => set({player: null}),
}));
