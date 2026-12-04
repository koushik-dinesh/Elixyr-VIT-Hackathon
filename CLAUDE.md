# CLAUDE.md — ELIXYR Development Instructions

> **Primary development instruction file for ELIXYR.** Read at the start of every session. Update when architectural decisions, feature requirements, or milestone statuses change.
>
> Extended technical specs, agent definitions, API contracts, screen inventory, and acceptance criteria: **[docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)**  
> Conflict audit log: **[docs/SCOPE_RECONCILIATION.md](docs/SCOPE_RECONCILIATION.md)**
>
> **Source of truth priority:** Original PDF scope → DOCX product decisions → these docs. Where functional requirements conflict, the original PDF takes precedence unless explicitly approved.

---

## 1. Project Identity

**ELIXYR** — Autonomous, context-aware, multi-agent AI gaming companion for Clash of Clans.

| Field | Value |
|---|---|
| Team | CODE RED |
| Hackathon | Clash of Commits — VIT Chennai |
| Problem Statement | PS-AI-03 — Autonomous Team of AI Problem-Solvers (Clash of Clans AI War Room) |
| Deliverable | Functional Android APK |
| Duration | 24 hours (4–5 December 2026) |
| Team | 4 developers |

ELIXYR is **not** a chatbot, a collection of independent agents, or a static gaming dashboard. It is an event-driven, multi-agent system that proactively observes authorized game state and delivers personalized intelligence — without automating game inputs or bypassing platform restrictions.

**This specification is a plan, not evidence of implemented functionality.**

---

## 2. Technology Stack

### Mobile (React Native CLI — Bare Workflow. NOT Expo managed. NOT Expo Go.)
- **Language:** TypeScript
- **Styling:** NativeWind (Tailwind CSS for React Native)
- **Navigation:** React Navigation (Stack + Bottom Tabs)
- **Native Android:** Kotlin
- **Screen observation:** Android MediaProjection API
- **Background execution:** Android Foreground Service
- **Image change detection:** OpenCV (optional, local)
- **OCR:** Google ML Kit (text recognition)
- **Visual annotations:** `react-native-svg` (MVP); `@shopify/react-native-skia` (stretch if perf needed)
- **Floating UI:** Android WindowManager (stretch goal)
- **Notifications:** Android Notification API
- **Voice:** Android TextToSpeech — reads `tooltip_text` directly; no separate AI call
- **Build:** Android Studio + Gradle → APK

> The `.gitignore` currently uses an Expo template. Replace when initializing React Native CLI project.

### Backend (Python)
- **Framework:** FastAPI
- **AI Orchestration:** LangGraph
- **Multimodal AI:** Gemini Flash — model identifier is configurable via env var
- **Database:** SQLite (aiosqlite / SQLAlchemy)
- **Validation:** Pydantic v2
- **Game data:** Official Clash of Clans REST API (server-side only; key never in APK)
- **Real-time:** WebSockets (FastAPI native)
- **Vision:** OpenCV (Python, optional)
- **Testing:** pytest + recorded fixtures
- **Replay input:** `backend/services/replay_mode.py` (prerecorded fixture pipeline)

> The Python backend runs on a server. It is **NOT bundled in the APK**.  
> **CoC API does NOT provide live raid frames, exact building positions, current resources, or builder timers.** Use observed or manually confirmed values only.

---

## 3. Repository Structure

```
Elixyr/
├── CLAUDE.md                        ← This file
├── README.md                        ← Setup, APK gen, server config, env vars
├── .env.example
├── docs/
│   ├── PROJECT_SCOPE.md             ← Full specs (agents, API, screens, acceptance criteria)
│   └── SCOPE_RECONCILIATION.md      ← Conflict audit log
├── fixtures/                        ← Labeled replay inputs for demo / CI
├── mobile/
│   ├── android/                     ← Kotlin: ObserverService, NativeBridge, (OverlayService stretch)
│   ├── src/
│   │   ├── screens/                 ← Splash, Onboarding×3, Home, WarRoom, LiveGuidance,
│   │   │                              VillagePlanner, AgentNetwork, PerformanceCentre, Settings
│   │   ├── components/
│   │   │   ├── annotations/         ← AnnotationCanvas, AnnotationPointer, AnnotationTooltip, AdviceBanner
│   │   │   └── ...
│   │   ├── navigation/
│   │   ├── services/                ← api.ts, websocket.ts
│   │   ├── store/
│   │   ├── native/                  ← JS bridge to Kotlin
│   │   ├── hooks/
│   │   └── types/
│   │       ├── annotations.ts       ← Annotation schema (matches backend Pydantic exactly)
│   │       └── ...
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── agents/                      ← 9 LangGraph agent implementations
│   ├── workflows/                   ← battle_workflow.py, village_workflow.py
│   ├── schemas/                     ← game_state.py, player.py, recommendation.py,
│   │                                  annotations.py, events.py
│   ├── validators/                  ← resource, builder, hero validators + scheduling_engine.py
│   ├── services/                    ← coc_api.py, vision.py, player_memory.py, replay_mode.py
│   ├── database/                    ← models.py, db.py
│   ├── api/                         ← routes.py, websocket.py
│   └── tests/
└── requirements.txt
```

---

## 4. Nine Agent System

| # | Agent | Minimum Objective / Primary Role | Activation |
|---|---|---|---|
| 1 | **Game Observer** | Screen classification; extract visible fields; preserve visual coordinates for annotation layer | Continuous |
| 2 | **Orchestrator** | Continuous event-driven routing; reassess on state changes; invalidate stale recommendations | Every `GameEvent` |
| 3 | **Scout** | Analyze enemy base; minimum objective: **at least one star**; 7 sub-analyses (see §4.3 of PROJECT_SCOPE.md) | `ENEMY_PREVIEW` / `WAR_SCREEN` |
| 4 | **Battle Tactician** | Attack strategy from Scout analysis; adaptive revision during RAID_ACTIVE; tactical annotation markers | Scout output + RAID_ACTIVE updates |
| 5 | **Critic** | Challenge every candidate; structured feedback; 2–3 revision cycles max | Any candidate recommendation |
| 6 | **Live Guidance** | Monitor visible raid progress; annotation pointers for raid developments | `RAID_ACTIVE` (permitted/replay only) |
| 7 | **Upgrade & Economy** | Feasible progression plan; greedy scheduling (MVP); annotation pointers on Village Planner | `HOME_VILLAGE` / post-battle |
| 8 | **Performance Analyst** | Record battle results; share insights with **both** Economy AND Tactician | `RAID_RESULT` |
| 9 | **Chief Reviewer** | Final gatekeeper; three outcomes only: **Approved / Rejected / Unresolved** | Critic forwards candidate |

**Pipeline:** Specialist → Critic → Deterministic Rule Engine → Chief Reviewer → Approved Output  
**Revision limit:** 2–3 cycles. **After limit: Unresolved. Never auto-approved.**  
**Rejected/Unresolved recommendations are never displayed as verified outputs.** Display failure explanation separately.

For full agent specs (all sub-analyses, workflows, inputs/outputs) see [docs/PROJECT_SCOPE.md §4](docs/PROJECT_SCOPE.md).

---

## 5. Core System Loop

```
Observe → Understand → Delegate → Reason → Challenge → Verify → Recommend → Remember → Repeat
```

**Continuous orchestration:** The Orchestrator does not activate agents once and stop. It monitors incoming observations and triggers reassessment whenever game state changes. Stale recommendations are invalidated before new ones are published.

**Cross-domain feedback loop:**
```
Battle result → Performance Analyst → Player Memory
    ├─► Economy Agent (army preferences → research priorities)
    └─► Battle Tactician (historical battle info → candidate strategy)
```

---

## 6. Validation Pipeline

```
Specialist Agent
    └─► Critic (independent evaluation; structured feedback if issues)
            └─► Deterministic Rule Engine (synchronous; not an LLM)
                    └─► Chief Reviewer
                            ├─► Approved → publish to mobile
                            ├─► Rejected → display failure explanation; do not publish
                            └─► Unresolved (after revision limit) → display failure explanation; do not publish
```

**Critical rule:** The system does NOT falsely approve a recommendation because the revision limit was reached. Unresolved means unresolved.

**Three recommendation outcomes only:** `approved` / `rejected` / `unresolved`  
**Schema:** `ApprovedRecommendation`, `RejectedRecommendation`, `UnresolvedRecommendation` — no `LimitedRecommendation`.

---

## 7. Contextual Visual Presentation System

Every contextual annotation has three components:

| Component | Description |
|---|---|
| **Pointer** | Visual indicator at the exact game element: arrow / circle / region / numbered marker |
| **Tooltip** | Explanatory paragraph shown on tap: what it is, why it matters, how it relates to the recommendation |
| **Voice-over** | Android TTS reads `tooltip_text` aloud when player activates it. Same text as tooltip — no separate AI explanation |

**Single-line advice** (`AdviceBanner`): a separate persistent UI element distinct from tooltip paragraphs. One concise action sentence for the current game state.

**Agents that produce annotations:** Scout (War Room), Battle Tactician (War Room), Live Guidance (Live Guidance screen), Upgrade & Economy (Village Planner). `AnnotationCanvas` is reusable across all three screens.

**Dynamic lifecycle:** Annotations are associated with a source frame, game state hash, and session. Stale annotations are removed when game state changes. Mobile removes all annotations on session-end or empty `AnnotationSet`.

Coordinates are normalized (0.0–1.0 relative to frame). Coordinates must come from actual structure detection — never hardcoded or estimated.

For the full annotation schema see [docs/PROJECT_SCOPE.md §11](docs/PROJECT_SCOPE.md).

---

## 8. Novelty Features

| Feature | Classification |
|---|---|
| **Zero-Prompt Intelligence** | Core architecture |
| **Continuous Orchestration** | Core architecture |
| **Visual Guidance (pointer + tooltip + voice-over)** | Core MVP feature |
| **Single-Line Advice** | Core MVP feature |
| **Persistent Adaptive Player Memory** | Core MVP feature |
| **Cross-Domain Intelligence** | Additional Innovation |
| **Hybrid AI + Deterministic Validation** | Core architecture |
| **Predictive Conflict Detection** | Additional Innovation |
| **Confidence-Aware Intelligence** | Core architecture |
| **Adaptive Player Profiling** | Additional Innovation |
| **Resource-Efficient Agent Activation** | Core architecture |
| **Explainable Multi-Agent Intelligence** | Core MVP feature |
| **7-Day Progression Timeline** | Additional Innovation |
| **What-If Simulation** | Stretch Goal |
| **30-Day Progression Timeline** | Stretch Goal |

---

## 9. UI Design Identity

| Element | Specification |
|---|---|
| Background | Deep black (#0A0A0A) and charcoal (#1A1A1A) |
| Primary accent | Crimson red (#DC143C) |
| Secondary accent | Gold (#FFD700) |
| Typography | Consistent scale, modern sans-serif |
| Cards | Dark cards with subtle borders, clear hierarchy |
| Animations | Smooth but lightweight |
| Navigation | Five-tab bottom navigation |
| Agents | Distinct visual identities and status indicators |
| Agent diagram | Visually engaging network visualization |

Include: loading, empty, offline, permission-denied, and error states for every screen.  
No fake live indicators. Landscape overlay (if built) must be dismissible and not obstruct game controls.

---

## 10. Development Rules (Mandatory — All Sessions)

1. **Inspect existing code before modifying it.**
2. **Preserve working functionality** — do not silently remove features.
3. **Do not change the technology stack** without written justification added to CLAUDE.md.
4. **Do not create duplicate implementations.**
5. **Do not introduce unnecessary dependencies.**
6. **Keep modules independently testable.**
7. **Use meaningful names** and write maintainable code.
8. **Implement error handling and loading states** for all async operations.
9. **Test major functionality before marking it complete.**
10. **Do not hardcode AI recommendations** and present them as real outputs.
11. **Explicitly label mock data, Replay Mode, and simulated workflows** — never hide it.
12. **Do not claim that planned functionality is already implemented.**
13. **Distinguish verified functionality from assumptions.**
14. **Prioritize working end-to-end functionality** over superficial UI polish.
15. **Maintain compatibility with parallel development** (4 developers).
16. **Explain important architectural changes** before implementing them.
17. **Keep the project aligned** with PS-AI-03 and the original PDF scope.
18. **Never expose API keys** in the APK, committed code, or repository.
19. **Never automate game inputs, purchases, or account actions.**
20. **Verify Supercell fair-play compliance** before enabling live battle guidance. Use Replay Mode until verified.
21. **Never publish a Rejected or Unresolved recommendation as Approved.** Revision limit reached ≠ approval.
22. **Coordinator: Performance Analyst shares insights with both Tactician AND Economy** — not Economy alone.

---

## 11. Environment Variables

```bash
COC_API_KEY=            # server-side only — https://developer.clashofclans.com
GEMINI_API_KEY=         # server-side only — https://aistudio.google.com
GEMINI_MODEL=           # configurable, e.g. gemini-1.5-flash
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DATABASE_URL=sqlite:///./elixyr.db
SECRET_KEY=             # random session token string
DEBUG=false
REPLAY_MODE=false       # true to run on fixture inputs
```

---

## 12. MVP Priority Order

| Priority | Feature | Status |
|---|---|---|
| 1 | React Native app — navigation + onboarding | 🟢 Done |
| 2 | FastAPI backend — running and reachable | 🟢 Done |
| 3 | CoC API integration — player profile fetch | 🟢 Done (needs COC_API_KEY) |
| 4 | Android MediaProjection or Replay Mode (fixtures) | 🟢 Done — Replay Mode complete (5-step demo, 6 fixtures); Kotlin written (NDK needed to compile) |
| 5 | WebSocket frame pipeline (mobile → backend) | 🟢 Done (auth, heartbeat, isolation, reconnect) |
| 6 | LangGraph multi-agent workflow (battle + village) | 🔴 Not started |
| 7 | Deterministic validator with revision loop | 🟡 Validators done; Chief Reviewer loop Phase 5 |
| 8 | Village progression recommendations (Economy Agent) | 🔴 Not started |
| 9 | Performance Analyst → Economy + Tactician via player memory | 🟡 Memory service done; agent wiring Phase 5 |
| 10 | Agent activity visualization (Agent Network screen) | 🟢 UI done (needs live data) |
| 11 | Visual pointers + interactive tooltips (AnnotationCanvas — War Room) | 🟢 UI done (needs live data) |
| 12 | Single-line advice (AdviceBanner) | 🟢 Done |
| 13 | Tooltip voice-over (Android TTS) | 🟡 Hook ready; Kotlin module requires NDK (Phase 10) |
| 14 | Dynamic annotation invalidation | 🟢 Done — store method + WebSocket wiring complete |
| 15 | Working APK (installable on Android) | 🟡 In progress — Gradle builds; dependency compatibility resolved |

**Stretch goals:** Floating overlay, what-if simulation, advanced vision/OCR, 30-day timeline, live battle guidance, native annotation overlay over live game.

---

## 13. Current Implementation Status

> **Status as of 2026-12-05 (Phase 4 complete; APK build in progress)**

| Area | Status | Notes |
|---|---|---|
| Repository | ✅ Phase 1 complete | `.gitignore` updated, CLAUDE.md, docs/, DEVELOPMENT_PLAN.md |
| Mobile application | 🟢 Phase 2 complete | 12 screens; 5 stores; 17 common + 5 annotation components; SVG canvas; TTS hook; TS 0 errors |
| Backend | 🟢 Phase 3 complete | FastAPI v0.3.0; 25 REST endpoints; full WS; DB repos; CoC API + retries; demo_mode support |
| Android native modules | 🟡 Phase 4 written | Kotlin written: ObserverService, NativeBridge (currentActivity fixed), NativeBridgePackage; NDK required for compile |
| Agent implementations | 🔴 Not started | Stubs only; Phase 5 |
| Database / schemas | 🟢 Phase 4 complete | 7 models + repository layer; Pydantic ↔ TS type consistency; `observation.py` schema added; 163 tests passing |
| CoC API integration | 🟢 Phase 3 complete | Player/clan/war; retries; 5-min cache; graceful fallback; demo_mode bypass for local testing |
| WebSocket pipeline | 🟢 Phase 3 complete | Session auth (token); heartbeats; player isolation; reconnect; annotation invalidation |
| Deterministic validators | 🟡 Phase 3 partial | Resource, builder, hero, army, scheduling engine done; revision loop wires in Phase 5 |
| Annotation system | 🟢 Phase 2 complete | AnnotationCanvas (SVG), AnnotationPointer (5 types), AnnotationTooltip, AdviceBanner, GameFrameViewer |
| Player memory | 🟢 Phase 3 complete | Service, playstyle classification, army preference, Performance Analyst → Tactician + Economy |
| Replay Mode | 🟢 Phase 4 complete | 5-step demo sequence; 6 fixture JSON files; replay_runner.py; all marked is_replay=True |
| UI / screens | 🟢 Phase 4 updated | Observer status panel on Home screen; observerStore wired; all screens updated |
| Game knowledge catalogue | 🟢 Phase 3 complete | Buildings, troops, heroes, spells, TH prerequisites, upgrade cost estimates |
| Observer pipeline | 🟢 Phase 4 complete | frame_processor, screen_classifier (RAID_RESULT fix), 6 extractors, ocr_normalizer, visual_structure, event_emitter |
| APK | 🟡 Build in progress | Gradle OK; Reanimated upgraded to 4.8.1 + worklets 0.14.1; NativeBridge fixed; build running |
| Screen classifier | 🟢 Fixed | RAID_RESULT rules reordered before RAID_ACTIVE; replay step 5 now classifies correctly |

---

## 14. Critical Technical Blockers

1. **✅ Resolved** — React Native CLI initialized at `mobile/` (RN 0.88.1, bare workflow).
2. **NDK required for Kotlin compilation** — `ObserverService.kt`, `NativeBridge.kt`, `NativeBridgePackage.kt` written and registered in `MainApplication.kt`; `AndroidManifest.xml` updated. `NativeBridge.kt` uses `reactApplicationContext.currentActivity` (fixed for RN 0.88+). Kotlin code will not compile until NDK is installed: `sdkmanager "ndk;26.1.10909125" "cmake;3.22.1"` or via Android Studio SDK Manager.
3. **✅ Resolved** — `backend/` Python 3.10 venv + all deps installed; FastAPI running.
4. **CoC API key** — Required in `.env`. Register at https://developer.clashofclans.com.
5. **Gemini API key** — Required in `.env`. Register at https://aistudio.google.com.
6. **Android device or emulator (API ≥ 21)** — MediaProjection requires Android 5.0+.
7. **Backend network accessibility** — APK must reach FastAPI. Decide LAN IP / ngrok / VPS before demo.
8. **Supercell fair-play verification** — Live battle guidance must remain in Replay Mode until confirmed permitted.

---

## 15. Recommended Development Sessions

**Session 1 — Backend foundation:**
1. Initialize `backend/` with FastAPI, LangGraph, Pydantic, aiosqlite
2. Create `.env.example`
3. Implement data schemas (`schemas/`) + LangGraph state (`ElixyrState`)
4. Implement CoC API service with caching + rate-limit handling
5. Implement database models (all 7 from PROJECT_SCOPE.md §13)
6. Implement deterministic validator (resource + builder + hero + scheduling)
7. Implement Economy Agent (simplest standalone agent)
8. Add WebSocket endpoint for frame ingestion

**Session 2 — Mobile foundation:**
1. Initialize React Native CLI bare workflow in `mobile/`
2. Update `.gitignore`
3. Install NativeWind, React Navigation
4. Implement bottom tab navigation (5 tabs)
5. Build Splash, Onboarding×3, Home screens with error/loading/offline states
6. Implement `api.ts` and `websocket.ts` services
7. Build `AnnotationCanvas` + `AnnotationTooltip` + `AdviceBanner` components

**Session 3 — Android native:**
1. Create Kotlin Foreground Service (`ObserverService.kt`)
2. Implement MediaProjection capture
3. Build React Native bridge module (`NativeBridge.kt`)
4. Implement Replay Mode pipeline (`replay_mode.py` + `fixtures/`)
5. Test frame transmission over WebSocket

**Session 4 — Agent pipeline + visual guidance:**
1. Implement Scout (all 7 sub-analyses; outputs `BaseObservation` + `AnnotationSet`)
2. Implement Battle Tactician (tactical annotation markers; adaptive RAID_ACTIVE mode)
3. Implement Critic (10-step workflow; structured feedback; revision capping)
4. Implement Chief Reviewer (three outcomes: Approved / Rejected / Unresolved)
5. Implement Live Guidance + Performance Analyst
6. Implement LangGraph battle + village workflows with Orchestrator continuous routing
7. Connect annotation pipeline: agents → Chief Reviewer sets `validation_status` → WebSocket → mobile
8. Test full recommendation + annotation pipeline end-to-end with fixture

---

## 16. Key External Resources

| Resource | URL |
|---|---|
| CoC API Docs | https://developer.clashofclans.com |
| Gemini API | https://ai.google.dev/gemini-api/docs |
| LangGraph Docs | https://langchain-ai.github.io/langgraph |
| React Native Docs | https://reactnative.dev/docs/getting-started |
| NativeWind Docs | https://www.nativewind.dev |
| Android MediaProjection | https://developer.android.com/reference/android/media/projection/MediaProjection |
| Android Foreground Services | https://developer.android.com/guide/components/foreground-services |
| React Navigation | https://reactnavigation.org/docs/getting-started |
| react-native-svg | https://github.com/software-mansion/react-native-svg |
| React Native Skia | https://shopify.github.io/react-native-skia |
| Android WindowManager | https://developer.android.com/reference/android/view/WindowManager |

---

*Last updated: 2026-12-05 | Session: APK Build + Handover Preparation*  
*Source documents: "Elixyr Scope writing.pdf" + "ELIXYR_Full_Project_Scope.docx"*  
*Update this file whenever architecture changes, features ship, or blockers are resolved.*
