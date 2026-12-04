export type AgentName =
  | 'game_observer'
  | 'orchestrator'
  | 'scout'
  | 'battle_tactician'
  | 'critic'
  | 'live_guidance'
  | 'upgrade_economy'
  | 'performance_analyst'
  | 'chief_reviewer';

export type AgentStatus = 'idle' | 'running' | 'completed' | 'error' | 'waiting';

export interface AgentInfo {
  name: AgentName;
  display_name: string;
  short_description: string;
  activation: string;
}

export interface AgentActivityRecord {
  id: string;
  agent_name: AgentName;
  action: string;
  timestamp: string;
  status: AgentStatus;
  details?: string;
  input_summary?: string;
  output_summary?: string;
  duration_ms?: number;
  workflow_id?: string;
  revision_count?: number;
}

export interface AgentState {
  name: AgentName;
  status: AgentStatus;
  last_run?: string;
  last_output_summary?: string;
  current_workflow_id?: string;
}

export const AGENT_DEFINITIONS: AgentInfo[] = [
  {
    name: 'game_observer',
    display_name: 'Game Observer',
    short_description: 'Classifies screen state and extracts visible game elements',
    activation: 'Continuous',
  },
  {
    name: 'orchestrator',
    display_name: 'Orchestrator',
    short_description: 'Routes events, triggers reassessment, invalidates stale recommendations',
    activation: 'Every GameEvent',
  },
  {
    name: 'scout',
    display_name: 'Scout',
    short_description: 'Analyzes enemy base across 7 dimensions; targets at least one star',
    activation: 'ENEMY_PREVIEW / WAR_SCREEN',
  },
  {
    name: 'battle_tactician',
    display_name: 'Battle Tactician',
    short_description: 'Generates attack strategy; adapts during active raid',
    activation: 'Scout output + RAID_ACTIVE',
  },
  {
    name: 'critic',
    display_name: 'Critic',
    short_description: 'Challenges every candidate; 2–3 revision cycles maximum',
    activation: 'Any candidate recommendation',
  },
  {
    name: 'live_guidance',
    display_name: 'Live Guidance',
    short_description: 'Monitors raid progress; provides real-time annotation pointers',
    activation: 'RAID_ACTIVE (Replay Mode)',
  },
  {
    name: 'upgrade_economy',
    display_name: 'Upgrade & Economy',
    short_description: 'Feasible progression plan with greedy scheduling',
    activation: 'HOME_VILLAGE / post-battle',
  },
  {
    name: 'performance_analyst',
    display_name: 'Performance Analyst',
    short_description: 'Records battle results; shares insights with Tactician and Economy',
    activation: 'RAID_RESULT',
  },
  {
    name: 'chief_reviewer',
    display_name: 'Chief Reviewer',
    short_description: 'Final gatekeeper: Approved / Rejected / Unresolved only',
    activation: 'Critic forwards candidate',
  },
];
