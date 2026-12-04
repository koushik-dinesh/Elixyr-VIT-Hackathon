# ELIXYR — Development Handover Document

> **Purpose:** Everything a new Claude Code session (or developer) needs to clone, set up, and resume ELIXYR development on a fresh machine.  
> **Do not begin Phase 5 without reviewing CLAUDE.md §4–6 and PROJECT_SCOPE.md.**  
> **Source of truth:** `CLAUDE.md` → `docs/PROJECT_SCOPE.md` → `docs/SCOPE_RECONCILIATION.md`

---

## 1. Project Summary

ELIXYR is a React Native Android app + Python FastAPI backend for Clash of Clans.  
It is an autonomous multi-agent AI system using LangGraph + Gemini Flash, **not a chatbot**.  
Hackathon: Clash of Commits — VIT Chennai | Problem: PS-AI-03 | Date: 4–5 December 2026

---

## 2. Current Implementation Status (as of 2026-12-05)

### Phases Completed
| Phase | Description | Status |
|---|---|---|
| Phase 1 | Repository scaffold, .gitignore, docs/ | ✅ Complete |
| Phase 2 | React Native app (12 screens, 5 stores, annotation system) | ✅ Complete |
| Phase 3 | FastAPI backend (25 endpoints, WebSocket, CoC API, player memory) | ✅ Complete |
| Phase 4 | Android native Kotlin modules, Observer pipeline, Replay Mode, DB schemas | ✅ Complete |
| **APK Build** | Gradle builds successfully; dependency compatibility resolved | 🟡 In progress |
| Phase 5 | LangGraph agents (Scout, Tactician, Critic, Chief Reviewer, etc.) | 🔴 Not started |

### What Works Right Now
- **FastAPI backend** runs; all 25 endpoints respond; Swagger at `http://localhost:8000/api/docs`
- **`POST /api/players/connect`** with `{"player_tag": "#TEST", "demo_mode": true}` works without a CoC API key
- **Replay Mode** produces a correct 5-step demo sequence (HOME_VILLAGE → WAR_SCREEN → ENEMY_PREVIEW → RAID_ACTIVE → RAID_RESULT) via `backend/services/replay_mode.py`
- **Screen classifier** correctly identifies RAID_RESULT before RAID_ACTIVE (fixed ordering bug)
- **Backend tests**: 163 tests pass (`pytest backend/tests/`)
- **TypeScript**: 0 errors in mobile (`npx tsc --noEmit`)
- **WebSocket pipeline**: session auth, heartbeats, reconnect, annotation invalidation all implemented

### What Is Blocked / Not Yet Working
- **APK / Android build**: Gradle compiles; NDK required to compile Kotlin native modules (`ObserverService`, `NativeBridge`). Install NDK before building APK.
- **LangGraph agents**: 9 agents have stubs only; zero agent logic implemented (Phase 5)
- **Live screen capture**: Kotlin written but won't link until NDK installed
- **Gemini AI calls**: Requires `GEMINI_API_KEY` in `backend/.env`

---

## 3. Environment Requirements

### Machine Requirements
| Requirement | Version | Notes |
|---|---|---|
| macOS | 12+ or Windows 11 | Linux untested |
| Android Studio | Hedgehog 2023.1.1+ | Includes bundled JDK 21 |
| JDK | 21 (bundled with Android Studio) | Do NOT use system Java |
| Android SDK | API 37 (compileSdk) | Install via SDK Manager |
| Android Build Tools | 37.0.0 | Install via SDK Manager |
| NDK | 26.1.10909125 | Required for Kotlin native modules |
| CMake | 3.22.1 | Required alongside NDK |
| Python | 3.10–3.12 | For FastAPI backend |
| Node.js | 18+ | For React Native Metro |
| npm | 10+ | Package manager |

### Environment Variables
Set these before every Bash session:
```bash
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
export ANDROID_HOME="$HOME/Library/Android/sdk"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

**On Windows:**
```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
```

---

## 4. Secret Files — Do NOT Copy to Git

| File | Contents | Action |
|---|---|---|
| `backend/.env` | `COC_API_KEY`, `GEMINI_API_KEY`, `SECRET_KEY` | Transfer manually; never commit |
| `elixyr.db` | SQLite player data | Transfer if demo data needed; gitignored |
| `mobile/android/app/debug.keystore` | Standard Android debug key | Already tracked (safe; not production) |

### `backend/.env` Template (copy and fill on new machine)
```bash
COC_API_KEY=            # https://developer.clashofclans.com — register your server IP
GEMINI_API_KEY=         # https://aistudio.google.com
GEMINI_MODEL=gemini-1.5-flash
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
DATABASE_URL=sqlite+aiosqlite:///./elixyr.db
SECRET_KEY=elixyr-dev-secret-2026
DEBUG=true
REPLAY_MODE=false
```

---

## 5. Android SDK Setup (NDK Install)

Install NDK **before** attempting the APK build:

```bash
# Via Android Studio SDK Manager (recommended)
# Android Studio → Tools → SDK Manager → SDK Tools → NDK (Side by side) → 26.1.10909125
# Also check: CMake 3.22.1

# Or via command line:
export ANDROID_HOME="$HOME/Library/Android/sdk"
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "ndk;26.1.10909125" "cmake;3.22.1"
```

**Verify install:**
```bash
ls "$ANDROID_HOME/ndk/26.1.10909125/source.properties"
```

---

## 6. Clone & Setup Commands

### Step 1 — Clone
```bash
git clone https://github.com/koushik-dinesh/Elixyr-VIT-Hackathon.git
cd Elixyr-VIT-Hackathon
```

### Step 2 — Backend Setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r ../requirements.txt
cp ../.env.example .env
# Edit .env — fill in COC_API_KEY, GEMINI_API_KEY, SECRET_KEY
```

### Step 3 — Mobile Setup
```bash
cd mobile
npm install
```

### Step 4 — Android SDK Environment
```bash
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
export ANDROID_HOME="$HOME/Library/Android/sdk"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$PATH"
```

---

## 7. Running the Backend

```bash
cd backend
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Swagger UI:** http://localhost:8000/api/docs  
**Health check:** `curl http://localhost:8000/health`

**Demo without CoC API key:**
```bash
curl -X POST http://localhost:8000/api/players/connect \
  -H "Content-Type: application/json" \
  -d '{"player_tag": "#TEST", "demo_mode": true}'
```

**Run Replay Mode (5-step demo sequence):**
```bash
curl -X POST http://localhost:8000/api/replay/run \
  -H "Content-Type: application/json" \
  -d '{"session_id": "demo-session"}'
```

**Run backend tests:**
```bash
cd backend
pytest tests/ -v
# Expected: 163 tests passing
```

---

## 8. Building the Android APK

```bash
cd mobile/android
export JAVA_HOME="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
export ANDROID_HOME="$HOME/Library/Android/sdk"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$PATH"

./gradlew assembleDebug
```

**APK output location:**
```
mobile/android/app/build/outputs/apk/debug/app-debug.apk
```

**Install on physical device (USB):**
```bash
adb devices                      # verify device is listed
adb install mobile/android/app/build/outputs/apk/debug/app-debug.apk
```

**Start Metro bundler (required for JS):**
```bash
cd mobile
npx react-native start
```

**Run app directly on device:**
```bash
cd mobile
npx react-native run-android --deviceId 00300764W001176
# Replace device ID with output of `adb devices`
```

---

## 9. Android Build — Resolved Issues & Current State

The following compatibility issues were encountered and resolved on the original machine. They should NOT recur on a fresh clone + NDK install.

| Issue | Root Cause | Fix Applied |
|---|---|---|
| `NoSuchFileException: settings-plugin.jar` | Stale Gradle transform cache (daemon held old state) | `./gradlew --stop` then rebuild |
| `UIImplementation` / `LayoutAnimationController` not found | `react-native-reanimated 4.0.0-beta.1` used removed Paper APIs | Upgraded to `react-native-reanimated@4.8.1` |
| `react-native-worklets` not found | Reanimated 4.x requires separate worklets package | Added `react-native-worklets@0.14.1` |
| `Unresolved reference: currentActivity` in `NativeBridge.kt` | `currentActivity` removed from `ReactContextBaseJavaModule` in RN 0.88+ | Changed to `reactApplicationContext.currentActivity` |
| `[CXX1101] NDK did not have source.properties` | Empty stub NDK directory from failed disk-full build | Removed `ndkVersion` from build.gradle (Hermes is pre-built AAR, no NDK needed for JS layer) |

**Current build.gradle notes:**
- `ndkVersion` is NOT set in either `build.gradle` file — Hermes ships as a pre-built AAR
- NDK IS still required for the Kotlin `ObserverService` / `NativeBridge` modules

---

## 10. Machine-Specific Paths

| Path | Where It Appears | New Machine Action |
|---|---|---|
| `/Applications/Android Studio.app/Contents/jbr/Contents/Home` | `JAVA_HOME` env var | Adjust if Android Studio installed elsewhere |
| `~/Library/Android/sdk` | `ANDROID_HOME` env var | Adjust on Windows: `%LOCALAPPDATA%\Android\Sdk` |
| `mobile/android/local.properties` | Gradle SDK path | Regenerate: `echo "sdk.dir=$ANDROID_HOME" > mobile/android/local.properties` |
| `backend/.env` | API keys and DB path | Copy manually from original machine |

**Regenerate `local.properties` on a new machine:**
```bash
echo "sdk.dir=$HOME/Library/Android/sdk" > mobile/android/local.properties
```

---

## 11. Files Requiring Manual Transfer

These files are gitignored and must be transferred separately:

| File | Why Needed | How to Transfer |
|---|---|---|
| `backend/.env` | API keys (CoC, Gemini, SECRET_KEY) | Secure copy (SCP / AirDrop / password manager) |
| `elixyr.db` | Demo player data (optional) | Copy only if you need existing demo state |

---

## 12. Next Development Task (Phase 5)

**Do NOT begin Phase 5 until:**
1. APK builds successfully (`./gradlew assembleDebug` exits 0)
2. App installs on device (`adb install ...` succeeds)
3. All 12 screens navigate correctly
4. Replay Mode produces correct 5-step output
5. Backend tests still pass (163 tests)

**Phase 5 — LangGraph Agent Implementations (see CLAUDE.md §15 Session 4):**
1. Implement `Scout` agent (all 7 sub-analyses; outputs `BaseObservation` + `AnnotationSet`)
2. Implement `BattleTactician` (tactical annotation markers; adaptive RAID_ACTIVE mode)
3. Implement `Critic` (10-step workflow; structured feedback; 2–3 revision cycles max)
4. Implement `ChiefReviewer` (three outcomes only: `approved` / `rejected` / `unresolved`)
5. Implement `LiveGuidance` + `PerformanceAnalyst`
6. Implement `Orchestrator` (continuous routing; invalidates stale recommendations)
7. Implement `UpgradeEconomy` agent (greedy scheduling; 7-day timeline)
8. Wire LangGraph `battle_workflow.py` + `village_workflow.py`
9. Connect annotation pipeline: agents → Chief Reviewer → WebSocket → mobile annotation canvas
10. Test end-to-end with Replay Mode fixture

**Agent stubs location:** `backend/agents/` (all 9 stubs exist; need implementation)  
**Workflow skeletons:** `backend/workflows/battle_workflow.py`, `backend/workflows/village_workflow.py`

---

## 13. GitHub Repository

**Remote URL:** https://github.com/koushik-dinesh/Elixyr-VIT-Hackathon.git  
**Main branch:** `main`  
**Current working branch:** `new-feature`

```bash
# Verify remote after clone
git remote -v

# Push new-feature branch
git push origin new-feature

# Check branch status
git log --oneline -5
```

---

## 14. Dependency Versions (Locked)

### Mobile (`mobile/package.json`)
| Package | Version |
|---|---|
| react-native | 0.88.1 |
| react-native-reanimated | 4.8.1 |
| react-native-worklets | 0.14.1 |
| react-native-screens | 4.31.0 |
| react-native-safe-area-context | 5.11.1 |
| react-native-svg | 15.16.2 |
| @react-navigation/native | (latest at install) |
| nativewind | (latest at install) |

### Backend (`requirements.txt`)
Run `pip freeze` in the venv to see exact installed versions.  
Key packages: `fastapi`, `uvicorn`, `langgraph`, `langchain-google-genai`, `aiosqlite`, `sqlalchemy`, `pydantic>=2`, `pytest`

### Build System
| Tool | Version |
|---|---|
| Gradle | 9.4.1 (from wrapper — do not change) |
| Android compileSdk | 37 |
| Android minSdk | 24 |
| Android targetSdk | 36 |
| Build Tools | 37.0.0 |
| Kotlin | 2.2.0 |

---

*Last updated: 2026-12-05 | Session: APK Build + Handover Preparation*
