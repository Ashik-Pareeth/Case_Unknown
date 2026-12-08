the

# Case Unknown - Complete Player Gameplay Guide

## The player’s role

You are a detective arriving at Central Precinct after the Commissioner calls you late at night. The Commissioner is already dead. Officers are searching the building for documents. Your task is to explore the restricted case route, inspect objects, record 10 primary evidence items, trace three major conclusions, choose a theory, make a final accusation, and leave with the recovered evidence.

This is not a combat game. Most danger comes from avoiding patrol guards and paying attention to their forward vision cones.

## 1. Opening the game

The game opens in a 960 x 640 window so it is easier to capture screenshots. Press `F11` or `F` to toggle fullscreen. The default title screen is a dark noir investigation desk.

The left side shows a rain-lit window with vertical and horizontal framing and an illustrated city silhouette. The bottom edge has a wooden desk. A warm desk lamp pool fills part of the scene, and a detective portrait stands on the right. The title reads:

> CASE UNKNOWN
> The Midnight Syndicate Mystery

A central panel contains:

- `RESUME INVESTIGATION`
- `OPEN CASE FILE`
- `FIELD MAP [M]`
- `INVESTIGATION JOURNAL [J]`
- `FIELD GUIDE & CONTROLS`
- `LEAVE PRECINCT`

Resume is unavailable until a valid save exists. Selecting Open Case File changes the panel to mode selection.

## 2. Choosing a mode

| Mode   | What the player experiences                                                                                                |
| ------ | -------------------------------------------------------------------------------------------------------------------------- |
| Normal | Two fixed patrol guards in each patrol-equipped room; paths are predictable and guards never pause randomly.               |
| Hard   | The autonomous seeded patrol system may use up to three guards in each patrol-equipped room. Movement is less predictable. |

Normal and Hard only change patrol behavior. They do not change the evidence, puzzles, room order, or final deduction.

After choosing a mode, the opening cutscene begins.

## 3. Opening phone call

The opening sequence is a 740 x 460 centered, dark dossier panel with a brass inner frame.

Scene 1 - **10:05 PM**

The Commissioner says he needs the detective at the precinct and asks for them to come alone. He explains that something is happening inside the department that he cannot explain over the phone and that he does not know who he can trust. The Commissioner tells the detective not to use the main entrance if possible.

The call ends.

Scene 2 - **PRECINCT 13 / CASE FILE 001**

A title card identifies the next scene as 11:47 PM. The detective enters the Commissioner's Office alone.

The in-game panel describes:

- The Commissioner lying motionless beside his desk
- Papers scattered across the floor
- Officers searching the precinct for what he left behind
- A need to reconstruct the event through the remaining records

Advance the opening with `SPACE`, `Enter`, `E`, or a left mouse click.

After the opening is completed, the game saves and starts at the crime scene. The initial objective reads:

> OBJECTIVE: Find out what the Commissioner was investigating.

## 4. Main gameplay screen

Rooms use a top-down 960 x 640 game surface. The actual playable architectural shell is approximately 840 x 540 pixels, surrounded by margins.

The visual style is:

- Dark grey-black wall panels
- Warm mahogany or cool concrete floors
- Brass doorway frames
- Desk lamps and wall sconces
- Window moonlight and ambient shadow
- Vector character sprites
- 2.5D depth sorting, so objects and characters can appear in front of or behind furniture

The detective:

- Moves at 210 pixels per second
- Uses a 28 x 16 foot hitbox
- Has 52 x 68 pixel directional sprites
- Uses a four-frame walk cycle and a slower idle animation
- Plays bootstep sounds at a walking cadence

Walls and solid furniture prevent movement. The room is not a free-floating map: doorways are the intended transitions.

At the top-left, the active objective appears in a gold-brass pill. It changes after the first evidence item is recorded:

> OBJECTIVE: Recover the evidence and escape the precinct.

## 5. Movement and controls

| Action                      | Controls                            |
| --------------------------- | ----------------------------------- |
| Move                        | `W A S D` or arrow keys             |
| Move diagonally             | Hold a combination of movement keys |
| Inspect / interact          | `E` or `Space`                      |
| Close an inspection panel   | `E`, `Space`, or `Esc`              |
| Open Investigation Journal  | `J`                                 |
| Open blueprint map          | `M` or `Tab`                        |
| Pause/menu                  | `Esc`                               |
| Toggle fullscreen           | `F11` or `F`                        |
| Scroll a long inspection    | Mouse wheel                         |
| Select/rotate a keypad dial | Arrow keys, `W A S D`, or mouse     |
| Direct keypad digit         | `0`-`9`                             |
| Show keypad hint            | `H`                                 |
| Check keypad                | `Enter` or `Space`                  |

From the main menu, `W/S` or arrow keys navigate buttons. `Enter` or `Space` activates. `Esc` can return a menu to the previous level or resume an active investigation.

## 6. How interactions look

Every usable object has a proximity trigger. When the detective gets close enough, the game shows a small floating interaction badge over or beside the object.

The badge gently moves vertically. Press `E` or `Space` to open the evidence/observation panel.

The inspection panel is 760 x 500 pixels and appears over a dimmed room. It contains:

- A dark brass-and-charcoal frame
- **FIELD NOTE / PRECINCT 13** at the top
- The object name
- A **EVIDENCE FILED** or **OBSERVATION** badge
- A description of the object
- A transcript/document area
- A 170-pixel visual card
- Close and scroll hints

If a custom PNG is available, the card displays that artwork. Otherwise, the game shows a parchment-style fallback with document lines and a case seal.

The panel's footer says whether the item was filed in the journal. Evidence is filed automatically when opened.

Opening the same evidence again does not create a duplicate entry.

## 7. Room 1 - Commissioner's Office

The first room is the crime scene. The floor uses warm brown parquet. The wall contains windows, an evidence board, sconces, and the east door to the Records Room.

The room contains:

- The Commissioner's body
- A crime desk
- An overturned chair
- An office bookshelf
- A pried-open filing cabinet
- A leather sofa
- Scattered papers
- A rain-streaked window
- A loose floorboard containing the Records Room key

The Commissioner is lying beside the desk. The scene suggests he was meeting someone he allowed into the office.

### Evidence 1 - Commissioner's Investigation Notes

**Where to find it:** The Commissioner's Desk

The desk has a lamp, scattered papers, and handwritten documents. The visual card shows the Commissioner's Handwritten Notes.

The transcript says three felony investigations closed prematurely, each missing key exhibits, and the transfer slips share identical review codes.

Its handwritten margin entry is:

> Same authorization chain. Different cases. This is not an administrative mistake.

**What it establishes:** The Commissioner uncovered a repeated, deliberate pattern of evidence manipulation.

### Evidence 2 - Missing Evidence Register

**Where to find it:** The Office Filing Cabinet

The cabinet drawer is pried open. The evidence card is a typed internal custody register.

The register lists Cases 412, 439, 458, and 471. Their exhibits are logged as `Transferred for Review`, but the chain-of-custody receipts are incomplete or unsigned. Several removals reference senior administration.

**What it establishes:** Physical evidence was removed from official custody with improper or missing paperwork.

### Evidence 3 - Commissioner's Personal Appointment Record

**Where to find it:** The Office Bookshelf

The bookshelf contains precinct regulations and a personal appointment diary behind them.

The diary records:

> 22:24 - Private meeting: Deputy Commissioner Adrian Voss (Office)

The reminder beneath it says:

> Ask Voss about the original transfer sheets. Do not accept another copy.

**What it establishes:** The Commissioner scheduled a private confrontation with Voss and specifically wanted the original transfer sheets.

### Evidence 4 - Crime-scene Observations

**Where to find it:** The Commissioner's Body and Scene

Inspecting the body and room records the detective's observations:

- No obvious forced entry on the door or courtyard window
- Two drinking glasses beside the desk
- Furniture disturbed in a brief struggle
- A torn document on the blotter

The assessment is:

> The Commissioner was meeting someone he allowed into the office.

**What it establishes:** This was probably a private meeting, not an ordinary break-in.

### Records Room Key

**Where to find it:** The loose broken floorboard beside the desk

Examining it opens a key card showing a brass key with a tag reading:

> RECORDS ROOM

The toast:

> KEY FOUND

appears, and the east door can now be opened.

Before the key is found, the east doorway is blocked. The player is pushed away and shown:

> PASSAGE RESTRICTED

## 8. Room 2 - Records Room

The room is built in cool concrete tones instead of warm mahogany. It contains:

- A case reports cabinet
- A clerk's records inspection table
- A bound precinct archive
- A wastebasket
- An evidence board
- A wall sconce
- A railway painting
- An east keypad doorway

The west door returns to the Commissioner's Office.

Patrols operate in this room. The first investigation action should be observation: watch the guard routes before crossing open floor.

### Evidence 5 - Altered Police Reports

**Where to find it:** The Case Reports Cabinet

The marked reports show original and amended entries. The altered copies remove key physical exhibits.

The full transcript says the three unrelated cases share authorization reference `#AD-19`. A clipped note reads:

> Revised as per administrative instruction.

**What it establishes:** Several records were deliberately amended to conceal missing exhibits.

### Evidence 6 - Records Movement and Access Log

**Where to find it:** The Records Inspection Table

The log records:

- Case bundles 412, 439, and 458 moving repeatedly between 23:00 and 02:00
- Senior-level credentials authorizing each transfer
- Keycard `#002` for A. Voss entering the Commissioner's Office at 22:24
- Voss exiting at 22:46
- His official sign-out sheet saying he left the building at 20:15

**What it establishes:** Voss was inside the precinct during the murder window and his official departure record is false.

### Keypad clue

**Where to find it:** Railway Painting

The faded railway landscape has three mile markers. Examining it shows:

> The railway markers read 4, 1, 7 from left to right.

This is the code for the east keypad.

## 9. The three-dial keypad

Approaching the east door opens a 640 x 470 mechanical panel.

The panel contains:

- A title: `East Passage Keypad`
- Three vertical dials
- A gold outline around the selected dial
- `+` and `-` controls
- A `HINT` button
- A `CHECK` button
- A close control

Initial digits are 0-0-0. The target is 4-1-7.

Controls:

- Left/Right or A/D selects a digit
- Up/Down or W/S changes a digit
- 0-9 enters a digit directly and advances
- Enter/Space checks the combination
- H reveals or hides the hint
- Esc or close X exits the puzzle

An incorrect attempt produces red text and a low rejection buzzer. A correct combination produces a green success line, a solved chime, and a relay unlock sound. The gate is permanently unlocked for the current save.

The player is returned slightly away from the door and continues in the Recording Room.

## 10. Room 3 - Recording Room

This room uses warm parquet, acoustic wall panels, wall sconces, a central rug, and reel-storage shelves. It contains a heavy Playback Chair and a central Audio Playback Console.

### Evidence 7 - Corrupt Officers' Recording

**Where to find it:** The Audio Playback Console

The custom image shows a reel-to-reel recorder with two reels and a red RECORD indicator.

The transcript is:

> OFFICER 1: “Did you find the original register?”
> OFFICER 2: “No. He kept copies somewhere.”
> OFFICER 1: “The Deputy said we need everything before morning.”
> OFFICER 2: “What about the Commissioner?”
> OFFICER 1: “He's not going to be a problem anymore.”
> OFFICER 2: “You said that before.”

**What it establishes:** Voss directed officers to recover the Commissioner's copies and knew the Commissioner was no longer to be considered a problem.

The east door leads directly to Voss's Restricted Office.

## 11. Room 4 - Restricted Office

Voss's office uses dark grey-brown parquet, an executive desk, a pushed-back chair, an ajar safe, a black leather settee, a window, wall sconces, and the Directorate seal.

The west passage returns to the Recording Room.

The south stairwell leads to the precinct exit. It remains blocked until:

1. All 10 evidence items are recorded.
2. The Final Deduction is submitted.

Without all evidence, the blocked exit names how many items are missing and identifies a location for the first missing item.

### Evidence 8 - Voss's Authorization Document

**Where to find it:** Pinned beneath the blotter on Voss's Desk

The document is Administrative Directive `AD-19 - INTERNAL REVIEW`.

It says:

- Authorized by Deputy Commissioner Adrian Voss
- Cases 412, 439, 458, and 471
- Physical exhibits are to be held under Restricted Administrative Custody
- Standard precinct disclosure is suspended

**What it establishes:** Voss officially authorized the suppression and administrative custody of the case exhibits.

### Evidence 9 - Cleared Safe Inventory

**Where to find it:** Voss's Office Safe

The safe is ajar. Its inventory lists Original Transfer Receipts and Administrative Correspondence, all marked `REMOVED - dated tonight`.

A handwritten note says:

> Original records to be destroyed after review.

**What it establishes:** Voss was actively removing records that could expose the scheme.

### Evidence 10 - Private Correspondence

**Where to find it:** The leather portfolio on Voss's settee

The Commissioner asks Voss why original transfer sheets do not match the official register.

Voss replies that the matters fall under his administrative authority, directs further questions through proper channels, and says the matter should remain internal.

The Commissioner's handwritten final note says:

> He knows I have the originals.

**What it establishes:** Voss knew the Commissioner was investigating him and had a motive to stop the inquiry.

## 12. Complete evidence count

| Room                  | Evidence                                                                                     |
| --------------------- | -------------------------------------------------------------------------------------------- |
| Commissioner's Office | Investigation Notes, Missing Evidence Register, Appointment Record, Crime-scene Observations |
| Records Room          | Altered Police Reports, Records Movement and Access Log                                      |
| Recording Room        | Corrupt Officers' Recording                                                                  |
| Restricted Office     | Voss Authorization, Cleared Safe Inventory, Private Correspondence                           |

The active exit requires all 10 evidence items. The former/legacy standalone treasure items do not count toward this case.

## 13. Investigation Journal - Evidence tab

Open the journal with `J`.

The journal is 860 x 560 pixels, with three fixed top tabs and two additional tabs:

1. Discovered Evidence
2. Clue Connections
3. Active Leads
4. Competing Theories
5. Final Deduction

Use `1` through `5`, or `TAB`, to switch tabs. Use the arrow keys or `W/S` to navigate journal entries.

The Evidence tab is split into:

- A scrollable left item list
- A detailed right-side transcript pane

Evidence entries show:

- Name
- Found location
- `RECORDED` or `CONNECTED`
- Classification as primary evidence
- Short summary
- Full readable document text

## 14. Clue Connections tab

The connections tab records three conclusions. A conclusion appears only after every item it requires is recorded.

### Conclusion 1 - Investigating Corruption

Linked evidence:

- Commissioner's Investigation Notes
- Missing Evidence Register
- Altered Police Reports

Deduction:

> The Commissioner uncovered a deliberate pattern of evidence removal and altered police reports inside his own department.

### Conclusion 2 - Voss Controlled the Operation

Linked evidence:

- Records Movement and Access Log
- Corrupt Officers' Recording
- Voss's Authorization Document
- Cleared Safe Inventory

Deduction:

> Adrian Voss held direct administrative authority over the transfers, cleared his safe of original records, and directed officers to recover remaining copies.

### Conclusion 3 - Voss Murdered the Commissioner

Linked evidence:

- Commissioner's Appointment Record
- Crime-scene Observations
- Records Movement and Access Log
- Private Correspondence
- Corrupt Officers' Recording

Deduction:

> Voss met the Commissioner privately at 10:24 PM, falsified his departure log, had motive to stop exposure of the originals, and sent officers to clean up afterward.

## 15. Active Leads tab

The journal tracks four leads:

1. **What was the Commissioner investigating?**
   - Requires notes and the missing evidence register.
2. **Who authorized the removal and alteration of evidence?**
   - Requires altered reports, the access log, and Voss authorization.
3. **What happened during the Commissioner's final meeting?**
   - Requires the appointment record, scene observations, access log, recording, and correspondence.
4. **What happened to the original transfer records?**
   - Requires the cleared safe inventory and Voss authorization.

A lead is marked `RESOLVED` only after all required evidence is recorded. The list also provides a new room or evidence hint.

## 16. Competing Theories tab

The player can select a current focus among:

- **Departmental Cover-up**
- **Personal Conflict**
- **Outside Operation**

Theory status is updated as evidence is recorded.

For example:

- Notes and missing evidence cause the cover-up theory to gain support.
- Authorization, access log, and recording can mark it `Strongly Supported`.
- Personal conflict becomes contradicted once the departmental evidence establishes a clear motive and timeline.
- Outside operation loses support once internal access and Voss authority become clear.

Selecting a theory changes the current-focus indicator. It does not create a branch or change the evidence.

## 17. Final Deduction tab

The final tab presents three questions:

1. **Who controlled the evidence-diversion operation?**
   - Night-shift Records Officer
   - Deputy Commissioner Adrian Voss
   - An outside criminal enforcer

2. **Why was the Commissioner murdered?**
   - To prevent exposure of the evidence-diversion operation
   - An unrelated personal financial dispute
   - A random break-in for precinct cash

3. **Who had the opportunity to murder him?**
   - A window intruder
   - The morning Records Officer
   - Adrian Voss, during their private 10:24 PM meeting

Use Left/Right or click to change a choice. Press `Enter` or click the submission line to submit.

Correct answer selection is:

- Voss controlled the operation
- He murdered the Commissioner to prevent exposure
- Voss had the private-meeting opportunity

The submission is saved. It determines which ending follows at the exit.

Approaching the exit before deduction opens this tab automatically and shows:

> FINAL DEDUCTION REQUIRED

## 18. Field map

Press `M` or `Tab` to open the 780 x 520 blueprint.

The map shows only active rooms that have been visited:

- Commissioner's Office
- Records Room
- Recording Room
- Restricted Office

The current room has a gold frame. Other visited rooms have blue frames. Hallway lines appear when both linked rooms have been visited.

The map header shows the visited count. A north marker, grid, registration marks, and corridor lines give it a survey/architectural appearance.

Close it with `M`, `Tab`, `Esc`, or a mouse click.

## 19. Patrol and stealth

In the three patrol-equipped rooms, guards are mob-style NPCs with wide hats, dark coats, and masks.

Normal mode:

- Uses fixed loops
- Has two guards in each equipped room
- Is fully deterministic
- Guards continue walking and never randomly pause

Hard mode:

- Uses up to three guards
- Follows seeded autonomous loops
- Has nonrandom multi-point patrol routes
- Uses guard-to-furniture and guard-to-player collision checks

The guard's view is a translucent 70-degree forward cone, with a 190-pixel hard-mode range and a 160-pixel normal fixed range.

To remain hidden:

- Observe before crossing open floor
- Break the line of sight behind desks or cabinets
- Use walls to block the ray/polygon
- Wait for a guard to turn away
- Avoid the doorway when the guard is directly facing it
- Do not remain visible after triggering a guard alert

Guards use line-of-sight checks and should not remain aimed at an exit doorway for more than 0.30 seconds. While paused or idle, they do not point toward a doorway.

## 20. Guard capture

When the detective intersects a guard's vision polygon:

1. The guard cone changes to an alerted color.
2. The guard alert sting plays.
3. A short detection timer rises.
4. At the configured threshold, the player is apprehended.

The capture popup is 500 x 250 pixels. It dims the room and shows:

- Left-side image
- **INVESTIGATION FAILED**
- **CAUGHT.**
- `Your cover has been blown.`
- The reason for the capture
- `PRESS ANY KEY OR CLICK TO CONTINUE`

The popup waits 0.35 seconds before accepting input. Any key or mouse button closes it. The active save is cleared, and the game returns to the main menu.

## 21. Escape and endings

Approach the south stairwell in Voss's Restricted Office.

If fewer than 10 evidence items are recorded, the stairwell opens a blocked passage message and returns the detective slightly away from the door.

If all evidence is recorded but no final deduction was submitted, the journal opens at the Final Deduction tab.

After submission:

### Correct ending

The ending sequence begins with a **FINAL JOURNAL ENTRY**:

- Voss's authorization, access log, and correspondence support the murder conclusion.
- The Commissioner was killed because he discovered the corruption.
- The officers were not acting independently.
- The person with authority organized the cover-up.

The second scene is:

> PRECINCT 13
> CASE FILE 001 - CLOSED

It says the detective exits with the evidence and that the investigation has begun.

### Incorrect ending

The lesser ending is titled:

> CASE FILE 001 - UNRESOLVED

It explains that the player left with documents but failed to connect the evidence-diversion scheme, motive, and opportunity. The person who ordered the cover-up remains in command.

Both escape outcomes clear the active save.

## 22. Saving and resuming

The game writes `save_game.json` automatically after:

- The opening sequence
- Recording evidence
- Finding the brass key
- Unlocking a gate
- Moving to another room
- Some puzzle completion actions

The saved data contains:

- Save version and timestamp
- Level and current room
- Player coordinates
- Visited room set
- Normal or Hard mode
- Evidence states
- Clue connection IDs
- Found keys
- Unlocked gates
- Legacy treasure unlock IDs
- Selected theory
- Final deduction answers
- Whether a deduction was submitted or was correct

Resume Investigation loads the current room and position, evidence, keys, gates, selected theory, and deduction progress.

Capture and final escape clear the save. Starting a new case resets evidence and unlock states, but the opening sequence plays again.

## 23. Differences from legacy content

`src/rooms_data.py` contains additional standalone legacy rooms:

- Detective Office
- Evidence Archive
- Morgue
- Lockup
- Interrogation Room

`src/treasure.py` contains additional standalone puzzle treasure items. They are not connected to the active four-room storyline and do not appear in the active mission route or 10-item evidence requirement.

This guide describes only the implemented, active `crime_scene -> records_room -> recording_room -> restricted_office` route.
