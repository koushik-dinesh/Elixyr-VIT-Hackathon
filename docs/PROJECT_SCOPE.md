# ELIXYR — Project Scope Reference

> Extended technical specifications referenced from `CLAUDE.md`. This is the canonical source of truth for feature requirements, agent definitions, API contracts, and architectural decisions.
>
> Reconciliation history: [docs/SCOPE_RECONCILIATION.md](SCOPE_RECONCILIATION.md)
>
> **Source documents:** "Elixyr Scope writing.pdf" (primary — agent specs) + "ELIXYR_Full_Project_Scope.docx" (product decisions, contracts, testing)

---

## 1. Project Identity

| Field | Value |
|---|---|
| Project Name | ELIXYR |
| Team Name | CODE RED |
| Hackathon | Clash of Commits — VIT Chennai |
| Problem Statement | PS-AI-03 — Autonomous Team of AI Problem-Solvers |
| Theme | Clash of Clans AI War Room |
| Team Size | 4 developers |
| Duration | 24 hours (4–5 December 2026) |
| Deliverable | Functional Android APK |

ELIXYR is an **autonomous, context-aware, multi-agent AI gaming companion** for Clash of Clans. It provides personalized battle intelligence, village progression recommendations, performance analytics, and proactive decision support — without automated game inputs or platform bypasses.

**This specification is a plan, not evidence of implemented functionality.**

---

## 2. Technology Stack

### Mobile Application
| Concern | Technology |
|---|---|
| Framework | React Native CLI (bare workflow — NOT Expo managed, NOT Expo Go) |
| Language | TypeScript |
| Styling | NativeWind (Tailwind CSS for React Native) |
| Navigation | React Navigation (Stack + Bottom Tabs) |
| State Management | Zustand or React Context (TBD per complexity) |
| Native Android Layer | Kotlin |
| Screen Observation | Android MediaProjection API |
| Background Execution | Android Foreground Service |
| Image Change Detection | OpenCV (optional — Android, local filtering) |
| OCR | Google ML Kit (text recognition) |
| Visual Annotations | `react-native-svg` (MVP); `@shopify/react-native-skia` (stretch if perf needed) |
| Floating UI | Android WindowManager (stretch goal) |
| Notifications | Android Notification API |
| Voice | Android TextToSpeech (reads tooltip_text; no separate AI call) |
| Build | Android Studio + Gradle → APK |

> **Expo Go is insufficient for custom native modules.** Use React Native CLI or a custom development build.

### Backend
| Concern | Technology |
|---|---|
| Framework | Python + FastAPI |
| AI Orchestration | LangGraph |
| Multimodal AI | Gemini Flash (configurable model identifier; keep key server-side) |
| Database | SQLite (aiosqlite / SQLAlchemy) |
| Data Validation | Pydantic v2 |
| Game Data | Official Clash of Clans REST API (backend only; key never in APK) |
| Real-time Comms | WebSockets (FastAPI native) |
| Vision Processing | OpenCV (Python, optional) |
| Testing | pytest + recorded fixtures |

> **Critical:** The Python backend runs on an accessible server. Exporting an APK does NOT bundle FastAPI. Backend deployment is a separate concern.
>
> **CoC API limitations:** The official API does NOT provide live raid frames, exact building positions, current resources, or builder timers. Use observed or manually confirmed values only.

### Version Control
- GitHub monorepo (branch: `new-feature` for active development, `main` for stable)
- Use feature branches and small commits. Agree on schemas before parallel work.

---

## 3. Repository Structure (Target)

```
Elixyr/
├── CLAUDE.md                         # Primary dev instruction file
├── README.md                         # Setup instructions (APK gen, server config, env vars)
├── .env.example                      # Template — no real credentials
├── docs/
│   ├── PROJECT_SCOPE.md              # This file
│   └── SCOPE_RECONCILIATION.md       # Conflict audit log
├── fixtures/                         # Labeled replay inputs for demo / testing
│   └── README.md
├── mobile/                           # React Native application
│   ├── android/
│   │   └── app/src/main/java/.../
│   │       ├── ObserverService.kt    # Foreground service + MediaProjection capture
│   │       ├── OverlayService.kt     # (stretch) WindowManager overlay
│   │       └── NativeBridge.kt       # React Native bridge module
│   ├── src/
│   │   ├── screens/
│   │   │   ├── SplashScreen.tsx
│   │   │   ├── OnboardingTagScreen.tsx
│   │   │   ├── OnboardingProfileScreen.tsx
│   │   │   ├── OnboardingPermissionsScreen.tsx
│   │   │   ├── HomeScreen.tsx
│   │   │   ├── WarRoomScreen.tsx
│   │   │   ├── LiveGuidanceScreen.tsx
│   │   │   ├── VillagePlannerScreen.tsx
│   │   │   ├── AgentNetworkScreen.tsx
│   │   │   ├── PerformanceCentreScreen.tsx
│   │   │   └── SettingsScreen.tsx
│   │   ├── components/
│   │   │   ├── annotations/
│   │   │   │   ├── AnnotationCanvas.tsx   # SVG layer over frame image
│   │   │   │   ├── AnnotationPointer.tsx  # Arrow / circle / region / marker
│   │   │   │   ├── AnnotationTooltip.tsx  # Paragraph card on tap
│   │   │   │   └── AdviceBanner.tsx       # Persistent single-line advice strip
│   │   │   └── ...                        # Other reusable components
│   │   ├── navigation/
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   └── websocket.ts
│   │   ├── store/
│   │   ├── native/                    # JS bridge to Kotlin modules
│   │   ├── hooks/
│   │   └── types/
│   │       ├── annotations.ts         # Annotation schema (mirrors backend Pydantic)
│   │       └── ...
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── agents/
│   │   ├── observer.py
│   │   ├── orchestrator.py
│   │   ├── scout.py
│   │   ├── battle_tactician.py
│   │   ├── critic.py
│   │   ├── live_guidance.py
│   │   ├── upgrade_economy.py
│   │   ├── performance_analyst.py
│   │   └── chief_reviewer.py
│   ├── workflows/
│   │   ├── battle_workflow.py
│   │   └── village_workflow.py
│   ├── schemas/
│   │   ├── game_state.py             # ScreenType enum, GameEvent, VisualRegion
│   │   ├── player.py
│   │   ├── recommendation.py         # CandidateRecommendation, ValidationStatus, UnresolvedRecommendation
│   │   ├── annotations.py            # AnnotationSet, Annotation, PointerType
│   │   └── events.py
│   ├── validators/
│   │   ├── resource_validator.py
│   │   ├── builder_validator.py
│   │   ├── hero_validator.py
│   │   └── scheduling_engine.py      # Greedy feasible allocation for MVP
│   ├── services/
│   │   ├── coc_api.py                # Official API with caching + rate-limit handling
│   │   ├── vision.py
│   │   ├── player_memory.py
│   │   └── replay_mode.py            # Prerecorded fixture input pipeline (labeled)
│   ├── database/
│   │   ├── models.py
│   │   └── db.py
│   ├── api/
│   │   ├── routes.py
│   │   └── websocket.py
│   └── tests/
└── requirements.txt
```

---

## 4. Nine Agent Definitions

> Agents are logical roles. One LLM model may serve multiple agents through separate prompts and schemas. Nine separate AI models are not required.

---

### 4.1 Game Observer Agent

**Role:** Visual perception and event emission.  
**Inputs:** Authorized frames from Android MediaProjection (via WebSocket).  
**Outputs:** `GameEvent` with screen type, extracted fields, confidence, source; `VisualRegion` data for annotation layer.

**Sub-responsibilities:**
- **1.1 Screen recognition:** Classify into `HOME_VILLAGE`, `WAR_SCREEN`, `ENEMY_PREVIEW`, `RAID_ACTIVE`, `RAID_RESULT`, `UNKNOWN`.
- **1.2 Troop analysis:** Monitor available troops, troop levels, hero levels, army capacity, training status.
- **1.3 Resource and village monitoring:** Observe Gold, Elixir, Dark Elixir, builder availability, ongoing upgrades.
- **1.4 Information extraction:** Organize observations into structured events forwarded to Orchestrator. Observer only observes — strategic decisions belong to specialist agents.
- **1.5 Visual coordinate preservation:** Preserve positions, coordinates, and screen regions of identifiable game elements. This data feeds the annotation layer for contextual visual pointers.

**Key implementation rules:**
- Begin with ~1 frame/second; use change detection (OpenCV) and event debouncing before invoking Gemini Flash.
- Track timestamps, confidence, and source for every extracted field. Unknown values remain unknown — never substituted.
- If native capture fails, switch to Replay Mode: prerecorded footage labeled visibly as "Replay Mode".
- Stop on revoked consent, session end, or capture failure. Never use accessibility services to bypass restrictions.

**Activation:** Continuous when companion is running.

---

### 4.2 Orchestrator Agent

**Role:** Central coordinator. Event-driven, continuous workflow management.  
**Inputs:** `GameEvent` from Observer.  
**Outputs:** Agent activation decisions, workflow triggers, shared state updates, presentation layer forwarding.

**Sub-responsibilities:**
- **2.1 Input processing:** Interpret screen classification, player details, troop info, resources, battle progress.
- **2.2 Task allocation:** Route to Scout/Tactician on ENEMY_PREVIEW; Economy on HOME_VILLAGE; Live Guidance on RAID_ACTIVE; Performance Analyst on RAID_RESULT.
- **2.3 Continuous workflow:** Does NOT activate agents once and terminate. Monitors incoming observations; triggers reassessment whenever game situation changes. During RAID_ACTIVE, updated observations can trigger Battle Tactician revision.
- **2.4 Shared context management:** Maintains player state, previous observations, Scout findings, proposed strategies, Critic feedback, and battle history. Agents build on prior outputs without redundant re-analysis.
- **2.5 Workflow coordination:** Manages execution sequence, handles incomplete outputs, prevents duplicate work, determines when further analysis is required.
- **2.6 Stale-state invalidation:** When relevant game state changes, invalidates outdated recommendations before they reach the presentation layer.
- **2.7 Presentation coordination:** Forwards verified recommendations, `AnnotationSet`, single-line advice, and voice guidance triggers to mobile.

**Activation:** Every `GameEvent`.

---

### 4.3 Scout Agent

**Role:** Enemy base analysis. Minimum gameplay objective: **secure at least one star.**  
**Inputs:** Frame data + `VisualRegion` data from Observer + classified screen type.  
**Outputs:** `BaseObservation` + `AnnotationSet` (structure positions for annotation layer).

**Sub-analyses:**
- **3.1 Town Hall assessment:** Distance from centre, protection level, accessibility. If exposed → "potentially beatable for single-star."
- **3.2 Defensive structure identification:** Identify and level Cannons, Archer Towers, Wizard Towers, X-Bows. Level indicates defensive strength.
- **3.3 Defensive position mapping:** Map positions across base. Identify concentration areas, exposed regions, safer entry zones. These positions also feed the annotation layer.
- **3.4 Air and ground defence analysis:** Separately evaluate air vs. ground defensive capability to recommend attack type.
- **3.5 Spell target identification:** Identify high-threat structures where spell support could help. Final spell decisions belong to Battle Tactician.
- **3.6 Attack opportunity identification:** Identify deployment regions near relevant structures where troops can progress towards Town Hall with manageable exposure.
- **3.7 Output and communication:** Send to Orchestrator: TH accessibility, defensive structure levels/positions, air/ground assessment, spell targets, attack regions. These findings form the Battle Tactician's input. Relevant positions are also passed to the annotation layer.

**Key rule:** Communicates uncertainty explicitly. Never invents structure positions or observations.

**Activation:** `ENEMY_PREVIEW` or `WAR_SCREEN` detected.

---

### 4.4 Battle Tactician Agent

**Role:** Convert Scout analysis into a practical attack strategy. Same minimum objective: **at least one star**.  
**Inputs:** `BaseObservation` + `AnnotationSet` from Scout + player army + spell inventory + player memory.  
**Outputs:** `CandidateRecommendation` with attack direction, deployment positions, sequence, spell selection. Augments `AnnotationSet` with tactical markers (deployment arrows, numbered zones, priority targets). Passes to Critic.

**Sub-responsibilities:**
- **4.1 Spell selection:** Select spells that support the army composition. Air troops → prioritize Air Defence spell targets.
- **4.2 Attack direction and deployment:** Avoid Air Sweeper push directions. Identify deployment regions near relevant defences without immediate exposure.
- **4.3 Wall analysis (ground attacks):** Identify weaker wall sections, entry compartments, routes towards Town Hall.
- **4.4 Deployment sequence:** Determine troop deployment order: distractor/tank troops first, main force follow, hero support. Avoid simultaneous deployment that exposes all troops.
- **4.5 Troop-defence coordination:** Coordinate with enemy defensive capabilities. Prioritize high-threat structures when needed.
- **4.6 Live adaptive guidance:** During RAID_ACTIVE, uses updated Observer observations to understand battle progress. Revises recommendations when troops divert, defences remain active, or army weakens. This is decision support; Tactician never controls the game.

**Tactical annotations reference only Scout-confirmed structures.** Never annotates positions that Scout did not detect.

**Activation:** Scout produces base observation (pre-battle) + RAID_ACTIVE (adaptive updates).

---

### 4.5 Critic Agent

**Role:** Independent evaluator. Challenges every candidate recommendation before Chief Reviewer approval.  
**Inputs:** `CandidateRecommendation` from any specialist agent.  
**Outputs:** `CriticFeedback` (approved for deterministic check / revision requested with specific structured feedback).

**What Critic does NOT do:** Generate original strategies or make final approval decisions.

**Workflow (10 steps):**
1. Receive candidate; identify originating agent and recommendation type.
2. Examine recommendation reasoning and assumptions.
3. Check for unsupported assumptions (e.g., troops assumed available but not confirmed).
4. Identify contradictions: army exceeds capacity, upgrade conflicts with war, resources insufficient, builder assumed free.
5. Evaluate reasoning quality; check for missing considerations.
6. Generate structured feedback: which recommendation, what assumption, why it matters, what to reconsider.
7. Send feedback to Orchestrator → routes back to originating agent.
8. Re-evaluate revised candidate; check for new contradictions.
9. Forward approved candidate to deterministic rule engine.
10. Handle revision limit: after 2–3 attempts, candidate is **unresolved — never auto-approved**.

**Activation:** Any specialist agent produces a candidate recommendation.

---

### 4.6 Live Guidance Agent

**Role:** Monitor visible in-game progress during active raids and publish relevant updates.  
**Inputs:** Live frame stream during RAID_ACTIVE screen.  
**Outputs:** `LiveGuidanceUpdate` (timer, stars, destruction %; raid developments with annotation pointers + tooltips). Final raid state passed to Performance Analyst.

**Workflow:**
1. Detect raid start; create monitoring session.
2. Establish initial state: timer, star count, destruction %.
3. Continuously monitor: compare each update to previous state.
4. Identify meaningful changes: new star earned, destruction increase, timer warnings.
5. Publish relevant updates to mobile; avoid flooding with unchanged data.
6. On RAID_RESULT, pass final state to Performance Analyst; close monitoring session.

**Key rules:**
- Only active in permitted (fair-play verified) or Replay Mode sessions.
- Avoid claiming exact game state from incomplete or low-quality frames.
- Produces annotation pointers + tooltips for important raid developments (extends visual guidance beyond War Room).

**Activation:** `RAID_ACTIVE` detected + session authorization confirmed.

---

### 4.7 Upgrade and Economy Agent

**Role:** Plan feasible village progression based on resources, builders, army preferences, and war constraints.  
**Inputs:** Player profile + CoC API data + player memory + war schedule + Performance Analyst insights.  
**Outputs:** `ProgressionPlan` with prioritized upgrades, feasible timelines, conflict warnings, research priorities. Produces annotation pointers for buildings/resources on Village Planner screen.

**Workflow:**
1. Detect HOME_VILLAGE; extract visible resources and builder availability.
2. Retrieve player progression history, existing recommendations, commitments, army preferences from shared memory.
3. Evaluate resource affordability for potential upgrades.
4. Evaluate builder availability from recorded information.
5. Generate building upgrade recommendations: compatible with resources, builders, and known commitments.
6. Prioritize troop/spell research based on Performance Analyst's army preference insights.
7. Check war commitments; flag conflicts (e.g., hero upgrade before war).
8. Forward to scheduling engine: greedy feasible allocation for MVP (not globally optimal).
9. Reassess when player spends resources, builders complete, war schedule changes, or new battle history arrives.

**Key rule:** Receives army preference data from Performance Analyst via shared player memory. This creates the cross-domain intelligence loop.

**Activation:** `HOME_VILLAGE` detected OR manual planner request OR post-battle reassessment.

---

### 4.8 Performance Analyst Agent

**Role:** Record battle outcomes, identify patterns, and share historical intelligence with other agents.  
**Inputs:** `RAID_RESULT` event + final raid state from Live Guidance + historical records from SQLite.  
**Outputs:** Structured `BattleRecord`; updated `PlayerIntelligence` (army preferences, success patterns). Shared with **Battle Tactician AND Upgrade & Economy** via player memory.

**Workflow:**
1. Detect RAID_RESULT; identify relevant battle session.
2. Extract visible results via OCR + vision: stars, destruction %, observable result info.
3. Verify extracted values; mark uncertain values as unknown — never store unconfirmed data as confirmed.
4. Associate results with battle session (not disconnected numbers).
5. Store structured record in SQLite.
6. Identify patterns: recurring star counts, destruction rates, army correlations.
7. Share historical insights: Tactician uses for candidate strategies; Economy uses for research priorities; Orchestrator retrieves for workflow coordination.
8. Update player performance history.

**Activation:** `RAID_RESULT` detected.

---

### 4.9 Chief Reviewer Agent

**Role:** Final validation authority. Approves only supported recommendations; never approves failed ones regardless of revision count.  
**Inputs:** `CriticFeedback` + deterministic validator results + agent findings.  
**Outputs:** `ApprovedRecommendation` / `RejectedRecommendation` / `UnresolvedRecommendation` (after revision limit — never auto-approved). Sets `validation_status` on each annotation.

**Workflow:**
1. Receive candidate with player context.
2. Examine supporting evidence: is recommendation based on actual observations or stored info? Identify missing/uncertain information.
3. Route through Critic (independent examination; structured feedback if issues found).
4. Run deterministic rule engine: army capacity, resource availability, builder availability, upgrade costs, scheduling conflicts, known constraints.
5. Classify based on validation results:
   - **Approved:** Passes all known checks → publish.
   - **Rejected:** Fails important constraint → do not publish as valid.
   - **Revision Required:** Usable after correction → return to originating agent.
6. Return structured feedback for revision; limit to 2–3 cycles.
7. After limit: mark **Unresolved**. Display failure explanation to user. Never present as verified.
8. Publish approved recommendations via Orchestrator → mobile app. Rejected/Unresolved display relevant failure information.

**Critical rule:** The system does not falsely approve an output because the revision limit was reached.

**Activation:** Critic forwards a candidate for final validation.

---

## 5. Agent Collaboration Pipeline

```
GameEvent
    └─► Orchestrator (continuous; triggers reassessment on state changes)
            ├─► Scout ──► Battle Tactician ──────────────────────────────────► Critic
            │                                                                      │
            ├─► Upgrade & Economy ────────────────────────────────────────► Critic
            │                                                                      │
            ├─► Live Guidance ─────────────────────────────────────────────────── │
            │       └─► (raid developments with pointers + tooltips)              │
            └─► Performance Analyst ─► PlayerMemory ─► Tactician + Economy       │
                                                                                  ▼
                                                               Deterministic Rule Engine
                                                                          │
                                                                   Chief Reviewer
                                                                          │
                                        ┌─────────────────────────────────┤
                                        │            │                    │
                                   Approved       Rejected           Unresolved
                                        │            │                    │
                                      User    Failure display     Failure display
                                        │       (no approval)     (no approval)
                                   AnnotationSet
                                   SingleLineAdvice
                                   TTS voice-over
```

**Revision limit:** 2–3 cycles. After limit: Unresolved, never Approved.

---

## 6. Cross-Domain Intelligence Loop

```
Battle result → Performance Analyst → PlayerMemory
    ├─► Upgrade & Economy: army preferences → research priorities → updated capabilities
    └─► Battle Tactician: historical battle info → candidate strategy personalization
            └─► Future recommendations reflect actual player history and village state
```

This continuous feedback loop is a primary ELIXYR differentiator.

---

## 7. Deterministic Validation Rules

Synchronous Python rule engine. NOT an LLM call. Validates known constraints only.

| Check | Logic |
|---|---|
| Resource affordability | player_gold >= upgrade_cost AND player_elixir >= upgrade_cost |
| Builder availability | active_builder_count < max_builders |
| Upgrade prerequisites | required_th_level <= player_th_level |
| Hero availability | hero.is_upgrading == False (for war/battle recommendations) |
| Army capacity | total_capacity_used <= player_army_camp_space |
| Scheduling conflicts | upgrade_end_time overlaps with war_start_time |
| Upgrade duration | Calculate end date from start + upgrade_duration |
| War readiness | heroes available, army ready, spell capacity sufficient |

**Scheduler scope (MVP):** Greedy feasible allocation. Does not claim global optimality. What-if simulation is a stretch goal.

**Versioned game-rule data must be used.** Do not invent capacity or cost values.

---

## 8. Shared LangGraph State Schema

```python
class ElixyrState(TypedDict):
    # Identity
    event_id: str
    session_id: str
    workflow_id: str
    # Player
    player_tag: str
    player_snapshot: PlayerProfile
    # Observation
    current_screen: ScreenType
    current_frame_id: str
    observations: List[Observation]
    evidence_refs: List[str]
    # Pipeline state
    base_observation: Optional[BaseObservation]
    annotation_set: Optional[AnnotationSet]
    candidate_recommendation: Optional[CandidateRecommendation]
    critic_feedback: Optional[CriticFeedback]
    validator_result: Optional[ValidatorResult]
    final_recommendation: Optional[Union[ApprovedRecommendation, RejectedRecommendation, UnresolvedRecommendation]]
    # Memory and audit
    player_memory: PlayerMemory
    agent_activity_log: List[AgentActivity]
    revision_count: int
    final_status: Literal['approved', 'rejected', 'unresolved', 'in_progress']
```

---

## 9. Screen States

| ScreenType | Description | Triggers |
|---|---|---|
| `HOME_VILLAGE` | Player's own village view | Economy Agent |
| `WAR_SCREEN` | Clan War map | Scout + Tactician |
| `ENEMY_PREVIEW` | Specific enemy base inspection | Scout + Tactician |
| `RAID_ACTIVE` | Active battle in progress | Live Guidance + Tactician adaptive |
| `RAID_RESULT` | Post-battle results screen | Performance Analyst |
| `UNKNOWN` | No confident classification | No action — log and wait |

> Sub-contexts (barracks, builder base, research lab) are handled as derived Orchestrator routing logic from HOME_VILLAGE, not as separate top-level ScreenType values.

---

## 10. Contextual Visual Presentation System

> Full annotation spec: §15. This section defines the presentation architecture as a system.

### Three-Component Model

Every contextual annotation consists of exactly three components:

| Component | Description |
|---|---|
| **Pointer** | Visual indicator at exact game element location: arrow, circle, outline, or numbered marker |
| **Tooltip** | Explanatory paragraph shown when player taps the pointer; describes what the element is, why it matters, and how it relates to the recommendation |
| **Voice-over** | Android TextToSpeech reads the same `tooltip_text` aloud when activated. No separate AI-generated explanation; TTS reads exactly what the tooltip displays |

### Single-Line Advice

A separate, persistent UI element (banner or card) distinct from individual annotation tooltips. Provides one concise action sentence for the current game state. Produced by the agent that owns the current workflow.

### Agents That Produce Annotations

| Agent | Pointer types | Screen |
|---|---|---|
| Scout | Labels (structure identification), circles (key defences), regions (defensive zones) | War Room |
| Battle Tactician | Arrows (attack vectors), numbered markers (deployment order), regions (spell zones) | War Room |
| Live Guidance | Circles/regions (raid developments: timer, star zones) | Live Guidance screen |
| Upgrade & Economy | Labels (buildings), regions (resource stores) | Village Planner screen |

### Reusable Components

`AnnotationCanvas` and `AnnotationTooltip` must work across War Room, Live Guidance, and Village Planner screens. No screen-specific annotation rendering code.

---

## 11. Annotation Schema

```typescript
// mobile/src/types/annotations.ts

type PointerType = 'arrow' | 'circle' | 'region' | 'numbered_marker' | 'label';

interface NormalizedPoint {
  x: number;   // 0.0 – 1.0 relative to frame width
  y: number;   // 0.0 – 1.0 relative to frame height
}

interface Annotation {
  id: string;
  pointer_type: PointerType;
  origin: NormalizedPoint;             // Anchor: tail for arrow, centre for circle, top-left for region
  target?: NormalizedPoint;            // Arrow head, or region bottom-right
  radius?: number;                     // Normalized, for circle
  number?: number;                     // For numbered_marker
  color: string;                       // Hex; use ELIXYR palette
  label?: string;                      // Short display label (shown directly on pointer)
  tooltip_text: string;                // Explanatory paragraph — shown on tap AND read by TTS
  advice_line?: string;                // One concise action sentence (used in AdviceBanner)
  agent: string;                       // 'scout' | 'battle_tactician' | 'live_guidance' | 'upgrade_economy'
  confidence: number;                  // 0.0 – 1.0
  validation_status: 'verified' | 'unverified' | 'disputed';
  structure_id?: string;               // Links to detected structure in BaseObservation
  frame_id: string;                    // Source frame this annotation belongs to
  game_state_hash: string;             // For stale-detection: invalidate when hash changes
}

interface AnnotationSet {
  frame_id: string;
  frame_width: number;
  frame_height: number;
  session_id: str;
  annotations: Annotation[];
  advice_line?: string;                // Session-level single-line advice (from owning agent)
  generated_at: string;               // ISO timestamp
  workflow_id: string;
}
```

**Coordinate rules:**
- All coordinates are normalized (0.0–1.0) relative to source frame dimensions.
- Coordinates must come from actual structure detection. Never hardcoded or estimated.
- If a structure's position cannot be determined confidently, omit the annotation.
- Display `validation_status` truthfully.

**Dynamic lifecycle:**
- Annotations are associated with a `frame_id` and `game_state_hash`.
- When game state changes (new screen, new frame, end of session), Orchestrator invalidates the stale `AnnotationSet` before the mobile receives new annotations.
- Mobile removes all annotations when it receives an empty `AnnotationSet` or a session-end event.

---

## 12. API Contracts (Mobile ↔ Backend)

> Names are proposed implementation contracts (per DOCX §10). Claude may refine them consistently across both clients and server.

### REST Endpoints

```
GET    /health                           # Backend health check

POST   /players/connect                 # Register player tag, fetch CoC profile
GET    /players/{id}                    # Get cached player profile + preferences

POST   /sessions                        # Start observation session
GET    /sessions/{id}                   # Session status
POST   /sessions/{id}/stop              # Stop session, release capture resources

POST   /events                          # Receive structured game event from mobile
GET    /recommendations                 # Latest verified recommendations
GET    /recommendations/{id}            # Single recommendation detail + validation history

GET    /upgrades                        # Current upgrade plan
GET    /battles                         # Battle history
GET    /agent-runs                      # Recent agent activity log
```

### Visual Guidance Endpoints

```
GET    /annotations/latest              # Latest AnnotationSet for current session
GET    /annotations/{frame_id}          # AnnotationSet for specific frame
```

### WebSocket

```
WS /ws/{session_id}
  Mobile → Backend: { type: "frame", session_id, timestamp, data: base64_jpeg }
  Mobile → Backend: { type: "ping" }
  Backend → Mobile: { type: "event", screen_type, extracted_data, visual_regions }
  Backend → Mobile: { type: "recommendation", ...ApprovedRecommendation }
  Backend → Mobile: { type: "annotations", ...AnnotationSet }
  Backend → Mobile: { type: "annotations_invalidated", session_id, reason }
  Backend → Mobile: { type: "agent_update", agent_name, status, concise_summary }
  Backend → Mobile: { type: "pong" }
```

---

## 13. Data Schemas (Proposed Contracts)

All records are scoped to an authenticated or isolated demo session.

```python
# Player
player_id, tag, town_hall, preferences, api_snapshot, updated_at

# Observation
observation_id, session_id, screen_type, captured_at,
fields: Dict[str, Any], confidence: float, source: str, evidence_ref: str

# Event
event_id, session_id, type: str, observation_id, created_at, dedupe_key: str

# Recommendation
id, event_id, category, candidate: dict, assumptions: list,
evidence_refs: list, objections: list, checks: list,
revision_count: int, status: Literal['approved','rejected','unresolved'],
created_at

# Upgrade
id, target, cost, duration, builder_id, prerequisites,
planned_start, planned_end, status

# BattleResult
id, session_id, stars: int, destruction_pct: float, observed_at, source: str

# AgentRun
id, event_id, agent_name, status, started_at, finished_at, concise_summary: str
```

---

## 14. Mobile Screen Inventory

| Screen | Route Name | Key Features |
|---|---|---|
| Splash | `Splash` | ELIXYR branding |
| Onboarding - Tag | `OnboardingTag` | Player tag input + CoC API fetch |
| Onboarding - Profile | `OnboardingProfile` | Confirm profile; allow manual correction of uncertain values |
| Onboarding - Permissions | `OnboardingPermissions` | Explain all permissions; request them |
| Home Dashboard | `Home` | Profile, resources (timestamped), Observer status, Start/Stop, recent insights, agent status |
| War Room | `WarRoom` | Observed frame + AnnotationCanvas (Scout + Tactician), candidate plan, assumptions, review status |
| Live Guidance | `LiveGuidance` | Current stars/destruction/timer, AnnotationCanvas (Live Guidance pointers), AdviceBanner |
| Village Planner | `VillagePlanner` | Upgrade queue, resource constraints, builder timeline, war conflicts, AnnotationCanvas (Economy) |
| Agent Network | `AgentNetwork` | Agent status, event timeline, outputs, Critic objections, revision history, Chief Reviewer decision |
| Performance Centre | `PerformanceCentre` | Battle history, stars, destruction trends, army patterns |
| Settings | `Settings` | Permissions, monitoring controls, data retention, TTS preferences, backend connection |

> Include: loading, empty, offline, permission-denied, and error states for every screen.  
> No fake live indicators.

---

## 15. Privacy and Permission Model

| Permission | Purpose | When Requested |
|---|---|---|
| `FOREGROUND_SERVICE` | Run Observer service in background | Onboarding |
| `MEDIA_PROJECTION` | Screen capture authorization (per session) | First companion start |
| `SYSTEM_ALERT_WINDOW` | Floating overlay (stretch goal only) | Settings |
| `POST_NOTIFICATIONS` | Recommendation notifications | Onboarding |
| `INTERNET` | Backend + CoC API | Onboarding |

**Hard constraints:**
- Prefer single-app capture where supported; if game-only capture cannot be ensured, use Replay Mode.
- Raw frames are transient; selected cloud uploads must be explicitly disclosed.
- No raw frames stored beyond session processing.
- No game inputs automated. No account credential collection. No game modification.
- No unrelated app capture. No hidden monitoring.
- Live competitive guidance requires Supercell fair-play verification. Use Replay Mode for demo until verified.

---

## 16. Technical Reliability

### Missing and Uncertain Data

- Unknown OCR values remain unknown — never substituted with assumptions.
- Stale observations do not replace newer state. Use `captured_at` timestamps and `dedupe_key` for ordering.
- Never overwrite a newer observation with an older event.
- Uncertain extracted fields are stored with low confidence; displayed with explicit uncertainty indicators.
- Track timestamps, confidence, and source for every extracted field.

### Error States

| Failure | Behaviour |
|---|---|
| Backend unreachable | Show "ELIXYR offline" state; cache last successful state; allow retry |
| CoC API rate limit | Use cached player profile; show staleness timestamp |
| Gemini model failure | Mark dependent observations as unverified; do not substitute mock output |
| OCR failure | Mark field as unknown; continue with available data |
| Duplicate events | Use `dedupe_key`; Orchestrator suppresses duplicate work |
| MediaProjection loss | Stop foreground service; show permission-revoked state |
| Invalid player tag | Show actionable error state; allow re-entry |
| Agent revision limit reached | Mark recommendation Unresolved; display failure explanation; never auto-approve |

### Replay Mode

If native capture is unavailable or fair-play compliance is unconfirmed:
- Load prerecorded game footage from `fixtures/`
- Display persistent "Replay Mode" label in UI — never hidden
- Same pipeline runs (Observer → Orchestrator → Agents → Validation → Recommendation)
- Never claim replay results are live observations

### Data Provenance

- Every observation carries: `observation_id`, `session_id`, `screen_type`, `captured_at`, `confidence`, `source`
- Every recommendation carries: `evidence_refs` (list of observation IDs used), `assumptions`, `revision_count`
- Agent activity log captures: `agent_name`, `status`, `started_at`, `finished_at`, `concise_summary`

---

## 17. Environment Variables

```bash
# .env — never commit. Use .env.example as template.
COC_API_KEY=            # https://developer.clashofclans.com (server-side only)
GEMINI_API_KEY=         # https://aistudio.google.com (server-side only)
GEMINI_MODEL=           # e.g. gemini-1.5-flash (configurable)
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DATABASE_URL=sqlite:///./elixyr.db
SECRET_KEY=             # Random string for session tokens
DEBUG=false
REPLAY_MODE=false       # Set true to use fixture inputs
```

---

## 18. MVP Scope (Core — 24-Hour Deliverables)

| # | Feature |
|---|---|
| 1 | Installable Android APK |
| 2 | Player profile connection (CoC API) or labeled fixture demo |
| 3 | Consent-aware observation (MediaProjection) or explicit Replay Mode |
| 4 | Automatic event routing (screen classification → agent activation) |
| 5 | Functioning village workflow (Economy → Critic → Validator → Chief Reviewer) |
| 6 | Functioning war workflow (Scout → Tactician → Critic → Validator → Chief Reviewer) |
| 7 | Deterministic validator-driven revision loop |
| 8 | Shared persistence (SQLite — recommendations, battle history, player memory) |
| 9 | Performance Analyst → feeds Economy + Tactician via player memory |
| 10 | Agent status and recommendations displayed in app |
| 11 | Visual pointers + interactive explanatory tooltips (AnnotationCanvas — War Room) |
| 12 | Single-line advice (AdviceBanner) |
| 13 | Tooltip voice-over (Android TTS) |
| 14 | Dynamic annotation invalidation on state changes |
| 15 | Basic notifications (if feasible) |

**Demonstrate the actual pipeline — not a static UI.**

### Additional Innovations (beyond core scope — implement if time allows)

- Cross-domain intelligence loop (Analyst → Tactician + Economy)
- Predictive conflict detection (war schedule vs. hero upgrade)
- Persistent adaptive player memory
- Confidence-aware intelligence (evidence quality, uncertainty indicators)
- Adaptive player profiling (playstyle identification)
- Resource-efficient agent activation (cooldowns, caching, deduplication)
- Explainable multi-agent intelligence (visible objections + revision history)
- 7-day progression timeline

### Stretch Goals (do not let these block core demo)

- Floating overlay companion (WindowManager)
- What-if simulation
- Advanced vision/OCR for base layout
- 30-day progression timeline
- Extended analytics
- Cloud deployment / signed release APK
- Live battle guidance (pending fair-play verification)
- Native overlay drawing annotations over live game

---

## 19. Team Allocation

| Member | Primary Responsibility |
|---|---|
| Member 1 | React Native UI, navigation, data integration, APK smoke testing |
| Member 2 | Kotlin observer, consent flow, foreground service, replay input, native bridge |
| Member 3 | LangGraph, specialist prompts, structured outputs, revision loop |
| Member 4 | FastAPI, official CoC API, SQLite, rule engine, scheduler |

---

## 20. 24-Hour Development Timeline

| Hours | Activities |
|---|---|
| 0–3 | Initialize repo, define contracts, APK skeleton, backend health check |
| 3–9 | Parallel core modules (all four members) |
| 9–15 | Integrate event pipeline and validation loop |
| 15–20 | End-to-end test, notifications, failure states |
| 20–24 | Stabilize APK, demo fixtures, presentation prep |

Times are planning estimates. Prioritize integration over optional features.

---

## 21. Acceptance Criteria

| # | Criterion |
|---|---|
| 1 | APK installs and launches on target Android phone; backend reachable over configured network |
| 2 | Consent denial, revocation, and Stop action leave no active capture session |
| 3 | Replay Mode is clearly and persistently labeled; duplicate frames do not trigger duplicate jobs |
| 4 | Unknown OCR values remain unknown; stale events do not replace newer state |
| 5 | Invalid capacity and war-conflicting upgrade fixtures cause rejection and visible revision |
| 6 | Revision limit produces Unresolved status, not false approval |
| 7 | Results persist across app restart; history and player records remain isolated |
| 8 | Backend outage, invalid player tag, API rate limit, and model failure produce actionable error states |
| 9 | No credentials in APK or Git; no unrelated app capture; no automatic game actions |
| 10 | Annotated blueprint displays in War Room with toggle and tap-to-tooltip interaction |
| 11 | Single-line advice banner updates when game state changes |
| 12 | Voice-over reads tooltip_text; TTS does not generate separate AI explanations |
| 13 | Outdated annotations are removed when session ends or game state changes |

---

## 22. Open Decisions and Constraints

| Decision | Status |
|---|---|
| Android version target / device compatibility | Confirm by Day 1 |
| Backend hosting for demo (LAN IP / ngrok / VPS) | Confirm by Day 1 |
| Screen sub-state routing (BARRACKS etc.) | Derived Orchestrator logic from HOME_VILLAGE |
| Live battle guidance fair-play status | Build behind Replay Mode; live pending Supercell confirmation |
| Annotation rendering library | `react-native-svg` for MVP; Skia only if performance testing shows need |
| Gemini model version | Use configurable GEMINI_MODEL env var |

---

## 23. Development Rules

See `CLAUDE.md` §9 for the authoritative rule list. Summary:

- Inspect existing code before modifying.
- Do not silently remove features.
- Do not change the tech stack without written justification.
- Do not create duplicate implementations.
- Do not hardcode AI responses and present them as real.
- Label mock/demo/Replay Mode data explicitly and persistently.
- Do not claim planned features are implemented.
- Prioritize end-to-end working functionality over UI polish.
- Keep modules independently testable.
- Coordinate with parallel team development (4 developers).
- Never publish an Unresolved recommendation as Approved.

---

*Last updated: 2026-12-04 | Session: Scope reconciliation against original PDF*  
*Source documents: "Elixyr Scope writing.pdf" + "ELIXYR_Full_Project_Scope.docx"*
