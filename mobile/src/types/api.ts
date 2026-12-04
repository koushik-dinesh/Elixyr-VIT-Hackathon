export type ScreenType =
  | 'HOME_VILLAGE'
  | 'WAR_SCREEN'
  | 'ENEMY_PREVIEW'
  | 'RAID_ACTIVE'
  | 'RAID_RESULT'
  | 'UNKNOWN';

export type RecommendationStatus = 'approved' | 'rejected' | 'unresolved' | 'in_progress';

export interface PlayerProfile {
  tag: string;
  name: string;
  town_hall_level: number;
  exp_level: number;
  trophies: number;
  war_stars: number;
  clan_name?: string;
  clan_tag?: string;
  builder_count: number;
  fetched_at?: string;
}

export interface ApprovedRecommendation {
  status: 'approved';
  workflow_id: string;
  session_id: string;
  player_tag: string;
  agent: string;
  confidence: number;
  evidence_refs: string[];
  generated_at: string;
  title: string;
  summary: string;
  action_steps: string[];
  advice_line?: string;
  revision_count: number;
}

export interface RejectedRecommendation {
  status: 'rejected';
  workflow_id: string;
  session_id: string;
  player_tag: string;
  agent: string;
  confidence: number;
  evidence_refs: string[];
  generated_at: string;
  failure_reason: string;
  critic_feedback?: string;
  validator_violations: string[];
  revision_count: number;
}

export interface UnresolvedRecommendation {
  status: 'unresolved';
  workflow_id: string;
  session_id: string;
  player_tag: string;
  agent: string;
  confidence: number;
  evidence_refs: string[];
  generated_at: string;
  failure_reason: string;
  critic_feedback?: string;
  revision_count: number;
}

export type AnyRecommendation =
  | ApprovedRecommendation
  | RejectedRecommendation
  | UnresolvedRecommendation;

export interface HealthCheckResponse {
  status: string;
  service: string;
  timestamp?: string;
}

// ── Session ───────────────────────────────────────────────────────────────────

export interface ConnectPlayerResponse {
  status: string;
  player: PlayerProfile;
  session_id: string;
  session_token: string;
}

export interface SessionInfo {
  session_id: string;
  player_tag: string;
  started_at: string;
  is_replay: boolean;
}

// ── Events ────────────────────────────────────────────────────────────────────

export type GameEventType =
  | 'SCREEN_CHANGED'
  | 'FRAME_CAPTURED'
  | 'RESOURCES_OBSERVED'
  | 'ENEMY_BASE_VISIBLE'
  | 'RAID_STARTED'
  | 'RAID_ENDED'
  | 'BUILDER_AVAILABLE'
  | 'SESSION_STARTED'
  | 'SESSION_ENDED'
  | 'REPLAY_FRAME';

export interface ObservedResources {
  gold?: number;
  elixir?: number;
  dark_elixir?: number;
  builder_potions?: number;
  observation_confidence?: number;
}

export interface GameEventPayload {
  event_id: string;
  event_type: GameEventType;
  session_id: string;
  player_tag: string;
  screen_type: ScreenType;
  frame_id?: string;
  resources?: ObservedResources;
  metadata?: Record<string, unknown>;
  timestamp: string;
  is_replay: boolean;
}

// ── Battle ────────────────────────────────────────────────────────────────────

export interface BattleRecord {
  id: string;
  stars: number;
  destruction: number;
  enemy_tag?: string;
  was_war: boolean;
  is_replay: boolean;
  created_at: string;
}

// ── Upgrade ───────────────────────────────────────────────────────────────────

export interface UpgradeRecord {
  id: string;
  item: string;
  type: string;
  from_level: number;
  to_level: number;
  gold_cost: number;
  elixir_cost: number;
  dark_elixir_cost: number;
  days: number;
  is_completed: boolean;
}

// ── Agent run ─────────────────────────────────────────────────────────────────

export interface AgentRunRecord {
  id: string;
  agent: string;
  status: string;
  workflow_id: string;
  duration_ms?: number;
  started_at: string;
  completed_at?: string;
}

// ── Player memory ─────────────────────────────────────────────────────────────

export interface PlayerMemoryRecord {
  player_tag: string;
  playstyle?: string;
  preferred_army_compositions: Array<{troop: string; frequency: number}>;
  recent_battle_outcomes: BattleRecord[];
  upgrade_history: UpgradeRecord[];
  last_updated?: string;
}

// ── Knowledge ─────────────────────────────────────────────────────────────────

export interface TroopInfo {
  name: string;
  type: string;
  housing_space: number;
  training_cost: string;
  unlock_th: number;
  max_level: number;
}

export interface BuildingInfo {
  name: string;
  type: string;
  max_level: number;
}

// ── WebSocket messages ────────────────────────────────────────────────────────

export type WSMessageType =
  | 'connected'
  | 'frame_acknowledged'
  | 'event_acknowledged'
  | 'ping'
  | 'pong'
  | 'annotation_set'
  | 'annotations_invalidated'
  | 'observation'
  | 'subscribed'
  | 'error'
  | 'unknown_message_type';

export interface WSMessage {
  type: WSMessageType;
  session_id?: string;
  timestamp?: string;
  [key: string]: unknown;
}
