# ELIXYR — Development Plan

> Ten-phase roadmap for the complete ELIXYR product. Stretch goals are part of the full roadmap and are not omitted.
>
> Status key: 🔴 Not Started | 🟡 In Progress | 🟢 Complete | ⚠️ Blocked

---

## Phase 1 — Project Foundation and Architecture 🟢 Complete

**Objective:** Establish the full technical foundation — backend running, mobile scaffolded, schemas defined, DB initialized, connectivity verified.

### Backend Tasks
- [x] Create directory structure (`backend/`, `schemas/`, `database/`, `api/`, `agents/`, `validators/`, `workflows/`, `services/`, `tests/`)
- [x] Python 3.10 virtual environment (`backend/venv/`)
- [x] `requirements.txt` with all dependencies
- [x] `config.py` — Pydantic Settings (env var management)
- [x] `main.py` — FastAPI application with lifespan, CORS, logging
- [x] `GET /health` — health-check endpoint
- [x] Modular API routing (`api/routes.py`)
- [x] All Pydantic schemas: `game_state.py`, `player.py`, `recommendation.py`, `annotations.py`, `events.py`
- [x] LangGraph shared state schema (`workflows/state.py`)
- [x] SQLite database: `database/db.py` (async engine, session), `database/models.py` (all 7 record types)
- [x] CoC API service foundation (`services/coc_api.py`)
- [x] Gemini + LangGraph integration stubs (`services/gemini.py`, `workflows/state.py`)
- [x] Logging and global exception handling
- [x] Initial tests: `tests/test_health.py`, `tests/test_schemas.py`

### Mobile Tasks
- [ ] React Native CLI init (`mobile/` — TypeScript, bare workflow)
- [ ] Update `.gitignore` for bare RN project
- [ ] Install NativeWind, React Navigation, Zustand
- [ ] Bottom tab navigation (5 tabs) + Stack navigator
- [ ] Design system / theme (`src/theme/index.ts`)
- [ ] Shared TypeScript interfaces mirroring backend schemas (`src/types/`)
- [ ] Backend API client (`src/services/api.ts`)
- [ ] WebSocket service foundation (`src/services/websocket.ts`)
- [ ] Loading, error, offline state components
- [ ] Home screen stub — displays health-check connectivity status

### Repository Tasks
- [x] `fixtures/` directory with labeled replay inputs
- [x] `.env.example`
- [ ] Updated `.gitignore` (bare RN + Python)
- [ ] `README.md` with setup + run instructions for all 4 developers
- [x] Naming conventions established; API contracts finalized

**Dependencies:** None (first phase)

**Implementation Files:**
- `backend/main.py`, `backend/config.py`, `backend/requirements.txt`
- `backend/schemas/*.py`, `backend/database/*.py`, `backend/api/*.py`
- `backend/services/coc_api.py`, `backend/services/gemini.py`
- `backend/workflows/state.py`, `backend/tests/*.py`
- `mobile/` (full React Native project)
- `.env.example`, `fixtures/`, `DEVELOPMENT_PLAN.md`

**Developer Allocation:**
- Member 1: Mobile init, navigation, theme, TypeScript types
- Member 2: (standby for Phase 4 Kotlin)
- Member 3: Backend schemas, LangGraph state, Gemini stub
- Member 4: FastAPI main, database, CoC API service, tests

**Acceptance Criteria:**
1. `uvicorn main:app` starts without errors from `backend/`
2. `GET /health` returns `{"status": "healthy"}`
3. All schema tests pass: `pytest tests/`
4. Database initializes: tables created on startup
5. React Native app builds (TypeScript compiles; `npx react-native run-android` or Metro starts)
6. Mobile home screen successfully calls `/health` and displays connected status
7. `.env.example` present; no credentials committed

---

## Phase 2 — Complete Mobile Frontend 🟢 Complete

**Objective:** All 10+ application screens implemented with correct navigation, states, and ELIXYR design identity.

### Tasks
- [x] All screens: Splash, OnboardingTag, OnboardingProfile, OnboardingPermissions, Home, WarRoom, LiveGuidance, VillagePlanner, WhatIfSimulator, AgentNetwork, PerformanceCentre, Settings
- [x] Loading, empty, error states on every screen
- [x] Full navigation: 5-tab bottom nav + Stack (Splash → Onboarding×3 → Main → modals)
- [x] 5 Zustand stores: playerStore, sessionStore, agentStore, recommendationStore, settingsStore
- [x] Theme system: `src/theme/index.ts` (Colors, FontSize, Spacing, BorderRadius)
- [x] 17 reusable common components + barrel export
- [x] 5 annotation components: AnnotationCanvas, AnnotationPointer, AnnotationTooltip, AdviceBanner, GameFrameViewer
- [x] SVG annotation canvas with normalized coords, all 5 pointer types, tooltip modal + TTS hook
- [x] Demo fixture pipeline: `fixtures.ts` explicitly labeled; demo toggle on every screen
- [x] Replay Mode badge prominent on all live-capture screens
- [x] TypeScript: 0 errors

**Dependencies:** Phase 1 mobile complete

**Developer Allocation:** Member 1 primary; Member 3 support

**Acceptance Criteria:**
- [x] All screens navigable from bottom tabs and stack nav
- [x] Design matches spec (dark theme, crimson accent, gold accent)
- [x] Empty/error states present on every screen
- [x] Demo data clearly labeled — never presented as real
- [x] TypeScript compiles with 0 errors

---

## Phase 3 — Backend and Data Infrastructure 🟢 Complete

**Objective:** Full database schema, all API routes, WebSocket handler, complete CoC API integration, player memory service.

### Tasks
- [x] All 7 SQLAlchemy models fully implemented with relationships
- [x] Repository abstraction layer (`database/repositories.py`) — all CRUD ops + data retention
- [x] All REST endpoints: `/players/connect`, `/players/{tag}/profile`, `/players/{tag}/memory`, `/sessions`, `/events`, `/recommendations`, `/upgrades`, `/battles`, `/agent-runs`, `/annotations/latest`, `/clans/{tag}`, `/clans/{tag}/war`, `/knowledge/buildings`, `/knowledge/troops`
- [x] Readiness endpoint: `GET /api/ready`
- [x] WebSocket handler (`api/websocket.py`) — session auth, heartbeats, player isolation, reconnect, all message types
- [x] CoC API complete: player fetch, clan data, war data, retries (3×), rate-limit handling, 5-min cache
- [x] Player memory service (`services/player_memory.py`) — playstyle classification, army preference inference, Performance Analyst → Tactician + Economy
- [x] Replay mode service (`services/replay_mode.py`) — demo sequence, fixture pipeline foundation
- [x] Session manager (`services/session_manager.py`) — token auth, TTL, in-memory registry, purge
- [x] Game knowledge catalogue (`knowledge/game_data.py`) — buildings, troops, heroes, spells, TH prerequisites, upgrade cost estimates
- [x] Deterministic validators: resource, builder, hero/army, scheduling engine (`validators/`)
- [x] 7-day greedy upgrade scheduler (`validators/scheduling_engine.py`) — explicitly non-optimal
- [x] Gemini service: retry logic (3×), usage tracking, advice line generation
- [x] Request validation, structured error responses, secrets never logged
- [x] Frontend integration: all new endpoints wired in `api.ts`; `websocket.ts` upgraded with auth + reconnect
- [x] TypeScript types extended to cover all backend contracts (`types/api.ts`)
- [x] Tests: 71 passing (database, routes, validators, player memory, session manager)
- [x] TypeScript: 0 errors; Metro bundle: verified

**Dependencies:** Phase 1 backend complete

**Developer Allocation:** Member 4 primary; Member 3 support

**Acceptance Criteria:**
- [x] All endpoints return correct responses
- [x] WebSocket authenticates and accepts frame messages
- [x] CoC API player fetch works with valid key (graceful fallback without key)
- [x] Player memory persists across sessions
- [x] Replay mode builds demo sequence from service
- [x] 71 tests pass, 0 TypeScript errors, Metro bundle compiles

---

## Phase 4 — Game Observer and Visual Recognition 🟢 Complete (Python pipeline + Kotlin written; NDK required for Kotlin compilation)

**Objective:** Authorized screen capture, frame processing pipeline, screen classification, visual coordinate extraction, Replay Mode.

### Tasks
- [x] Kotlin foreground service (`ObserverService.kt`) with MediaProjection — written; compiles when NDK installed
- [x] Consent flow: Android capture dialog integration — `NativeBridge.kt` `requestScreenCapture()` triggers permission dialog
- [x] Frame sampling (max 2fps, `MIN_FRAME_INTERVAL_MS=500`) with JPEG 70% compression
- [x] OCR normalizer (`backend/services/ocr_normalizer.py`) — K/M/B, timers, percentages, fractions, stars, TH levels
- [x] Screen classifier (`backend/services/screen_classifier.py`) — heuristic first (keyword rules), Gemini fallback when confidence < 0.75
- [x] Screen classifier: HOME_VILLAGE / WAR_SCREEN / ENEMY_PREVIEW / RAID_ACTIVE / RAID_RESULT / UNKNOWN
- [x] 6 screen-specific extractors (`backend/services/extractors/`) — one per ScreenType
- [x] Visual structure detection (`backend/services/visual_structure.py`) — coordinates from OCR bounding boxes, never hardcoded
- [x] React Native bridge module (`NativeBridge.kt` + `NativeBridgePackage.kt`) — written; registered in MainApplication.kt
- [x] Observer module types (`mobile/src/types/observer.ts`) + JS bridge (`mobile/src/native/ObserverBridge.ts`)
- [x] Frame processing pipeline (`backend/services/frame_processor.py`) + event emitter (`backend/services/event_emitter.py`)
- [x] Game Observer agent (`backend/agents/observer.py`)
- [x] Replay Mode: 5-step demo sequence, 6 fixture JSON files, `replay_runner.py`, all marked `is_replay=True`
- [x] Observer store (`mobile/src/store/observerStore.ts`) + Home screen observer status panel
- [x] 3 new API endpoints: `POST /observations`, `POST /observations/replay-sequence`, `GET /observations/fixtures`
- [x] `GameObservation` schema (`backend/schemas/observation.py`)
- [x] AndroidManifest.xml updated: FOREGROUND_SERVICE, mediaProjection service declaration

**NDK blocker:** Kotlin code is written and architecturally complete. It cannot be compiled or run on a device until NDK is installed. Compile + device test deferred to Phase 10.
NDK install: `sdkmanager "ndk;26.1.10909125" "cmake;3.22.1"` or via Android Studio SDK Manager.

**Developer Allocation:** Member 2 primary

**Acceptance Criteria Verification:**
- [x] Python pipeline processes frames and produces `GameObservation` — verified via 163 passing tests
- [x] Screen classified correctly for all 6 screen types from fixture OCR blocks
- [x] Replay Mode 5-step demo sequence exercises all screen types end-to-end
- [x] All visual coordinates normalized to [0.0, 1.0] from OCR bounding boxes
- [x] Event emitter produces correct events (SCREEN_CHANGED, RESOURCES_OBSERVED rate-limited, etc.)
- [x] TypeScript exit 0; Metro bundle compiles clean
- [ ] Foreground service starts with persistent notification — deferred to Phase 10 (NDK required)
- [ ] MediaProjection consent dialog appears on device — deferred to Phase 10 (NDK required)
- [ ] Stop action releases capture on device — deferred to Phase 10 (NDK required)

---

## Phase 5 — Complete Multi-Agent Intelligence 🔴 Not Started

**Objective:** All 9 LangGraph agents implemented with full workflows, revision loops, and cross-domain feedback.

### Tasks
- [ ] Game Observer agent (`agents/observer.py`) — event emission with visual regions
- [ ] Orchestrator (`agents/orchestrator.py`) — continuous routing, stale invalidation, reassessment
- [ ] Scout (`agents/scout.py`) — 7 sub-analyses, minimum-objective framing, `AnnotationSet` output
- [ ] Battle Tactician (`agents/battle_tactician.py`) — tactical annotations, RAID_ACTIVE adaptation
- [ ] Critic (`agents/critic.py`) — 10-step validation workflow, structured feedback, 2–3 cycle cap
- [ ] Live Guidance (`agents/live_guidance.py`) — raid monitoring, raid development annotations
- [ ] Upgrade & Economy (`agents/upgrade_economy.py`) — progression plan, village annotations
- [ ] Performance Analyst (`agents/performance_analyst.py`) — battle records, shares with Tactician + Economy
- [ ] Chief Reviewer (`agents/chief_reviewer.py`) — Approved/Rejected/Unresolved (never auto-approve)
- [ ] LangGraph battle workflow (`workflows/battle_workflow.py`)
- [ ] LangGraph village workflow (`workflows/village_workflow.py`)
- [ ] ElixyrState passing between all agents
- [ ] Cross-domain feedback loop verified end-to-end with fixture

**Dependencies:** Phase 1 + Phase 3 complete; Gemini API key configured

**Developer Allocation:** Member 3 primary; Member 4 support

**Acceptance Criteria:**
- Full village workflow runs with fixture: Economy → Critic → Validator → Chief Reviewer → Recommendation
- Full battle workflow runs with fixture: Scout → Tactician → Critic → Validator → Chief Reviewer
- Performance Analyst shares insights with both Tactician and Economy
- Revision limit at 2–3 cycles; failed recommendation marked Unresolved
- Agent activity log populated on each run

---

## Phase 6 — Deterministic Validation and Predictive Planning 🔴 Not Started

**Objective:** Complete rule engine, conflict detection, feasible scheduling, 7-day progression timeline.

### Tasks
- [ ] Resource affordability validator (`validators/resource_validator.py`)
- [ ] Builder availability validator (`validators/builder_validator.py`)
- [ ] Hero/army capacity validator (`validators/hero_validator.py`)
- [ ] Upgrade prerequisite checks
- [ ] War conflict detection (hero upgrade vs war schedule)
- [ ] Greedy feasible scheduler (`validators/scheduling_engine.py`) — 7-day timeline
- [ ] Predictive conflict detection (alerts before player commits)
- [ ] 7-day progression plan generation
- [ ] All validators integrated into Chief Reviewer pipeline
- [ ] Fixture-driven test: invalid army capacity → Rejected; war conflict → Unresolved
- [ ] (Stretch) What-if simulation engine
- [ ] (Stretch) 30-day timeline

**Dependencies:** Phase 5 (Chief Reviewer integration)

**Developer Allocation:** Member 4 primary

**Acceptance Criteria:**
- Invalid army composition → validation fails → Rejected (not approved)
- Hero upgrade during war → conflict detected → Unresolved
- 7-day plan generated from fixture data
- Scheduler does not claim global optimality

---

## Phase 7 — Contextual Visual and Voice Guidance 🔴 Not Started

**Objective:** Complete annotation rendering pipeline — pointer + tooltip + voice-over — across all three screens. Dynamic lifecycle.

### Tasks
- [ ] `AnnotationCanvas.tsx` — SVG layer over frame image (react-native-svg)
- [ ] `AnnotationPointer.tsx` — arrow, circle, region, numbered marker rendering
- [ ] `AnnotationTooltip.tsx` — paragraph card on tap with agent name, confidence, validation status
- [ ] `AdviceBanner.tsx` — persistent single-line advice strip
- [ ] Android TTS integration via Kotlin (`TtsModule.kt`)
- [ ] Voice-over button: activates TTS to read `tooltip_text` (no separate AI call)
- [ ] War Room screen: AnnotationCanvas with Scout + Tactician annotations
- [ ] Live Guidance screen: AnnotationCanvas with Live Guidance annotations
- [ ] Village Planner screen: AnnotationCanvas with Economy annotations
- [ ] Annotation toggle (show/hide all)
- [ ] Tap-to-select individual annotation + tooltip display
- [ ] Dynamic lifecycle: annotations invalidated on game state change
- [ ] WebSocket `annotations_invalidated` message handling
- [ ] Validation status visual indicators (verified / unverified / disputed)
- [ ] (Stretch) Native Android overlay (`OverlayService.kt`) — requires SYSTEM_ALERT_WINDOW + fair-play verification

**Dependencies:** Phase 2 (screens), Phase 3 (WebSocket), Phase 5 (agent annotation output)

**Developer Allocation:** Member 1 (mobile annotations), Member 2 (Kotlin TTS module)

**Acceptance Criteria:**
- War Room displays annotation layer over captured frame
- Tap opens tooltip with paragraph text, agent name, confidence
- Voice-over button reads tooltip text via TTS
- Annotations removed when game state changes
- AdviceBanner updates on new recommendation
- Unverified annotations show amber/warning indicator

---

## Phase 8 — Adaptive Intelligence and Persistent Memory 🔴 Not Started

**Objective:** Persistent player memory, adaptive profiling, confidence-aware intelligence, predictive innovations.

### Tasks
- [ ] Persistent player memory service (full implementation with query API)
- [ ] Player memory written after every battle + recommendation
- [ ] Army preference inference from battle history
- [ ] Playstyle classification (war / farming / trophy / balanced)
- [ ] Confidence scores on all recommendations and annotations
- [ ] Uncertainty indicators in UI: missing info, observation quality, evidence refs
- [ ] Predictive conflict detection (surface alerts before player acts)
- [ ] Cross-domain feedback loop verified: Performance Analyst → both Tactician + Economy
- [ ] Manual value correction on onboarding profile screen
- [ ] (Stretch) What-if simulation: hypothetical upgrade → deterministic outcome projection
- [ ] (Stretch) What-if UI in Village Planner

**Dependencies:** Phase 5 + Phase 6

**Developer Allocation:** Member 3 primary

**Acceptance Criteria:**
- Player memory persists after app restart
- 3+ battles recorded → playstyle classified
- Tactician recommendations reference historical army preferences
- Economy recommendations reference army preference from Performance Analyst
- All recommendations display confidence score and evidence references

---

## Phase 9 — Complete Real-Time Integration 🔴 Not Started

**Objective:** Full end-to-end pipeline from authorized frame capture through agent output to mobile display, including notifications.

### Tasks
- [ ] Full frame → event → agent → validation → recommendation → mobile loop verified
- [ ] WebSocket stability: reconnection, heartbeat, session recovery
- [ ] Push notifications for new recommendations
- [ ] Agent Network screen: live event timeline, Critic objections, revision history, Chief Reviewer decision
- [ ] Performance Centre: battle history, stars/destruction trends, army pattern visualization
- [ ] Replay Mode: full fixture-driven demo showing complete pipeline with visible label
- [ ] Duplicate event suppression in Orchestrator
- [ ] Error states: backend down, CoC API rate limit, Gemini failure, OCR failure — all show actionable UI
- [ ] (Stretch) Floating overlay companion
- [ ] (Stretch) Native annotation overlay over live game

**Dependencies:** All previous phases

**Developer Allocation:** All 4 members

**Acceptance Criteria:**
- Fixture-driven demo runs complete pipeline end-to-end
- Push notification appears on new Approved recommendation
- Backend outage → "ELIXYR offline" state in mobile
- All 13 acceptance criteria from PROJECT_SCOPE.md §21 pass

---

## Phase 10 — Testing, Optimization and Deployment 🔴 Not Started

**Objective:** Stable, installable APK; all acceptance criteria verified; demo ready.

### Tasks
- [ ] Full end-to-end pytest suite (all agents, validators, routes)
- [ ] React Native performance testing (annotation rendering)
- [ ] APK debug build: `./gradlew assembleDebug`
- [ ] APK install and launch verification on Android device or emulator
- [ ] Fixture-based demo: complete pipeline with labeled Replay Mode
- [ ] Demo script documentation
- [ ] Signing configuration for release APK (optional — debug acceptable for hackathon)
- [ ] All secrets verified: nothing in APK, nothing in Git
- [ ] README finalized: install + run instructions for all 4 members (including Windows developers)
- [ ] Server address configuration documented for physical Android device
- [ ] CLAUDE.md implementation status updated to final

**Dependencies:** All previous phases

**Developer Allocation:** All 4 members

**Acceptance Criteria:**
- APK installs on Android API 24+ device or emulator
- All 13 acceptance criteria from PROJECT_SCOPE.md §21 pass
- No credentials in repo
- Demo fixtures clearly labeled "Replay Mode"
- Presentation-ready demo flow documented

---

## Summary Table

| Phase | Status | Owner(s) | Key Deliverable |
|---|---|---|---|
| 1 — Foundation | 🟢 Complete | All | Running backend + scaffolded mobile |
| 2 — Mobile Frontend | 🟢 Complete | M1, M3 | All 12 screens |
| 3 — Backend Infrastructure | 🟢 Complete | M4, M3 | All routes + DB + CoC API |
| 4 — Observer | 🟢 Complete | M2 | Python pipeline + Kotlin written; NDK deferred |
| 5 — Multi-Agent | 🔴 Not Started | M3, M4 | 9 agents + LangGraph workflows |
| 6 — Validation | 🔴 Not Started | M4 | Rule engine + 7-day timeline |
| 7 — Visual Guidance | 🔴 Not Started | M1, M2 | AnnotationCanvas + TTS |
| 8 — Adaptive Memory | 🔴 Not Started | M3 | Player memory + profiling |
| 9 — Real-Time Integration | 🔴 Not Started | All | Full pipeline + notifications |
| 10 — Testing + Deploy | 🔴 Not Started | All | APK + demo |

---

*Created: 2026-12-05 | Phase 1 in progress*
