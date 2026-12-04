# ELIXYR — Scope Reconciliation

> Comparison between the original PDF scope document ("Elixyr Scope writing.pdf") and the initial CLAUDE.md / PROJECT_SCOPE.md interpretations. All discrepancies are resolved in the updated documents. This file is a permanent audit record.
>
> **Conflict resolution rule:** Where functional requirements conflict, the original PDF takes precedence unless a change is explicitly approved by the team.

---

## Reconciliation Table

| # | Section | Original PDF Requirement | Existing Interpretation | Discrepancy | Corrected Requirement | Module | Priority |
|---|---|---|---|---|---|---|---|
| 1 | Scout — Minimum objective | Explicit minimum objective: **secure at least one star**; focus on Town Hall accessibility | Generic "analyze visible base structures" | PDF has 7 detailed sub-analyses (TH position, defensive structure levels, position mapping, air/ground analysis, spell targets, attack opportunity, output/comms); existing spec collapses this | Restore all 7 sub-analyses; specify minimum objective as one star, not three | `backend/agents/scout.py` | Critical |
| 2 | Performance Analyst — recipients | Passes historical insights to **Battle Tactician AND Economy** (PDF §8 step 7) | "passes findings to Economy Agent" only | Tactician was omitted as a recipient | Performance Analyst shares with both agents via shared player memory | `backend/agents/performance_analyst.py` | High |
| 3 | Validation outcome — revision limit reached | "marked **unresolved**; system does not automatically approve" (PDF §5.3 step 10, §9.3 step 7) | "publish recommendation with disclosed limitations" | Critical: existing interpretation allowed false approval; PDF explicitly forbids it | Outcomes: Approved / Rejected / Revision Required → after limit → **Unresolved** (never auto-approved); display failure explanation separately | `backend/agents/chief_reviewer.py`, `backend/schemas/recommendation.py` | Critical |
| 4 | Visual Guidance — producing agents | Scout + Battle Tactician + **Live Guidance + Upgrade & Economy** (PDF annotations section, user instructions §4) | Only Scout and Battle Tactician | Two agents omitted; Live Guidance pointers for raid developments; Economy pointers for buildings/resources | All four agents produce annotations; reusable `AnnotationCanvas` across War Room, Live Guidance screen, Village Planner | `mobile/src/components/annotations/`, `backend/agents/` | High |
| 5 | Annotation components | Each annotation: **pointer** (visual indicator) + **tooltip** (explanatory paragraph on tap) + **voice-over** (TTS reads same paragraph) | Schema had `explanation` but no explicit paragraph/voice-over distinction; TTS integration not specified | Missing tooltip paragraph field, voice-over field, and TTS binding spec | Add `tooltip_text` (paragraph), confirm TTS reads `tooltip_text`, not a separate AI call; voice-over is user-activated | `mobile/src/types/annotations.ts`, `backend/schemas/annotations.py`, Kotlin TTS integration | High |
| 6 | Single-line advice | **Concise single-line advice** as a separate UI element (mentioned in Tactician §4.7, Scout §3.7, DOCX §3) | Not in schema or screen specs | Missing distinct "advice line" component separate from tooltip paragraph | Add `advice_line` field to `AnnotationSet`/`RecommendationOutput`; display as persistent banner/card distinct from tooltip | `mobile/src/components/`, `backend/schemas/` | High |
| 7 | Orchestrator — continuous reassessment | "monitors incoming observations and coordinates **further analysis whenever the game situation changes**... triggers reassessment of existing strategy" (PDF §2.3) | Described as event-driven but without explicit reassessment/invalidation language | Existing docs did not specify stale-state invalidation or mid-battle reassessment trigger | Orchestrator must: invalidate outdated recommendations when relevant state changes; trigger reassessment for new observations during active workflow | `backend/agents/orchestrator.py`, `backend/workflows/` | High |
| 8 | Observer — visual coordinate preservation | §1.5: "preserve relevant visual details, including positions, coordinates and screen regions of identifiable game elements" for annotation layer | Not in Observer spec | Observer's annotation role was omitted | Add §1.5 to Observer: output `VisualRegion` data (normalized coordinates) for annotation layer alongside `GameEvent` | `backend/agents/observer.py`, `backend/schemas/events.py` | High |
| 9 | Screen state names | `HOME_VILLAGE, WAR_SCREEN, ENEMY_PREVIEW, RAID_ACTIVE, RAID_RESULT, UNKNOWN` (DOCX §6) | `HOME_VILLAGE, WAR_MAP, ENEMY_BASE, BATTLE_ACTIVE, BATTLE_RESULT, BARRACKS, BUILDER_BASE, CLAN_CASTLE, RESEARCH_LAB, HERO_ALTAR, UNKNOWN` | Names differ; existing list added sub-states not in PDF; PDF consolidates screen-level states | Use PDF's 6 primary states as `ScreenType` enum; sub-states (BARRACKS etc.) can be derived context, not top-level screen types | `backend/schemas/game_state.py` | Medium |
| 10 | API endpoint naming | `/players/connect`, `/sessions`, `/events`, `/recommendations`, `/upgrades`, `/battles`, `/agent-runs`, `/ws/{session_id}` (DOCX §10) | `/api/player/register`, `/api/session/start`, etc. | Different naming convention | Align to PDF-proposed names; note as "proposed implementation contracts" per PDF | `backend/api/routes.py` | Medium |
| 11 | Data schemas | Player, Observation, Event, Recommendation, Upgrade, BattleResult, AgentRun with specific fields (DOCX §10) | Only LangGraph `ElixyrState` defined | Specific record schemas not documented | Add all 7 data schemas from DOCX §10 to PROJECT_SCOPE.md | `backend/database/models.py`, `backend/schemas/` | Medium |
| 12 | Fixtures directory | `fixtures/ — labeled replay inputs` (DOCX §11) | Not in repo structure | Missing from tree | Add `fixtures/` to repo structure | `fixtures/` | Medium |
| 13 | What-if simulation | "Support what-if comparisons as a **stretch goal**" (DOCX §8) | Listed as MVP item #10 | Incorrect priority — existing docs elevated stretch goal to MVP | Move to Additional Innovations / Stretch Goals; not core MVP | `backend/validators/scheduling_engine.py` | Medium |
| 14 | CoC API limitations | "Do not assume it provides live raid frames, exact building positions, current resources or builder timers. Use observed or manually confirmed values." (DOCX §5) | Not documented | Important constraint absent | Add explicit API limitation note to tech stack and CoC API service spec | `backend/services/coc_api.py` | High |
| 15 | Replay mode specification | "If native capture fails, demonstrate pipeline with prerecorded footage, visibly labeled **Replay Mode**" (DOCX §6) | "use controlled or recorded gameplay" mentioned but no Replay Mode label spec | No formal Replay Mode spec | Define Replay Mode: explicit UI label, same pipeline, no silent mock substitution | `mobile/src/screens/`, `backend/services/` | High |
| 16 | Validation pipeline — three distinct outcomes | Approved / Rejected / **Revision Required** (PDF §9.3 step 5) | `VerifiedRecommendation`, `RejectedRecommendation`, `LimitedRecommendation` | Third outcome named "Limited" implies partial approval; PDF says "revision required" or "unresolved" | Rename `LimitedRecommendation` → `UnresolvedRecommendation` to prevent false approval semantics | `backend/schemas/recommendation.py` | Critical |
| 17 | Scheduler — MVP scope | "Greedy feasible allocation for MVP, not claim global optimality" (DOCX §8) | Not documented | Missing constraint | Add scheduler scope constraint to docs and implementation notes | `backend/validators/scheduling_engine.py` | Medium |
| 18 | Battle Tactician — live adaptive guidance | §4.6: "During an active battle... updated information... can trigger [Battle Tactician] to revise recommendations and provide alternative instructions" | Not in existing Tactician spec | Live adaptation capability missing | Add §4.6 to Tactician spec: activates during RAID_ACTIVE to revise strategy from updated observations | `backend/agents/battle_tactician.py` | High |
| 19 | Technical reliability | Missing data, OCR errors, conflicting sources, duplicate events, backend failures, stale observations (PDF §6, §13, §15) | No reliability section | Entire reliability framework absent | Add technical reliability section: data provenance, error states, duplicate suppression, stale-state detection | `backend/agents/`, `backend/services/` | High |
| 20 | Acceptance criteria | 13 specific acceptance criteria (DOCX §13) | None documented | Missing | Add acceptance criteria section to PROJECT_SCOPE.md | All modules | High |
| 21 | LimitedRecommendation / false approval language in CLAUDE.md | Never publish failed rec as verified (PDF §5.3, §9.3) | CLAUDE.md §4 said "After limit, publish recommendation with disclosed limitations" | Direct contradiction of PDF | Fixed in CLAUDE.md §4 and §6 | `CLAUDE.md` | Critical |

---

## Summary of Conflicts Resolved

| Category | Count |
|---|---|
| Critical fixes (validation language, false approval) | 3 (items 3, 16, 21) |
| High-priority restorations (agent specs, annotations, orchestration) | 9 (items 1, 2, 4, 5, 6, 7, 8, 14, 15, 18, 19, 20) |
| Medium adjustments (naming, structure, scheduler) | 5 (items 9, 10, 11, 12, 13, 17) |

## Additional Innovations Retained (not in conflict, preserved as-is)

- Cross-domain intelligence loop
- Predictive conflict detection
- Persistent adaptive player memory
- Confidence-aware intelligence
- Adaptive player profiling
- Resource-efficient agent activation
- Explainable multi-agent intelligence
- Predictive progression timeline (7-day MVP, 30-day stretch)

## What-If Simulation — Priority Correction

What-if simulation is listed in both PDF and DOCX as a **stretch goal**, not MVP. The initial CLAUDE.md incorrectly elevated it to MVP item #10. It is retained as an Additional Innovation / Stretch Goal. The user's reconciliation instructions confirm it should be preserved as an innovation but not treated as a core 24-hour deliverable.

## Remaining Ambiguities (require team decision)

| Ambiguity | Options | Recommendation |
|---|---|---|
| Screen sub-states (BARRACKS, BUILDER_BASE etc.) | (A) Keep as derived context states, not top-level ScreenType. (B) Add as extended ScreenType enum | Option A — matches PDF's minimal 6-state enum; sub-state routing is Orchestrator logic |
| Live battle guidance fair-play status | (A) Disable entirely until verified. (B) Build with Replay Mode only. | Option B — build behind Replay Mode; live capability behind a flag pending verification |
| Backend hosting for demo | (A) Local network IP. (B) ngrok tunnel. (C) Cloud VPS | Decide by Day 1 of hackathon based on network setup |
| Annotation rendering library | (A) `react-native-svg`. (B) `@shopify/react-native-skia` | Option A for MVP; switch to Skia only if performance testing shows need |

---

*Created: 2026-12-04 | Scope documents compared: "Elixyr Scope writing.pdf" + "ELIXYR_Full_Project_Scope.docx" vs CLAUDE.md + docs/PROJECT_SCOPE.md*
