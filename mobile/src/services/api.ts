import {
  HealthCheckResponse, PlayerProfile, ConnectPlayerResponse,
  SessionInfo, BattleRecord, UpgradeRecord, AgentRunRecord,
  PlayerMemoryRecord, TroopInfo, BuildingInfo, AnyRecommendation,
  GameEventPayload,
} from '../types/api';
import type {GameObservation} from '../types/observer';

const DEFAULT_BACKEND_URL = 'http://10.0.2.2:8000'; // Android emulator → host localhost

let _backendUrl: string = DEFAULT_BACKEND_URL;

export function setBackendUrl(url: string): void {
  _backendUrl = url.replace(/\/$/, '');
}

export function getBackendUrl(): string {
  return _backendUrl;
}

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${_backendUrl}/api${path}`;
  const response = await fetch(url, {
    headers: {'Content-Type': 'application/json', ...options?.headers},
    ...options,
  });

  if (!response.ok) {
    const errorBody = await response.text().catch(() => 'Unknown error');
    throw new Error(`API ${response.status}: ${errorBody}`);
  }

  return response.json() as Promise<T>;
}

export async function checkHealth(): Promise<HealthCheckResponse> {
  return apiFetch<HealthCheckResponse>('/health');
}

export async function connectPlayer(playerTag: string): Promise<ConnectPlayerResponse> {
  return apiFetch('/players/connect', {
    method: 'POST',
    body: JSON.stringify({player_tag: playerTag}),
  });
}

export async function fetchPlayerProfile(playerTag: string): Promise<{source: string; player: PlayerProfile}> {
  const encoded = encodeURIComponent(playerTag);
  return apiFetch(`/players/${encoded}/profile`);
}

export async function fetchPlayerMemory(playerTag: string): Promise<{memory: PlayerMemoryRecord | null}> {
  const encoded = encodeURIComponent(playerTag);
  return apiFetch(`/players/${encoded}/memory`);
}

export async function fetchLatestAnnotations(sessionId: string) {
  return apiFetch(`/annotations/latest?session_id=${encodeURIComponent(sessionId)}`);
}

// ── Sessions ──────────────────────────────────────────────────────────────────

export async function startSession(
  playerTag: string,
  isReplay = false,
): Promise<SessionInfo & {session_token: string}> {
  return apiFetch('/sessions', {
    method: 'POST',
    body: JSON.stringify({player_tag: playerTag, is_replay: isReplay}),
  });
}

export async function endSession(sessionId: string): Promise<{status: string}> {
  return apiFetch(`/sessions/${encodeURIComponent(sessionId)}`, {method: 'DELETE'});
}

export async function listSessions(playerTag: string): Promise<{sessions: SessionInfo[]}> {
  return apiFetch(`/sessions?player_tag=${encodeURIComponent(playerTag)}`);
}

// ── Events ────────────────────────────────────────────────────────────────────

export async function sendEvent(event: GameEventPayload): Promise<{status: string; event_id: string}> {
  return apiFetch('/events', {
    method: 'POST',
    body: JSON.stringify(event),
  });
}

// ── Recommendations ───────────────────────────────────────────────────────────

export async function fetchRecommendations(
  sessionId: string,
): Promise<{recommendations: AnyRecommendation[]}> {
  return apiFetch(`/recommendations?session_id=${encodeURIComponent(sessionId)}`);
}

// ── Battles ───────────────────────────────────────────────────────────────────

export async function recordBattle(params: {
  session_id: string;
  player_tag: string;
  stars: number;
  destruction: number;
  enemy_tag?: string;
  army_used?: Record<string, number>;
  was_war?: boolean;
  is_replay?: boolean;
}): Promise<{status: string; battle_id: string; playstyle_updated: string}> {
  return apiFetch('/battles', {method: 'POST', body: JSON.stringify(params)});
}

export async function fetchBattles(
  playerTag: string,
  limit = 20,
): Promise<{battles: BattleRecord[]}> {
  return apiFetch(
    `/battles?player_tag=${encodeURIComponent(playerTag)}&limit=${limit}`,
  );
}

// ── Upgrades ──────────────────────────────────────────────────────────────────

export async function fetchUpgrades(
  playerTag: string,
  includeCompleted = false,
): Promise<{upgrades: UpgradeRecord[]}> {
  return apiFetch(
    `/upgrades?player_tag=${encodeURIComponent(playerTag)}&include_completed=${includeCompleted}`,
  );
}

// ── Agent runs ────────────────────────────────────────────────────────────────

export async function fetchAgentRuns(sessionId: string): Promise<{agent_runs: AgentRunRecord[]}> {
  return apiFetch(`/agent-runs?session_id=${encodeURIComponent(sessionId)}`);
}

// ── Knowledge ─────────────────────────────────────────────────────────────────

export async function fetchTroopsForTH(
  thLevel: number,
): Promise<{th_level: number; troops: TroopInfo[]; heroes: TroopInfo[]; spells: TroopInfo[]}> {
  return apiFetch(`/knowledge/troops?th_level=${thLevel}`);
}

export async function fetchBuildingsForTH(
  thLevel: number,
): Promise<{th_level: number; buildings: BuildingInfo[]}> {
  return apiFetch(`/knowledge/buildings?th_level=${thLevel}`);
}

// ── Observations ──────────────────────────────────────────────────────────────

export async function observeFrame(params: {
  session_id: string;
  player_tag: string;
  frame_id: string;
  ocr_blocks?: Array<Record<string, unknown>>;
  frame_width?: number;
  frame_height?: number;
  event_id?: string;
  is_replay?: boolean;
  use_gemini?: boolean;
}): Promise<{
  observation: GameObservation;
  events_derived: number;
  event_types: string[];
  is_replay: boolean;
}> {
  return apiFetch('/observations', {method: 'POST', body: JSON.stringify(params)});
}

export async function runReplaySequence(params: {
  session_id: string;
  player_tag: string;
}): Promise<{demo_data: boolean; is_replay: boolean; steps: number; results: unknown[]}> {
  return apiFetch('/observations/replay-sequence', {
    method: 'POST',
    body: JSON.stringify(params),
  });
}

export async function listFixtures(): Promise<{fixtures: string[]}> {
  return apiFetch('/observations/fixtures');
}
