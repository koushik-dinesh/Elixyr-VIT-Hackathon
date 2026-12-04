import {ScreenType} from './api';

export type ObserverMode = 'stopped' | 'starting' | 'live' | 'replay' | 'error';

export interface GameSession {
  session_id: string;
  player_tag: string;
  started_at: string;
  ended_at?: string;
  is_replay: boolean;
  current_screen: ScreenType;
  current_frame_id?: string;
  game_state_hash?: string;
}

export interface ObserverState {
  mode: ObserverMode;
  session?: GameSession;
  error_message?: string;
  frames_captured: number;
  last_frame_at?: string;
}

export interface ResourceSnapshot {
  gold?: number;
  elixir?: number;
  dark_elixir?: number;
  builder_count?: number;
  builders_busy?: number;
  observation_confidence: number;
  observed_at?: string;
  is_stale?: boolean;
}

export interface BattleSnapshot {
  stars_earned?: number;
  destruction_percent?: number;
  time_remaining_seconds?: number;
  enemy_tag?: string;
  is_war_attack?: boolean;
}
