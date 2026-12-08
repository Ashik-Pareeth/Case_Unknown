# Case Unknown: The Silent Witness

Case Unknown is a 2D top-down noir detective mystery built in Python and Pygame. The player investigates the murder of the Police Commissioner inside Central Precinct, follows a trail of altered evidence and administrative records, avoids patrolling guards, and submits a final accusation from the Investigation Journal.

The implemented case contains four playable rooms and 10 primary evidence items. It does not use character XP, combat, or a dialogue tree. Progress comes from recording evidence, recognizing clue relationships, unlocking passages, answering investigative leads, selecting a theory, and completing the final deduction.

## Implemented Story

At 10:05 PM, the Commissioner calls the detective and asks for help at the precinct. He says there are things inside the department that he cannot explain over the phone and tells the detective to come alone.

At 11:47 PM, the detective enters the Commissioner's Office. The Commissioner is dead beside his desk. Papers are scattered, the precinct is under search, and unnamed officers are looking for the documents the Commissioner kept.

The investigation reveals an evidence-diversion scheme:

- Senior administrators diverted and suppressed exhibits from multiple criminal cases.
- Police reports were rewritten to remove key physical evidence.
- Deputy Commissioner Adrian Voss authorized the transfers.
- Voss met the Commissioner privately, then used the following events to conceal the operation.

The detective never has a direct conversation or confrontation with Voss. The story is reconstructed through documents, scene observations, access logs, correspondence, and a reel-to-reel recording.

## Core Features

- Four-room connected investigation:
  - Commissioner's Office / Crime Scene
  - Records Room
  - Recording Room
  - Restricted Office
- Key-gated east passage from the crime scene
- Three-digit keypad puzzle for the Records Room's east door
- Evidence-gated south stairwell exit
- 10 primary evidence items in the active case
- Three clue conclusions
- Four active investigative leads
- Three competing theories with live plausibility status
- Three-question final deduction and wrong/correct endings
- Normal and Hard patrol modes
- 70-degree guard vision cones with furniture and wall occlusion
- No-permission stealth capture and save clearing
- Three-tab-style evidence presentation plus theory and deduction screens
- Local JSON save and load support
- Fully synthesized Pygame audio with optional music and sound asset overrides
- Mouse and keyboard support

## Current Active Route

```text
Commissioner's Office
        |
        | brass Records Room key
        v
Records Room
        |
        | keypad code: 4-1-7
        v
Recording Room
        |
        v
Restricted Office
        |
        | all evidence + final deduction
        v
Precinct stairwell / escape
```

The opening save starts in the Commissioner's Office. The room is currently intentionally free of patrolling NPCs. The Records Room, Recording Room, and Restricted Office contain patrols in Hard mode and fixed two-route patrols in Normal mode.

## Evidence in the Active Case

### Commissioner's Office

1. **Commissioner's Investigation Notes**
   - Notes cover three investigations that closed with missing exhibits and repeated transfer codes.
   - Margin entry: “Same authorization chain. Different cases. This is not an administrative mistake.”

2. **Missing Evidence Register**
   - Logs cases with exhibits marked “Transferred for Review.”
   - Several receipts are incomplete or unsigned and reference senior administration.

3. **Commissioner's Personal Appointment Record**
   - Records a 10:24 PM private meeting with Deputy Commissioner Adrian Voss.
   - A reminder asks the detective to demand the original transfer sheets.

4. **Crime-scene Observations**
   - The detective notes no obvious forced entry, two drinking glasses, disturbed furniture, and a torn document.
   - The scene suggests the Commissioner allowed the visitor inside.

### Records Room

5. **Altered Police Reports**
   - Three unrelated reports have key exhibit entries removed.
   - All share internal authorization reference `#AD-19`.
   - A margin note reads “Revised as per administrative instruction.”

6. **Records Movement and Access Log**
   - Records after-hours file movement and keycard access.
   - Voss's keycard entered the Commissioner's Office at 22:24 and exited at 22:46.
   - Voss's official sign-out records him leaving at 20:15, contradicting the keycard evidence.

### Recording Room

7. **Corrupt Officers' Recording**
   - Reel 13-B records officers searching for the original register.
   - One says Voss gave the order to recover everything before morning.
   - One says the Commissioner “is not going to be a problem anymore.”

### Restricted Office

8. **Voss's Authorization Document**
   - Administrative Directive `AD-19`, signed by Adrian Voss.
   - Consolidates and suppresses exhibits from Cases 412, 439, 458, and 471 under restricted custody.

9. **Cleared Safe Inventory**
   - Lists original transfer receipts and administrative correspondence removed from the safe tonight.
   - A note says original records should be destroyed after review.

10. **Private Correspondence**
    - The Commissioner asks Voss why original transfer sheets do not match the register.
    - Voss invokes his administrative authority and asks the inquiry to remain internal.
    - The Commissioner's handwritten note says Voss knows the Commissioner has the originals.

## Investigation Journal

Press `J` to open the 860 x 560 pixel detective dossier. It contains five tabs:

1. **Discovered Evidence**
   - Scrollable recorded evidence list
   - Room location and `RECORDED` / `CONNECTED` status
   - Short description and full transcript

2. **Clue Connections**
   - Three implemented conclusions
   - **Conclusion 1: Investigating Corruption**
   - **Conclusion 2: Voss Controlled the Operation**
   - **Conclusion 3: Voss Murdered the Commissioner**

3. **Active Leads**
   - Four unresolved/resolved investigative questions

4. **Competing Theories**
   - Departmental Cover-up
   - Personal Conflict
   - Outside Operation
   - Status and a short explanatory note update as evidence is collected
   - The player can select a theory as the current focus

5. **Final Deduction**
   - Three choices for controller, motive, and opportunity
   - Enter or mouse submission checks the accusation
   - Correct: closing and complete evidence ending
   - Incorrect: lesser unresolved ending

The exit also opens the deduction tab if it has not been submitted. This prevents leaving without making the final accusation.

## Clue Deductions

The three clue conclusions are evidence-gated:

- **Investigating Corruption** combines the Commissioner's notes, missing evidence register, and altered reports.
- **Voss Controlled the Operation** combines the access log, recording, authorization, and cleared safe inventory.
- **Voss Murdered the Commissioner** combines the appointment record, scene observations, access log, correspondence, and recording.

The final correct answers are:

1. Deputy Commissioner Adrian Voss controlled the evidence-diversion operation.
2. The Commissioner was murdered to prevent exposure of the operation.
3. Voss had the opportunity during their private 10:24 PM meeting.

## Main Menu

The title card includes the illustrated detective, rain-lit window, desk lamp, `CASE UNKNOWN` title, and a noir investigation desk panel.

Available menu options are:

- Resume Investigation
- Open Case File
- Field Map
- Investigation Journal
- Field Guide and Controls
- Leave Precinct

Starting a new case opens Normal/Hard mode selection. Clicking or keyboard selection starts the opening story sequence.

## Controls

| Action | Controls |
|---|---|
| Move | `W A S D` or arrow keys |
| Inspect / interact / close | `E` or `Space` |
| Open journal | `J` |
| Open map | `M` or `Tab` |
| Pause/menu | `Esc` |
| Toggle fullscreen | `F11` or `F` |
| Puzzle dial selection | Arrow keys, `W A S D`, mouse |
| Puzzle digits | `0`-`9` |
| Puzzle hint | `H` |
| Check keypad | `Enter` or `Space` |
| Scroll inspection text | Mouse wheel |

## Player and Level Rules

- Movement speed is 210 pixels per second.
- The detective hitbox is 28 x 16 pixels with a four-frame, four-direction animated sprite.
- The game renders at 960 x 640 and runs at 60 FPS.
- The game starts in a 960 x 640 window for easier screenshot capture; press `F11` or `F` to toggle fullscreen.
- Furniture, walls, and NPC hitboxes block movement.
- Interaction prompts appear near usable objects and can be closed by keyboard or escape.
- Evidence is changed from `Undiscovered` to `Recorded`, and it becomes `Connected` once its conclusion is discovered.
- A door key and keypad gate are separate from evidence collection.
- All 10 evidence items must be recorded before the escape door becomes available.
- The final deduction must also be submitted before the escape succeeds.

## Doors and Puzzles

### Brass Key Door

The east door in the Commissioner's Office is locked by `records_room_key`. The key is hidden beneath a loose floorboard near the desk. A **KEY FOUND** toast appears after collection.

Attempting the door before finding the key shows **PASSAGE RESTRICTED** and pushes the detective back.

### Recording Room Keypad

The railway painting in the Records Room displays mile markers `4`, `1`, and `7`. The east door opens a three-dial keypad.

- Starting digits: `0, 0, 0`
- Target: `4, 1, 7`
- Hint: `H`
- Wrong entry: red feedback and rejection sound
- Correct entry: gate marked unlocked and automatic return to play

The keypad can be closed with `Esc`, X, or the close control.

### Exit Stairwell

The stairwell in the Restricted Office is blocked until all 10 primary evidence items are recorded. It then asks for the final deduction. A wrong submitted deduction still allows the escape but starts the lesser ending.

## Stealth and Patrols

Normal mode uses fixed, predictable routes in the Records Room, Recording Room, and Restricted Office. Each of those rooms has two fixed patrol circuits.

Hard mode uses the seeded autonomous patrol system and up to three routes per equipped room. The crime scene has no NPCs. Autonomous guards follow predetermined invisible paths, animate in four directions, avoid doorway-facing for more than 0.30 seconds, and check collisions against furniture.

Each guard uses a 70-degree cone. Detection occurs only when the player's body/hitbox enters the guard viewpoint polygon. Furniture and walls block ray/polygon visibility.

If the player stays in an active guard cone long enough, the guard alert countdown reaches the 0.09-second threshold and the game opens the capture screen. The normal current save is cleared before return to the menu.

## Visuals and Rendering

- Procedural Pygame/SVG-like vector character sprites
- Four-direction walk and idle animation frames
- 2.5D depth sorting for furniture and characters
- Room-specific floor styles and color palettes
- Warm lamps, wall sconces, moonlight/window effects, and ambient tints
- Cached room backgrounds and lighting surfaces
- A 760 x 500 evidence inspection panel
- A 170-pixel visual card plus document/transcript text
- PNG evidence assets with parchment fallback rendering
- A blueprint-style field map
- A 500 x 250 capture panel

## Saving

The save manager writes `save_game.json` with:

- Save format version
- Timestamp
- Level
- Current room
- Player position
- Visited rooms
- Game mode
- Evidence states
- Clue connections
- Keys and unlocked gates
- Legacy treasure unlock IDs
- Selected theory
- Deduction answers and submission state

Progress is saved after the introduction, evidence discovery, key discovery, gate and treasure unlocking, and room transitions. Loading restores evidence, keys, gates, connections, mode, theory, deduction state, and position.

Capture and successful or unsuccessful escape clear the active save.

## Project Layout

```text
Case_Unknown/
├── assets/
│   ├── audio/                 # Optional MP3 or drop-in music/audio files
│   ├── assets/                # Evidence PNG artwork and game-over images
│   ├── characters.py          # Detective vector animation source
│   ├── npcs/                  # Mob guard vector assets
│   ├── props.py               # Legacy/standalone prop definitions
│   ├── renderer.py            # Vector rendering support
│   └── svg_assets.py          # Room and character asset catalog
├── src/
│   ├── main.py                # Main loop and game state machine
│   ├── settings.py            # Display, room, physics, and state constants
│   ├── story_screens.py       # Opening, correct ending, and lesser ending
│   ├── menu.py                # Main menu, mode select, controls, dossier
│   ├── player.py              # Movement and sprite animation
│   ├── room.py                # Room geometry, collisions, doors, lighting
│   ├── rooms_data.py          # Active case plus legacy room definitions
│   ├── npc.py                 # Normal and autonomous patrol AI
│   ├── interaction.py         # Proximity prompts and inspection panels
│   ├── evidence_manager.py    # 10 evidence items, leads, theories, deduction
│   ├── journal_view.py        # Five-tab Investigation Journal
│   ├── map_view.py            # Blueprint field map
│   ├── puzzles.py             # Number and tile puzzles
│   ├── treasure.py            # Legacy standalone treasure/puzzle definitions
│   ├── save_manager.py        # JSON persistence
│   ├── game_over.py           # Capture popup
│   └── audio_manager.py       # Synthesized and asset-backed audio
├── tests/
├── README.md
├── GAMEPLAY_GUIDE.md
├── storyline.txt
└── requirements.txt
```

`src/rooms_data.py` also contains legacy standalone rooms—Detective Office, Evidence Archive, Morgue, Lockup, and Interrogation Room—and `src/treasure.py` contains its separate puzzle vaults. Those legacy areas and five treasures are not part of the active four-room route or 10-item investigation.

## Installation

### Prerequisites

- Python 3.10 or newer
- Pygame 2.6.1

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/main.py
```

Optional fallback commands:

```powershell
python -m pip install pygame==2.6.1
```

## Testing

Run the full suite from the repository root:

```powershell
python -m unittest discover tests
```

The suite covers rendering, movement and collision, patrol behavior, normal/hard mode selection, audio, evidence progression, save/reload, journal tabs, the keypad, wrong/correct deductions, endings, and four-room end-to-end playthrough behavior.

## Reference Documents

- [Gameplay Guide](GAMEPLAY_GUIDE.md) - complete player-facing walkthrough and screen guide
- [Storyline Design](storyline.txt) - full narrative and evidence design
