# Case Unknown: The Silent Witness — Comprehensive Project Report

> **Generated:** 2026-12-12  
> **Repository:** `Case_Unknown` (`main` branch, commit `4c3ed75`)  
> **Engine / Stack:** Python 3.13.5 · Pygame 2.6.1 (SDL 2.28.4) · Procedural SVG & PCM Audio

---

## 1. Executive Summary

**Case Unknown: The Silent Witness** is a 2D top-down noir detective mystery game written in pure Python and Pygame. The player investigates the murder of the Police Commissioner inside Central Precinct across **4 interconnected active rooms**, collecting **10 primary evidence items**, resolving **4 investigative leads**, forming **3 clue connections**, evaluating **3 competing theories**, avoiding patrolling guards with **70° occluded vision cones**, and submitting a **3-question final deduction** before escaping.

### Key Codebase Metrics

| Category | Count | Notes |
|---|---:|---|
| `src/` Python modules | 26 files (~7,230 lines) | Includes `src/ui/` subpackage (6 files) and `__init__.py` files |
| `assets/` Python modules (active) | 7 files (~3,073 lines) | Procedural SVG character/prop generators & SVG surface cache |
| `assets/` Python modules (legacy) | 1 file (1,192 lines) | `assets/legacy_character/characters.py` |
| `tests/` Python files | 9 files (~1,772 lines) | 7 test suites (47 total test cases) + 2 preview renderers |
| Binary artwork & audio assets | 26 files (~90.2 MB) | 10 PNGs in `assets/assets/`, 10 audio files, 5 legacy PNGs + 1 legacy script |
| Active playable rooms | 4 rooms | `crime_scene`, `records_room`, `recording_room`, `restricted_office` |
| Legacy rooms in `ROOMS_DATA` | 5 rooms | `office`, `archive`, `morgue`, `lockup`, `interrogation` |

---

## 2. Runtime Environment, Python Versions & Dependencies

### Python Version

| Context | Version | Details |
|---|---|---|
| **Documented Minimum** (`README.md`) | Python `>= 3.10` | Uses modern type annotations (`from __future__ import annotations`, `X \| Y` unions) |
| **System Python** | `3.13.5` | `C:\Users\Ashik\AppData\Local\Programs\Python\Python313\` |
| **Project `.venv` Python** | `3.13.5` | `3.13.5 (tags/v3.13.5:6cb20a2, Jun 11 2025, 16:15:46) [MSC v.1943 64 bit (AMD64)]` |

### Declared Dependencies (`requirements.txt`)

`requirements.txt` declares a single runtime dependency:

```text
pygame==2.6.1
```

### Installed `.venv` Packages (`pip list` & `pip show`)

| Package | Version | Role | License |
|---|---|---|---|
| `pygame` | `2.6.1` | **Runtime** — Windowing, 2D rendering, SVG rasterization (`pygame.image.load`), `mixer` audio/music, input, fonts | LGPL |
| *(SDL runtime)* | `2.28.4` | Bundled with `pygame==2.6.1` | zlib |
| `pytest` | `9.2.0` | **Dev / Test** — Test runner (not listed in `requirements.txt`) | MIT |
| `colorama` | `0.4.6` | Transitive dependency of `pytest` (Windows ANSI colors) | BSD |
| `iniconfig` | `2.3.1` | Transitive dependency of `pytest` (INI parsing) | MIT |
| `packaging` | `26.4` | Transitive dependency of `pytest` (version/specifier parsing) | Apache-2.0 / BSD-2-Clause |
| `pluggy` | `1.7.0` | Transitive dependency of `pytest` (plugin hook system) | MIT |
| `Pygments` | `2.21.0` | Transitive dependency of `pytest` (syntax highlighting) | BSD-2-Clause |
| `pip` | `26.2.2` | Python package installer | MIT |

> **Note:** Beyond `pygame==2.6.1`, the entire game (including SVG generation, 16-bit PCM WAV synthesis, polygon raycasting, and JSON persistence) relies solely on the **Python Standard Library** (`io`, `math`, `os`, `sys`, `json`, `time`, `wave`, `struct`, `random`, `dataclasses`, `typing`).

### Test Dependencies

- **Test Code Imports:** Across all 9 files in `tests/`, the only third-party package imported is `pygame` (`2.6.1`). All other test imports are Python Standard Library modules (`unittest`, `json`, `tempfile`, `os`, `sys`). None of the test files import `pytest` directly.
- **Test Runner Packages (`.venv`):** `unittest` is built into Python `3.13.5` and requires no extra packages. `pytest==9.2.0` (along with its transitive dependencies `colorama==0.4.6`, `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, `Pygments==2.21.0`) is installed in `.venv` as an optional test runner, though it is not declared in `requirements.txt`.

---

## 3. Repository Structure & Git Landscape

### Directory Layout

```text
Case_Unknown/
├── .github/modernize/.runtime/agent-hooks/   # Agent tooling hooks & telemetry scripts
├── .gitignore                                # Ignores .venv, __pycache__, save_game.json, assets/images/, etc.
├── GAMEPLAY_GUIDE.md                         # Player-facing gameplay manual (25.6 KB)
├── README.md                                 # Project overview, story, controls, setup (15.6 KB)
├── requirements.txt                          # Pinned runtime dependency (pygame==2.6.1)
├── save_game.json                            # Local JSON save file (currently "{}")
├── storyline.txt                             # Narrative design document (20.8 KB)
├── assets/
│   ├── __init__.py
│   ├── characters.py                         # Procedural SVG detective sprite generator (1,009 lines)
│   ├── props.py                              # Procedural SVG furniture/prop generator (1,180 lines)
│   ├── renderer.py                           # SVG-to-Surface rasterizer & cache (35 lines)
│   ├── svg_assets.py                         # Backward-compatibility re-export facade (81 lines)
│   ├── npcs/
│   │   ├── __init__.py
│   │   └── characters.py                     # Procedural SVG guard/fixer NPC sprites (723 lines)
│   ├── assets/                               # 10 high-res PNGs (evidence cards, desk, key, game over)
│   ├── audio/                                # 4 MP3 music tracks + 6 WAV bootstep SFX
│   └── legacy_character/                     # Superseded v1 detective sprites, portraits & script
├── src/
│   ├── __init__.py
│   ├── main.py                               # Entry point, 60 FPS loop, 10-state FSM (676 lines)
│   ├── settings.py                           # Display, room, physics, palette, state constants (69 lines)
│   ├── player.py                             # Player movement, collision, 4-dir animation (160 lines)
│   ├── room.py                               # Room rendering, Y-sorted furniture, doors, lighting (537 lines)
│   ├── rooms_data.py                         # Active 4-room + legacy 5-room definitions (957 lines)
│   ├── npc.py                                # Autonomous & fixed-path patrols + 70° vision cones (984 lines)
│   ├── interaction.py                        # Proximity prompts & noir inspection panel (503 lines)
│   ├── evidence_manager.py                   # 10 evidence items, 4 leads, 3 connections, 3 theories, deduction (733 lines)
│   ├── evidence_reveal.py                    # Modal popup on treasure/evidence reveal (197 lines)
│   ├── journal_view.py                       # 5-tab Investigation Journal UI (595 lines)
│   ├── map_view.py                           # Blueprint Precinct Map UI (245 lines)
│   ├── menu.py                               # Title menu, Normal/Hard mode select, Field Guide (484 lines)
│   ├── puzzles.py                            # NumberLockPuzzle & TileAlignPuzzle (390 lines)
│   ├── story_screens.py                      # Intro, correct ending, and lesser ending sequences (218 lines)
│   ├── game_over.py                          # Guard capture modal window (342 lines)
│   ├── save_manager.py                       # JSON save/load persistence (v2 schema) (129 lines)
│   ├── audio_manager.py                      # Procedural Synthesizer + AudioManager singleton (561 lines)
│   ├── treasure.py                           # Legacy 5-vault treasure & puzzle manager (158 lines)
│   ├── experience.py                         # Unused/legacy Detective Rank & EXP manager (185 lines)
│   └── ui/                                   # Reusable UI helpers (display scaling, primitives, frames)
└── tests/                                    # 7 test files + 2 preview rendering scripts
```

### Git Branches & Recent History

- **Active Branch:** `main` (clean working tree, synced with `origin/main`).
- **Other Branches:** `ashley_redesign`, `feat/game-directives`, `feat/room-svg-animations`, `feat/visual-polish`, `last_refinement`, `newtheme`, `npc_redesign`, `storyline`.
- **Recent Commits on `main`:**
  - `4c3ed75` — `refactor: clean up main.py by reorganizing docstring and improving code readability`
  - `294f43d` — `feat: update gameplay guide and README for windowed mode; enhance NPC behavior on game over`
  - `e622936` — `Refactor README for "The Silent Witness" game: update title, enhance story details, expand feature list, and clarify installation instructions.`
  - `1c92843` — `Merge branch 'last_refinement'`
  - `a9ee835` — `feat: implement evidence journal UI view with tabs and navigation`

---

## 4. System Architecture

### High-Level Pattern

`Case Unknown` is structured around a **centralized Finite State Machine (FSM)** in `src/main.py` backed by **decoupled domain managers** (`EvidenceManager`, `SaveManager`, `TreasureManager`, `InteractionManager`, `AudioManager`) and **stateless/modular UI overlays** (`MenuSystem`, `JournalView`, `PrecinctMapView`, `BasePuzzle`, `StorySequenceScreen`, `GameOverWindow`, `EvidenceRevealModal`).

### Game State Machine (`src/settings.py` & `src/main.py`)

Ten state constants are defined in `src/settings.py` (note: `STATE_EVIDENCE` is defined in `settings.py` as `"evidence"` while `STATE_PLAYING` handles inline inspection via `InteractionManager.is_inspecting`):

```mermaid
stateDiagram-v2
    [*] --> STATE_MENU
    STATE_MENU --> STATE_PLAYING : Resume Investigation
    STATE_MENU --> STATE_INTRO : Open Case File + Mode Select
    STATE_MENU --> STATE_MAP : Field Map
    STATE_MENU --> STATE_JOURNAL : Investigation Journal
    STATE_INTRO --> STATE_PLAYING : Story finished / skipped
    STATE_PLAYING --> STATE_MENU : Esc
    STATE_PLAYING --> STATE_JOURNAL : J (or Exit without deduction)
    STATE_PLAYING --> STATE_MAP : M / Tab
    STATE_PLAYING --> STATE_PUZZLE : Keypad door / puzzle prop
    STATE_PLAYING --> STATE_GAME_OVER : Guard detection >= 0.09s
    STATE_PLAYING --> STATE_ENDING : Exit stairwell + deduction submitted
    STATE_PUZZLE --> STATE_PLAYING : Closed or door unlocked
    STATE_PUZZLE --> STATE_REVEAL : Treasure puzzle solved
    STATE_REVEAL --> STATE_PLAYING : Modal closed
    STATE_JOURNAL --> STATE_PLAYING : Closed / correct deduction
    STATE_JOURNAL --> STATE_ENDING : Wrong deduction submitted
    STATE_MAP --> STATE_PLAYING : Closed (active game)
    STATE_MAP --> STATE_MENU : Closed (from menu)
    STATE_GAME_OVER --> STATE_MENU : Return to menu (save cleared)
    STATE_ENDING --> STATE_MENU : Ending finished (save cleared)
```

### Rendering & Display Pipeline

1. **Virtual Canvas & Scaling:** All rendering targets an off-screen `960 × 640` `pygame.Surface` (`SCREEN_WIDTH × SCREEN_HEIGHT`), then `pygame.transform.smoothscale` blits it to the display surface (supporting windowed `960 × 640` by default or fullscreen toggled via `F11` / `F`). Mouse events are mapped back into virtual coordinates via `src/ui/display.py:scale_mouse_event()`.
2. **2.5D Depth-Sorted Layering (`src/main.py` lines 587–664):**
   1. `room.draw_background(screen)` — cached room floor/walls/rugs/windows.
   2. `room.npc_controller.draw_vision(...)` — 70° guard vision cones (tinted red on alert).
   3. **Y-Sorted Entity Queue:** Furniture (`item["sort_y"]`), NPCs, and Player (`player.hitbox.bottom`) sorted ascending by Y coordinate for 2.5D overlap.
   4. `room.draw_lighting(screen)` — cached ambient shadow/lamp/sconce/moonlight overlay.
   5. HUD overlays — floating interaction prompt, inspection dialogue card, objective pill, active modal (`Journal`, `Puzzle`, `Map`, `Reveal`, `GameOver`), and `EvidenceManager` toast notifications.
3. **Frame Timing:** `clock.tick(60)` with `delta_time = min(delta_time, 0.05)` to prevent tunneling on frame spikes.

---

## 5. Module-by-Module Technical Breakdown

### Core Application & Configuration (`src/`)

| Module | Lines | Classes / Functions | Responsibility |
|---|---:|---|---|
| `src/main.py` | 676 | `main()` | Main 60 FPS loop, 10-state FSM, music context switching, room transitions, stealth detection timer (`0.09s` threshold, `0.8s` room-entry grace), save triggers. |
| `src/settings.py` | 69 | Constants only | Display (`960×640`, `FPS=60`, `FULLSCREEN=False`), room bounds (`840×540`, `WALL_THICKNESS=24`), physics (`PLAYER_SPEED=210`, `28×16` hitbox), noir color palette, state constants. |
| `src/player.py` | 160 | `Player` (7 methods) | 8-directional normalized WASD/Arrow movement, axis-separated AABB collision against `solid_objects`, 4-direction walk/idle animation (`WALK_ANIM_SPEED=0.18s`, `IDLE_ANIM_SPEED=0.50s`), throttled footsteps. |
| `src/room.py` | 537 | `Room` (10 methods) | Instantiates room geometry from `ROOMS_DATA`, caches background & lighting surfaces, places furniture & doors, manages `RoomNPCController`, checks door transitions & key/keypad/evidence gates. |
| `src/rooms_data.py` | 957 | `ROOMS_DATA` dict | Blueprints for **4 active rooms** (`crime_scene`, `records_room`, `recording_room`, `restricted_office`) + **5 legacy rooms** (`office`, `archive`, `morgue`, `lockup`, `interrogation`). |

### Narrative, Evidence & Persistence (`src/`)

| Module | Lines | Classes / Functions | Responsibility |
|---|---:|---|---|
| `src/evidence_manager.py` | 733 | `EvidenceItem`, `InvestigationQuestion`, `EvidenceConnection`, `CaseTheory`, `DeductionQuestion`, `JournalToast`, `EvidenceManager` (24 methods) | Manages 10 evidence items (`undiscovered` → `discovered` → `recorded` → `connected`), 4 leads, 3 clue connections, 3 theories, 3-question final deduction, `found_keys`, `unlocked_gates`, and toast queue. |
| `src/interaction.py` | 503 | `Interactable`, `InteractionManager` (12 methods) | Proximity detection (`player.get_interaction_reach()`), floating prompt, `760×500` noir inspection card with PNG artwork + parchment fallback + scrollable transcript, key discovery (`records_room_key`). |
| `src/journal_view.py` | 595 | `JournalView` (9 methods) | `860×560` 5-tab Investigation Journal: Discovered Evidence, Clue Connections, Active Leads, Competing Theories, and Final Deduction. |
| `src/save_manager.py` | 129 | `SaveManager` (6 methods) | Reads/writes `save_game.json` (`SAVE_VERSION = 2`), tracks room, player position, visited rooms, `game_mode`, evidence progression, and legacy `unlocked_treasures`. |
| `src/story_screens.py` | 218 | `StorySequenceScreen` (7 methods), `create_intro_sequence()`, `create_ending_sequence()`, `create_lesser_ending_sequence()` | Multi-slide narrative sequences with typewriter/fade presentation for opening, full victory ending, and lesser/wrong-deduction ending. |

### Stealth, AI, Puzzles & UI Overlays (`src/`)

| Module | Lines | Classes / Functions | Responsibility |
|---|---:|---|---|
| `src/npc.py` | 984 | `AutonomousNPC` (16 methods), `FixedPathNPC` (2 methods), `RoomNPCController` (7 methods), geometry helpers | Guard patrols: **Normal mode** spawns 2 `FixedPathNPC`s per patrolled room on deterministic loops; **Hard mode** spawns up to 3 `AutonomousNPC`s. Includes 70° raycast vision cone with wall/furniture occlusion and `0.30s` door-facing avoidance. |
| `src/puzzles.py` | 390 | `BasePuzzle`, `NumberLockPuzzle`, `TileAlignPuzzle` | 3-dial numeric keypad (used for Records Room east door code `4-1-7` and legacy safes) and 4-tile rotation puzzle (legacy `archive_vault`). |
| `src/menu.py` | 484 | `MenuSystem` (10 methods) | Illustrated noir title screen, Main Menu (`Resume`, `Open Case File`, `Field Map`, `Investigation Journal`, `Field Guide`, `Leave Precinct`), Normal/Hard `MODE_SELECT` screen, and Controls/Guide view. |
| `src/map_view.py` | 245 | `PrecinctMapView` (4 methods) | Blueprint-style precinct map displaying the 4 active rooms (`crime_scene`, `records_room`, `recording_room`, `restricted_office`), connections, current location, and visited status. |
| `src/game_over.py` | 342 | `GameOverWindow` (9 methods) | `500×250`+ capture modal displaying `game_over2.png` artwork and returning to Main Menu after clearing the save. |
| `src/evidence_reveal.py` | 197 | `EvidenceRevealModal` (5 methods) | Reveal popup for unlocked `TreasureItem`s (primarily used by legacy treasure puzzle flow). |
| `src/audio_manager.py` | 561 | `Synthesizer` (18 methods), `AudioManager` (16 methods), 7 helper functions | Procedural 44.1 kHz 16-bit stereo PCM waveform synthesizer (16 SFX generators), drop-in WAV/OGG/MP3 override loader, wood bootstep pool (`bootstep_1..6.wav`), music track manager, headless fallback. |

### UI Subpackage (`src/ui/`)

| Module | Lines | Exports | Purpose |
|---|---:|---|---|
| `src/ui/display.py` | 31 | `window_to_game_position()`, `scale_mouse_event()` | Maps window-space mouse coordinates to `960×640` virtual coordinates. |
| `src/ui/primitives.py` | 24 | `draw_noir_panel()`, `draw_label()`, `draw_button()` | Shared noir panel, border, text, and button drawing primitives. |
| `src/ui/evidence_reader.py` | 19 | `EvidenceReaderFrame` | Framed document reader container. |
| `src/ui/interaction_prompt.py` | 14 | `InteractionPrompt` | Floating interaction prompt badge. |
| `src/ui/puzzle.py` | 159 | `draw_puzzle_frame()`, `component_label()`, `wrap_text()` | Shared puzzle modal chrome and word-wrapping utilities. |

### Legacy / Unused Modules (`src/`)

- **`src/experience.py` (185 lines, `ExperienceManager`)**: Implements an EXP/Detective Rank ladder (`Junior Trainee` → `Chief Superintendent`), which is explicitly excluded from the active game design ("no character XP") and is only exercised by `tests/test_game.py::test_experience_system`.
- **`src/treasure.py` (158 lines, `TreasureManager`, `TreasureItem`)**: Manages 5 legacy puzzle vaults (`office_safe`, `archive_vault`, etc.) tied to the 5 legacy rooms in `ROOMS_DATA`. Still wired into `main.py` and `SaveManager` for backward compatibility, though not part of the active 4-room route.

---

## 6. Core Subsystems Deep Dive

### Active 4-Room Investigation Route

```text
[crime_scene] Commissioner's Office (No NPCs)
      │  (Collect brass key `records_room_key` under loose floorboard)
      ▼
[records_room] The Records Room (2 patrols)
      │  (Solve 3-digit keypad `4-1-7`, hinted by railway painting)
      ▼
[recording_room] The Recording Room (2 patrols)
      │  (Open passage)
      ▼
[restricted_office] Restricted Office — Deputy Commissioner Voss (2 patrols)
      │  (All 10 evidence items recorded + Final Deduction submitted)
      ▼
[Precinct Exit Stairwell] → Victory Ending or Lesser Ending
```

### Evidence & Deduction Graph (`EvidenceManager`)

- **10 Primary Evidence Items:**
  - *Commissioner's Office (4):* `commissioner_notes`, `missing_evidence_register`, `commissioner_appointment_record`, `crime_scene_observations`
  - *Records Room (2):* `altered_police_reports`, `records_movement_log`
  - *Recording Room (1):* `corrupt_officers_recording`
  - *Restricted Office (3):* `voss_authorization_doc`, `cleared_safe_inventory`, `private_correspondence`
- **4 Investigative Leads:** `q_corruption_inquiry`, `q_altered_evidence`, `q_final_meeting`, `q_coverup_trail`
- **3 Clue Connections:** `conn_investigation_corruption`, `conn_voss_operation`, `conn_voss_murder`
- **3 Competing Theories:** `theory_a` (Departmental Cover-up), `theory_b` (Personal Conflict), `theory_c` (Outside Operation)
- **3 Final Deduction Questions:** `dq_controller`, `dq_motive`, `dq_opportunity`

### Stealth & Vision Cone Math (`src/npc.py`)

- Guards cast a **70° field-of-view polygon** clipped against room boundaries (`room.floor_rect`) and furniture/wall `solid_objects` using ray-segment intersection (`segments_intersect`, `polygon_collides_with_rect`, `point_in_polygon`).
- **Normal Mode:** `FixedPathNPC` follows deterministic collision-free patrol loops in `records_room`, `recording_room`, and `restricted_office`.
- **Hard Mode:** `AutonomousNPC` uses seeded multi-circuit patrol paths (up to 3 circuits per room).
- **Grace & Threshold:** `0.8s` grace period on room entry; player must remain in an active cone for `0.09s` (`DETECTION_THRESHOLD`) to trigger capture (`GameOverWindow`) and wipe `save_game.json`.

---

## 7. Assets Inventory

### Procedural Vector Pipeline (`assets/`)

- **`assets/renderer.py`**: Rasterizes inline SVG XML strings via `pygame.image.load(io.BytesIO(...), "asset.svg")` and caches resulting `pygame.Surface` objects in `_SURFACE_CACHE` keyed by `(svg_code, width, height)`.
- **`assets/characters.py` (1,009 lines)**: Generates 4-direction, 4-frame detective sprites (`down`, `up`, `left`, `right`) with trench coat, fedora, and ground shadow.
- **`assets/npcs/characters.py` (723 lines)**: Generates patrolling guard/mob and fixer NPC animations.
- **`assets/props.py` (1,180 lines)**: Generates SVG furniture & environmental props (desks, leather sofas, filing cabinets, evidence boards, bookshelves, noir windows, rugs, plants, wall sconces, wall safes, autopsy tables, etc.).

### Raster Artwork (`assets/assets/` — ~59.0 MB total)

| File | Size | Usage |
|---|---:|---|
| `Commissioner’s Handwritten Notes.png` | 8,988.8 KB | Primary evidence inspection card |
| `Marked-Up Police Reports.png` | 8,856.6 KB | Primary evidence inspection card |
| `Evidence Register (Missing File).png` | 8,478.9 KB | Primary evidence inspection card |
| `Reel-to-Reel Recorder.png` | 8,366.1 KB | Primary evidence inspection card |
| `Sealed Authorization Document.png` | 7,781.1 KB | Primary evidence inspection card |
| `game_over2.png` | 5,856.1 KB | Capture modal background |
| `examination_desk.png` | 2,742.9 KB | Inspection/menu desk artwork |
| `Noir_Desk_After_the_Struggle.png` | 2,139.8 KB | Crime scene / desk artwork |
| `game_over.png` | 1,465.7 KB | Alternate game-over artwork |
| `key.png` | 1,395.2 KB | Key discovery artwork |

### Audio Assets (`assets/audio/` — ~18.9 MB total)

- **Music Tracks (MP3):** `Gravity’s_Slow_Pull.mp3` (6,657.2 KB, menu), `Rain_Against_the_Glass.mp3` (4,288.4 KB), `The_Unlit_Hallway.mp3` (4,216.2 KB, crime scene), `One_Final_Gasp.mp3` (3,649.8 KB, patrolled NPC rooms).
- **SFX Pool (WAV):** `bootstep_1.wav` – `bootstep_6.wav` (15.5–22.4 KB each).
- **Procedural Fallback:** 16 synthesized SFX waveforms in `Synthesizer` (`synth_puzzle_click`, `synth_puzzle_digit`, `synth_puzzle_solved`, `synth_puzzle_failed`, `synth_inspect_open`, etc.).

### Legacy Assets (`assets/legacy_character/`)

- Contains superseded v1 detective assets (`characters.py` [60.1 KB], `detective_portrait_v1.png`, `detective_sheet_v1.png`, and directional walk sheets totaling ~7.2 MB).

---

## 8. Test Suite & Verification Results

### Test Inventory (9 files in `tests/`)

| File | Runner Style | Cases | Focus Area |
|---|---|---:|---|
| `tests/test_audio_system.py` | `unittest.TestCase` | 9 | Singleton, 16 procedural waveforms, music tracks, volume/mute, bootstep pool, footstep throttling |
| `tests/test_end_to_end_playthrough.py` | `unittest.TestCase` | 2 | Full 4-room playthrough (intro → evidence → key → keypad `4-1-7` → deduction → ending) & save persistence |
| `tests/test_game_over_and_viewpoint.py` | `unittest.TestCase` | 9 | Vision cone polygon generation, ray occlusion, capture modal, NPC facing on game over, save clearing, art loading |
| `tests/test_mode_selection_and_fixed_npcs.py` | `unittest.TestCase` | 3 | Normal vs Hard mode UI flow, `FixedPathNPC` collision-free loops, `game_mode` persistence |
| `tests/test_predetermined_loop_patrol.py` | `unittest.TestCase` | 4 | Patrol loop definitions, 60s door-facing bound, invisible paths |
| `tests/test_directives_progression.py` | Bare `pytest` functions | 8 | Evidence states, clue connections, room blueprints, gates, journal tabs, save/load, intro/ending, NPC detection |
| `tests/test_game.py` | Bare `pytest` functions | 12 | SVG animations/props, player movement, room/doors, puzzles, map view, menu, EXP system, reveal modal, text wrap, legacy image check |
| `tests/render_character_preview.py` | Script | 0 | Outputs character sprite preview sheets to `tests/output/` |
| `tests/render_game_previews.py` | Script | 0 | Outputs room/game preview renders to `tests/output/` |

### Execution Results (Observed in this Session)

1. **`python -m unittest discover tests -v`** *(Recommended in `README.md`)*:
   - **Result:** **27 / 27 PASSED** (`4.988s`)
   - Covers all 5 `unittest.TestCase` suites (`test_audio_system`, `test_end_to_end_playthrough`, `test_game_over_and_viewpoint`, `test_mode_selection_and_fixed_npcs`, `test_predetermined_loop_patrol`).

2. **`python -m pytest -v`**:
   - **Result:** **40 PASSED, 7 FAILED** (`6.50s`, 47 collected)
   - *(Note: invoking `.venv\Scripts\pytest.exe` directly without `python -m pytest` fails collection with `ModuleNotFoundError: No module named 'src'` because `pytest.exe` does not prepend CWD to `sys.path`.)*
   - **Root-Cause Analysis of the 7 Pytest Failures:** All 7 failures occur in the two older bare-function test files (`test_directives_progression.py` and `test_game.py`) whose assertions lag behind the current 4-room / 10-evidence / mode-select design:
     - `test_directives_progression.py::test_clue_connections_and_lead_resolution` — asserts all connections/leads resolve after 5 evidence items, whereas the active case now requires 10 evidence items.
     - `test_directives_progression.py::test_progression_gates_and_room_unlocking` — stale gate/unlock expectations from the earlier progression draft.
     - `test_directives_progression.py::test_intro_and_ending_sequences` — stale story sequence assertions.
     - `test_game.py::test_reusable_multiple_rooms_and_doors` — tests legacy 5-room door layout expectations.
     - `test_game.py::test_blueprint_map_view` — asserts `len(map_view.room_nodes) == 5` (`office`, `archive`, `morgue`, `lockup`, `interrogation`), whereas `PrecinctMapView` now maps the 4 active rooms (`crime_scene`, `records_room`, `recording_room`, `restricted_office`).
     - `test_game.py::test_menu_system_navigation` — expects pressing Enter on `NEW_GAME` to immediately return `"NEW_GAME"`, whereas `MenuSystem` now transitions to `MODE_SELECT` (Normal/Hard) first.
     - `test_game.py::test_no_references_to_images_directory` — scans `.py` files for the substring `"assets/images"` and trips on a docstring comment in `src/interaction.py` rather than an actual asset load.

---

## 9. Technical Debt, Gaps & Recommendations

1. **Reconcile Stale Pytest Suites:** Update `tests/test_directives_progression.py` and `tests/test_game.py` to match the current 4-room / 10-evidence / `MODE_SELECT` architecture (or migrate/remove superseded assertions), and add `pytest.ini` / `pyproject.toml` with `pythonpath = .` so `pytest` works directly without `python -m pytest`.
2. **Pin Dev Dependencies:** Add `pytest==9.2.0` to a `requirements-dev.txt` or `pyproject.toml` `[project.optional-dependencies]` so contributors have a reproducible test environment.
3. **Prune or Archive Legacy Code & Assets:**
   - `src/experience.py`, the 5 legacy rooms in `src/rooms_data.py`, and `assets/legacy_character/` (~7.2 MB) are no longer part of the active game.
   - The 10 PNGs in `assets/assets/` total ~59 MB (several are 7.7–9.0 MB each for `760×500` inspection cards); downscaling/optimizing them would dramatically reduce repository size and load times.
4. **False-Positive String Check:** Update `test_no_references_to_images_directory` in `tests/test_game.py` to ignore docstrings/comments (or remove the legacy mention in `src/interaction.py`).
