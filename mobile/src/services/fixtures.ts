/**
 * DEMO FIXTURES — Not real player data or live AI output.
 * Clearly labeled throughout the UI as "Demo Data" or "Replay Mode".
 */
import {PlayerProfile, ApprovedRecommendation, RejectedRecommendation} from '../types/api';
import {AgentActivityRecord} from '../types/agents';
import {AnnotationSet} from '../types/annotations';

export const DEMO_PLAYER: PlayerProfile = {
  tag: '#DEMO0001',
  name: 'DemoChief',
  town_hall_level: 14,
  exp_level: 180,
  trophies: 3450,
  war_stars: 892,
  clan_name: 'Elite Raiders',
  clan_tag: '#CLAN001',
  builder_count: 5,
  fetched_at: new Date().toISOString(),
};

export const DEMO_APPROVED_REC: ApprovedRecommendation = {
  status: 'approved',
  workflow_id: 'wf-demo-001',
  session_id: 'sess-demo-001',
  player_tag: '#DEMO0001',
  agent: 'chief_reviewer',
  confidence: 0.84,
  evidence_refs: ['scout:th_position', 'scout:air_defense_map', 'tactician:dragon_strategy'],
  generated_at: new Date().toISOString(),
  title: 'Dragon + Balloon Funnel (South Entry)',
  summary:
    'Town Hall positioned center-left with weak air defense coverage from the south. Recommend 20 Dragons + 10 Balloons funneling from the lower-left corner. Air sweeper faces east — exploit western corridor.',
  action_steps: [
    'Deploy 2 Dragons at bottom-left corner to clear funnel buildings',
    'Send 10 Dragons + Balloons once funnel is established',
    'Activate Rage spell over first Air Defense at (0.3, 0.6)',
    'Deploy King behind the Dragon wave for cleanup',
    'Save 1 Freeze for enemy Clan Castle troops',
  ],
  advice_line: 'Start south — air sweeper cannot reach your dragons from that side.',
  revision_count: 1,
};

export const DEMO_REJECTED_REC: RejectedRecommendation = {
  status: 'rejected',
  workflow_id: 'wf-demo-002',
  session_id: 'sess-demo-001',
  player_tag: '#DEMO0001',
  agent: 'chief_reviewer',
  confidence: 0.0,
  evidence_refs: ['validator:hero_check'],
  generated_at: new Date().toISOString(),
  failure_reason: 'Barbarian King is unavailable (sleeping during upgrade). Strategy requires King for cleanup.',
  critic_feedback: 'Hero validation failed: King upgrade completes in 14h. Cannot deploy.',
  validator_violations: ['hero_unavailable:barbarian_king'],
  revision_count: 2,
};

export const DEMO_AGENT_ACTIVITY: AgentActivityRecord[] = [
  {
    id: 'act-001',
    agent_name: 'game_observer',
    action: 'Screen classified',
    timestamp: new Date(Date.now() - 120000).toISOString(),
    status: 'completed',
    output_summary: 'ENEMY_PREVIEW detected (confidence: 0.92)',
    duration_ms: 340,
    workflow_id: 'wf-demo-001',
  },
  {
    id: 'act-002',
    agent_name: 'scout',
    action: 'Base analysis (7 sub-analyses)',
    timestamp: new Date(Date.now() - 110000).toISOString(),
    status: 'completed',
    output_summary: 'TH center-left, 3 Air Defenses mapped, south entry recommended',
    duration_ms: 2800,
    workflow_id: 'wf-demo-001',
  },
  {
    id: 'act-003',
    agent_name: 'battle_tactician',
    action: 'Strategy generation',
    timestamp: new Date(Date.now() - 95000).toISOString(),
    status: 'completed',
    output_summary: 'Dragon + Balloon south funnel strategy proposed',
    duration_ms: 1900,
    workflow_id: 'wf-demo-001',
  },
  {
    id: 'act-004',
    agent_name: 'critic',
    action: 'Candidate evaluation (revision 1)',
    timestamp: new Date(Date.now() - 80000).toISOString(),
    status: 'completed',
    output_summary: 'Revised: suggested adding freeze spell for CC troops',
    duration_ms: 1600,
    workflow_id: 'wf-demo-001',
    revision_count: 1,
  },
  {
    id: 'act-005',
    agent_name: 'chief_reviewer',
    action: 'Final review',
    timestamp: new Date(Date.now() - 60000).toISOString(),
    status: 'completed',
    output_summary: 'APPROVED — confidence 0.84',
    duration_ms: 800,
    workflow_id: 'wf-demo-001',
  },
];

export const DEMO_ANNOTATION_SET: AnnotationSet = {
  frame_id: 'frame-demo-001',
  frame_width: 1080,
  frame_height: 720,
  session_id: 'sess-demo-001',
  annotations: [
    {
      id: 'ann-001',
      pointer_type: 'circle',
      origin: {x: 0.35, y: 0.42},
      radius: 0.04,
      color: '#DC143C',
      label: 'TH',
      tooltip_text:
        'Town Hall — center-left position with weak eastern wall coverage. Priority target. Accessible via south funnel without triggering air sweeper.',
      advice_line: 'Town Hall is reachable from the south — lowest threat path.',
      agent: 'scout',
      confidence: 0.91,
      validation_status: 'verified',
      frame_id: 'frame-demo-001',
      game_state_hash: 'demo-hash-001',
    },
    {
      id: 'ann-002',
      pointer_type: 'arrow',
      origin: {x: 0.1, y: 0.85},
      target: {x: 0.25, y: 0.65},
      color: '#FFD700',
      label: 'Entry',
      tooltip_text:
        'Recommended funnel entry point — lower-left corner. Two Archer Towers cover this zone but no Air Defense reaches here from outside the core.',
      agent: 'battle_tactician',
      confidence: 0.84,
      validation_status: 'verified',
      frame_id: 'frame-demo-001',
      game_state_hash: 'demo-hash-001',
    },
    {
      id: 'ann-003',
      pointer_type: 'numbered_marker',
      number: 1,
      origin: {x: 0.3, y: 0.6},
      color: '#DC143C',
      tooltip_text:
        'Air Defense #1 — highest threat to Dragon wave. Activate Rage Spell here to destroy it quickly before it shreds your Dragons.',
      agent: 'scout',
      confidence: 0.88,
      validation_status: 'verified',
      frame_id: 'frame-demo-001',
      game_state_hash: 'demo-hash-001',
    },
    {
      id: 'ann-004',
      pointer_type: 'numbered_marker',
      number: 2,
      origin: {x: 0.55, y: 0.35},
      color: '#DC143C',
      tooltip_text:
        'Air Defense #2 — moderate threat. Located near TH. Balloons should handle this once AD #1 is eliminated.',
      agent: 'scout',
      confidence: 0.85,
      validation_status: 'verified',
      frame_id: 'frame-demo-001',
      game_state_hash: 'demo-hash-001',
    },
  ],
  advice_line: 'Start south — air sweeper cannot reach your dragons from that side.',
  generated_at: new Date().toISOString(),
  workflow_id: 'wf-demo-001',
  is_replay: true,
};

export const DEMO_BATTLE_HISTORY = [
  {id: 'b-001', enemy_name: 'Arch3r King', stars: 3, destruction: 100, army: 'Dragons + Balloons', date: '2026-12-04', was_war: true},
  {id: 'b-002', enemy_name: 'TH15Master', stars: 2, destruction: 76, army: 'Electro Dragons', date: '2026-12-03', was_war: false},
  {id: 'b-003', enemy_name: 'ClashLord99', stars: 3, destruction: 98, army: 'Super Witches', date: '2026-12-02', was_war: true},
  {id: 'b-004', enemy_name: 'ProBuilder', stars: 1, destruction: 48, army: 'Miners + Healers', date: '2026-12-01', was_war: false},
  {id: 'b-005', enemy_name: 'WarMachine7', stars: 2, destruction: 82, army: 'Dragons + Balloons', date: '2026-11-30', was_war: true},
];

export const DEMO_UPGRADES = [
  {item: 'Dragon', from_level: 9, to_level: 10, type: 'troop', gold: 0, elixir: 18000000, dark: 0, days: 14, priority: 1, reason: 'Most-used troop; level 10 gives +200 DPS'},
  {item: 'Balloon', from_level: 10, to_level: 11, type: 'troop', gold: 0, elixir: 16000000, dark: 0, days: 12, priority: 2, reason: 'Pairs with dragons; needed for 3-star attempts'},
  {item: 'Air Defense', from_level: 10, to_level: 11, type: 'defense', gold: 12000000, elixir: 0, dark: 0, days: 10, priority: 3, reason: 'Highest defensive priority at TH14'},
  {item: 'Barbarian King', from_level: 75, to_level: 76, type: 'hero', gold: 0, elixir: 0, dark: 220000, days: 7, priority: 4, reason: 'Dark Elixir available — start upgrade now'},
];
