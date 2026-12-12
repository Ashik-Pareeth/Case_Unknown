from __future__ import annotations
import sys
import os

# Ensure repository root is in sys.path before importing src.* modules
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

import pygame
from src.audio_manager import (
    play_crime_scene_music,
    play_menu_music,
    play_npc_room_music,
    play_sound,
    stop_menu_music,
)
from src.settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TITLE,
    COLOR_BG,
    UI_PANEL_BG,
    UI_PANEL_BORDER,
    UI_TEXT_TITLE,
    FULLSCREEN,
    STATE_MENU,
    STATE_INTRO,
    STATE_PLAYING,
    STATE_PUZZLE,
    STATE_MAP,
    STATE_JOURNAL,
    STATE_REVEAL,
    STATE_GAME_OVER,
    STATE_ENDING,
)
from src.player import Player
from src.room import Room
from src.rooms_data import ROOMS_DATA
from src.interaction import InteractionManager
from src.treasure import TreasureManager
from src.map_view import PrecinctMapView
from src.menu import MenuSystem
from src.evidence_manager import EvidenceManager
from src.journal_view import JournalView, TAB_DEDUCTION
from src.save_manager import SaveManager
from src.evidence_reveal import EvidenceRevealModal
from src.puzzles import NumberLockPuzzle
from src.game_over import GameOverWindow
from src.story_screens import (
    create_intro_sequence,
    create_ending_sequence,
    create_lesser_ending_sequence,
)
from src.ui.display import scale_mouse_event


"""
Case Unknown — Main Game Application.

A 2D single-player detective mystery game built with pure Python, Pygame, and SVG vector graphics.
Strictly adheres to directives.txt:
- Progression through narrative understanding and world unlocking (no traditional RPG XP).
- Evidence states: Undiscovered -> Discovered -> Recorded -> Connected.
- Level 1 Investigation: The Silent Witness (4 interconnected rooms).
- Inspection panel with full readable transcripts and recorded indicators.
- 3-tab Evidence Journal: Discovered Evidence, Clue Connections, Active Leads.
- Local JSON save/load persistence.
"""


def main():
    pygame.init()
    pygame.font.init()

    flags = pygame.FULLSCREEN if FULLSCREEN else 0
    window_size = (0, 0) if FULLSCREEN else (SCREEN_WIDTH, SCREEN_HEIGHT)
    pygame.display.set_mode(window_size, flags)
    screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    # Core Investigative Systems
    evidence_mgr = EvidenceManager()
    save_mgr = SaveManager()
    treasure_mgr = TreasureManager()
    interaction_mgr = InteractionManager(evidence_mgr)
    journal_view = JournalView(evidence_mgr)
    menu = MenuSystem(treasure_mgr, evidence_mgr=evidence_mgr)
    map_view = PrecinctMapView(treasure_mgr)

    # Initial State: Attempt to load saved progress or start in Level 1 Room 1
    # (directives.txt §4)
    saved_state = save_mgr.load_game(evidence_mgr, treasure_mgr=treasure_mgr)
    if saved_state:
        current_room_id = saved_state["current_room_id"]
        visited_rooms = saved_state["visited_rooms"]
        game_mode = saved_state.get("game_mode", "hard")
        player = Player(
            start_x=saved_state["player_pos"][0], start_y=saved_state["player_pos"][1]
        )
        has_active_game = True
    else:
        current_room_id = "crime_scene"
        visited_rooms = {current_room_id}
        game_mode = "normal"
        player = Player(start_x=415, start_y=415)
        player.direction = "left"
        player.update_rects()
        has_active_game = False

    room_data = ROOMS_DATA.get(current_room_id, ROOMS_DATA["crime_scene"])
    room = Room(
        interaction_mgr,
        current_room_id,
        room_data,
        treasure_mgr,
        evidence_mgr=evidence_mgr,
        game_mode=game_mode,
    )

    active_puzzle = None
    active_treasure_id = None
    active_door_gate_id = None
    active_door_wall = None
    door_hints_shown = set()
    active_reveal = None
    game_over_modal = None
    active_story = None
    objective_updated = len(evidence_mgr.get_recorded_items()) > 0
    current_objective = (
        "Recover the evidence and escape the precinct."
        if objective_updated
        else "Find out what the Commissioner was investigating."
    )
    objective_font = pygame.font.SysFont("segoeui", 12, bold=True)
    room_entry_grace = 0.8
    detection_timer = 0.0
    DETECTION_THRESHOLD = 0.09
    game_state = STATE_MENU
    previous_music_context = None

    def persist_progress():
        save_mgr.save_game(
            current_room_id,
            (player.pos.x, player.pos.y),
            visited_rooms,
            evidence_mgr,
            treasure_mgr=treasure_mgr,
            game_mode=game_mode,
        )

    running = True

    while running:
        delta_time = clock.tick(FPS) / 1000.0
        delta_time = min(delta_time, 0.05)

        # Switch tracks only when the menu/room music context changes.
        if game_state == STATE_MENU:
            music_context = "menu"
        elif current_room_id == "crime_scene" and game_state not in (
            STATE_INTRO,
            STATE_ENDING,
        ):
            music_context = "crime_scene"
        elif room.npc_controller.npcs and game_state not in (
            STATE_INTRO,
            STATE_ENDING,
        ):
            music_context = "npc_room"
        else:
            music_context = None

        if music_context != previous_music_context:
            if music_context == "menu":
                play_menu_music()
            elif music_context == "crime_scene":
                play_crime_scene_music()
            elif music_context == "npc_room":
                play_npc_room_music()
            else:
                stop_menu_music()
            previous_music_context = music_context

        # =============================================================
        # 1. EVENT PROCESSING
        # =============================================================
        for event in pygame.event.get():
            event = scale_mouse_event(event)
            if event.type == pygame.QUIT:
                running = False
                break

            # Global display toggle
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_F11, pygame.K_f):
                pygame.display.toggle_fullscreen()
                continue

            # ---------------------------------------------------------
            # State: MENU
            # ---------------------------------------------------------
            if game_state == STATE_MENU:
                action = menu.handle_event(event, has_active_game)
                if action == "RESUME":
                    game_state = STATE_PLAYING
                elif action == "NEW_GAME":
                    game_mode = menu.selected_mode
                    evidence_mgr = EvidenceManager()
                    treasure_mgr.reset()
                    interaction_mgr.set_evidence_manager(evidence_mgr)
                    interaction_mgr.active_evidence = None
                    interaction_mgr.is_inspecting = False
                    journal_view = JournalView(evidence_mgr)
                    menu.evidence_mgr = evidence_mgr
                    current_room_id = "crime_scene"
                    visited_rooms = {current_room_id}
                    room = Room(
                        interaction_mgr,
                        current_room_id,
                        ROOMS_DATA[current_room_id],
                        treasure_mgr,
                        evidence_mgr=evidence_mgr,
                        game_mode=game_mode,
                    )
                    player = Player(start_x=415, start_y=415)
                    player.direction = "left"
                    player.update_rects()
                    has_active_game = True
                    active_puzzle = None
                    active_treasure_id = None
                    active_door_gate_id = None
                    active_door_wall = None
                    door_hints_shown = set()
                    active_reveal = None
                    objective_updated = False
                    current_objective = (
                        "Find out what the Commissioner was investigating."
                    )
                    room_entry_grace = 0.8
                    detection_timer = 0.0
                    active_story = create_intro_sequence()
                    game_state = STATE_INTRO
                elif action == "MAP":
                    game_state = STATE_MAP
                elif action == "JOURNAL":
                    game_state = STATE_JOURNAL
                elif action == "QUIT":
                    running = False
                    break

            # ---------------------------------------------------------
            # State: INTRO / ENDING
            # ---------------------------------------------------------
            elif game_state in (STATE_INTRO, STATE_ENDING):
                if active_story:
                    active_story.handle_event(event)

            # ---------------------------------------------------------
            # State: JOURNAL
            # ---------------------------------------------------------
            elif game_state == STATE_JOURNAL:
                if journal_view.handle_event(event):
                    outcome = journal_view.deduction_outcome
                    journal_view.deduction_outcome = None
                    if outcome == "wrong":
                        save_mgr.clear_save()
                        has_active_game = False
                        active_story = create_lesser_ending_sequence()
                        game_state = STATE_ENDING
                    elif outcome == "correct":
                        persist_progress()
                        evidence_mgr._queue_toast(
                            "DEDUCTION CONFIRMED",
                            "Proceed to the Precinct Exit to close the case.",
                        )
                        game_state = STATE_PLAYING if has_active_game else STATE_MENU
                    else:
                        if has_active_game:
                            persist_progress()
                        game_state = STATE_PLAYING if has_active_game else STATE_MENU

            # ---------------------------------------------------------
            # State: MAP
            # ---------------------------------------------------------
            elif game_state == STATE_MAP:
                if map_view.handle_event(event):
                    game_state = STATE_PLAYING if has_active_game else STATE_MENU

            # ---------------------------------------------------------
            # State: PUZZLE
            # ---------------------------------------------------------
            elif game_state == STATE_PUZZLE:
                if active_puzzle:
                    active_puzzle.handle_event(event)
                    if active_puzzle.is_closed:
                        if active_door_gate_id:
                            if active_door_wall == "right":
                                player.pos.x -= 28
                            elif active_door_wall == "left":
                                player.pos.x += 28
                            elif active_door_wall == "top":
                                player.pos.y += 28
                            elif active_door_wall == "bottom":
                                player.pos.y -= 28
                            player.update_rects()
                        active_door_gate_id = None
                        active_door_wall = None
                        active_puzzle = None
                        active_treasure_id = None
                        game_state = STATE_PLAYING
                    elif active_puzzle.is_solved and active_door_gate_id:
                        play_sound("door_unlocked")
                        evidence_mgr.unlocked_gates.add(active_door_gate_id)
                        evidence_mgr._queue_toast(
                            "PASSAGE UNLOCKED", "The keypad clicks open."
                        )
                        persist_progress()
                        active_door_gate_id = None
                        active_door_wall = None
                        active_puzzle = None
                        game_state = STATE_PLAYING
                    elif active_puzzle.is_solved and active_treasure_id:
                        play_sound("puzzle_solved")
                        treasure_mgr.unlock_treasure(active_treasure_id)
                        persist_progress()
                        item = treasure_mgr.get_treasure(active_treasure_id)
                        room = Room(
                            interaction_mgr,
                            current_room_id,
                            ROOMS_DATA[current_room_id],
                            treasure_mgr,
                            evidence_mgr=evidence_mgr,
                            game_mode=game_mode,
                        )
                        active_puzzle = None
                        active_treasure_id = None
                        if item:
                            active_reveal = EvidenceRevealModal(item)
                            game_state = STATE_REVEAL
                        else:
                            game_state = STATE_PLAYING

            # ---------------------------------------------------------
            # State: REVEAL
            # ---------------------------------------------------------
            elif game_state == STATE_REVEAL:
                if active_reveal:
                    if active_reveal.handle_event(event) or active_reveal.is_closed:
                        active_reveal = None
                        game_state = STATE_PLAYING

            # ---------------------------------------------------------
            # State: GAME OVER
            # ---------------------------------------------------------
            elif game_state == STATE_GAME_OVER:
                if game_over_modal:
                    game_over_modal.handle_event(event)

            # ---------------------------------------------------------
            # State: PLAYING
            # ---------------------------------------------------------
            elif game_state == STATE_PLAYING:
                # Key shortcuts
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        game_state = STATE_MENU
                        continue
                    elif event.key == pygame.K_j:
                        play_sound("journal_flip")
                        game_state = STATE_JOURNAL
                        continue
                    elif event.key in (pygame.K_m, pygame.K_TAB):
                        play_sound("journal_flip")
                        game_state = STATE_MAP
                        continue

                # Interaction modal / dialogue handling
                prev_recorded = len(evidence_mgr.get_recorded_items())
                prev_keys = len(evidence_mgr.found_keys)
                consumed = interaction_mgr.handle_event(event)
                if (
                    len(evidence_mgr.get_recorded_items()) > prev_recorded
                    or len(evidence_mgr.found_keys) > prev_keys
                ):
                    persist_progress()
                if consumed and interaction_mgr.trigger_puzzle_request:
                    t_id = interaction_mgr.trigger_puzzle_request
                    interaction_mgr.trigger_puzzle_request = None
                    active_puzzle = treasure_mgr.create_puzzle(t_id)
                    if active_puzzle:
                        active_treasure_id = t_id
                        game_state = STATE_PUZZLE

        # =============================================================
        # 2. UPDATE GAME LOGIC
        # =============================================================
        evidence_mgr.update(delta_time)
        room.update_npcs(delta_time)

        if game_state == STATE_MENU:
            menu.update(delta_time)

        elif game_state == STATE_INTRO:
            if active_story:
                active_story.update(delta_time)
                if active_story.is_finished:
                    active_story = None
                    game_state = STATE_PLAYING
                    evidence_mgr._queue_toast("OBJECTIVE", current_objective)
                    persist_progress()

        elif game_state == STATE_ENDING:
            if active_story:
                active_story.update(delta_time)
                if active_story.is_finished:
                    active_story = None
                    game_state = STATE_MENU

        elif game_state == STATE_MAP:
            map_view.update(delta_time)

        elif game_state == STATE_PUZZLE:
            if active_puzzle:
                active_puzzle.update(delta_time)

        elif game_state == STATE_REVEAL:
            if active_reveal:
                active_reveal.update(delta_time)
                if active_reveal.is_closed:
                    active_reveal = None
                    game_state = STATE_PLAYING

        elif game_state == STATE_GAME_OVER:
            if game_over_modal:
                if game_over_modal.update(delta_time):
                    game_over_modal = None
                    game_state = STATE_MENU

        elif game_state == STATE_PLAYING:
            if interaction_mgr.is_inspecting:
                player.state = "idle"
                player.velocity = pygame.Vector2(0, 0)
            else:
                player.handle_input()

            player.update(delta_time, room.solid_objects)
            interaction_mgr.update(delta_time, player.get_interaction_reach())

            if not objective_updated and len(evidence_mgr.get_recorded_items()) > 0:
                objective_updated = True
                current_objective = "Recover the evidence and escape the precinct."
                evidence_mgr._queue_toast("NEW OBJECTIVE", current_objective)

            if room_entry_grace > 0:
                room_entry_grace = max(0.0, room_entry_grace - delta_time)

            # Check viewpoint collision with patrolling NPCs (requires physical entry
            # into viewpoint)
            spotted = (room_entry_grace <= 0) and room.check_player_spotted(player)
            if spotted:
                if detection_timer == 0.0:
                    play_sound("guard_alert")
                detection_timer += delta_time
                if detection_timer >= DETECTION_THRESHOLD:
                    save_mgr.clear_save()
                    has_active_game = False
                    interaction_mgr.active_evidence = None
                    interaction_mgr.is_inspecting = False
                    room.npc_controller.freeze_at_player((player.pos.x, player.pos.y))
                    play_sound("game_over")
                    game_over_modal = GameOverWindow(
                        reason="A patrol officer spotted you inside the restricted corridor.",
                        image_path="assets/assets/game_over2.png",
                    )
                    game_state = STATE_GAME_OVER
                    detection_timer = 0.0
                    continue
            else:
                detection_timer = max(0.0, detection_timer - delta_time * 2.0)

            # Door notices appear immediately and repeated contact extends the
            # same toast instead of adding another one to the queue.
            door = room.check_door_transitions(player.hitbox)
            if door and door.get("door_code"):
                locked_door = door["door"]
                active_door_gate_id = locked_door["gate_id"]
                active_door_wall = locked_door["wall"]
                active_puzzle = NumberLockPuzzle(
                    title="East Passage Keypad",
                    target_code=locked_door["pin_code"],
                    hint=locked_door.get("door_hint", "Examine the room for a clue."),
                    reward_name="Recording Room Access",
                )
                if active_door_gate_id not in door_hints_shown:
                    evidence_mgr._queue_toast(
                        "KEYPAD LOCKED",
                        "The keypad needs a code. Press H for a hint.",
                    )
                    door_hints_shown.add(active_door_gate_id)
                game_state = STATE_PUZZLE
            elif door and door.get("blocked"):
                play_sound("door_locked")
                if door["door"].get("escape_exit"):
                    missing = [
                        item
                        for item in evidence_mgr.evidence_db.values()
                        if not evidence_mgr.is_recorded(item.id)
                    ]
                    if missing:
                        total_ev = len(evidence_mgr.evidence_db)
                        msg = f"Need {len(missing)}/{total_ev}: check {missing[0].room_name}"
                    else:
                        msg = door["door"].get("gate_msg", "This passage is locked.")
                else:
                    msg = door["door"].get("gate_msg", "This passage is locked.")
                evidence_mgr.show_or_extend_toast("PASSAGE RESTRICTED", msg)
                wall = door["door"]["wall"]
                if wall == "right":
                    player.pos.x -= 16
                elif wall == "left":
                    player.pos.x += 16
                elif wall == "top":
                    player.pos.y += 16
                elif wall == "bottom":
                    player.pos.y -= 16
                player.update_rects()
            elif door and door.get("escape"):
                if not evidence_mgr.deduction_submitted:
                    play_sound("journal_flip")
                    journal_view.current_tab = TAB_DEDUCTION
                    player.pos.y -= 16
                    player.update_rects()
                    evidence_mgr.show_or_extend_toast(
                        "FINAL DEDUCTION REQUIRED",
                        "Complete your final accusation in the Journal before exiting.",
                    )
                    game_state = STATE_JOURNAL
                else:
                    play_sound("door_open")
                    save_mgr.clear_save()
                    has_active_game = False
                    active_story = (
                        create_ending_sequence()
                        if evidence_mgr.deduction_correct
                        else create_lesser_ending_sequence()
                    )
                    game_state = STATE_ENDING
            elif door:
                play_sound("door_open")
                current_room_id = door["target_room"]
                visited_rooms.add(current_room_id)
                player.pos = pygame.Vector2(*door["target_pos"])
                player.update_rects()
                target_data = ROOMS_DATA.get(current_room_id, ROOMS_DATA["crime_scene"])
                room = Room(
                    interaction_mgr,
                    current_room_id,
                    target_data,
                    treasure_mgr,
                    evidence_mgr=evidence_mgr,
                    game_mode=game_mode,
                )
                persist_progress()
                room_entry_grace = 0.8
                detection_timer = 0.0

        # =============================================================
        # 3. RENDERING
        # =============================================================
        if game_state == STATE_MENU:
            menu.draw(screen, has_active_game)

        elif game_state in (STATE_INTRO, STATE_ENDING) and active_story:
            active_story.draw(screen)

        elif game_state in (
            STATE_PLAYING,
            STATE_PUZZLE,
            STATE_MAP,
            STATE_REVEAL,
            STATE_JOURNAL,
            STATE_GAME_OVER,
        ):
            screen.fill(COLOR_BG)

            # 3.1 Room Environment & Decor
            room.draw_background(screen)
            alerted_npcs = set()
            if game_state == STATE_PLAYING and room_entry_grace <= 0:
                for npc in room.npc_controller.npcs:
                    if npc.collides_with_vision(
                        player, bounds=room.floor_rect, solid_objects=room.solid_objects
                    ):
                        alerted_npcs.add(npc)
            room.npc_controller.draw_vision(
                screen, room.floor_rect, alerted_npcs=alerted_npcs
            )

            # 3.2 Depth-Sorted Entities
            draw_queue = []
            for item in room.furniture_items:
                draw_queue.append(
                    {
                        "sort_y": item["sort_y"],
                        "draw": lambda surf=item["surface"], rect=item[
                            "rect"
                        ]: screen.blit(surf, rect),
                    }
                )
            draw_queue.extend(room.npc_controller.draw_queue(screen))
            draw_queue.append(
                {
                    "sort_y": player.hitbox.bottom,
                    "draw": lambda: player.draw(screen),
                }
            )
            draw_queue.sort(key=lambda x: x["sort_y"])

            for element in draw_queue:
                element["draw"]()

            # 3.3 Atmospheric Lighting
            room.draw_lighting(screen)

            # 3.4 Floating Prompts & Inspection Panel
            if game_state == STATE_PLAYING:
                interaction_mgr.draw_prompt(screen)
                interaction_mgr.draw_dialogue(screen)
                if not interaction_mgr.is_inspecting:
                    obj_label = f"OBJECTIVE: {current_objective}"
                    obj_surf = objective_font.render(obj_label, True, (225, 205, 145))
                    pill_w = obj_surf.get_width() + 24
                    pill = pygame.Surface((pill_w, 28), pygame.SRCALPHA)
                    pill.fill((16, 20, 26, 205))
                    pygame.draw.rect(
                        pill,
                        (140, 118, 72, 220),
                        (0, 0, pill_w, 28),
                        1,
                        border_radius=4,
                    )
                    pill.blit(obj_surf, (12, 6))
                    screen.blit(pill, (16, 12))

            # 3.6 Modals
            if game_state == STATE_JOURNAL:
                journal_view.render(screen)

            elif game_state == STATE_PUZZLE and active_puzzle:
                active_puzzle.draw(screen)

            elif game_state == STATE_MAP:
                map_view.draw(screen, current_room_id, visited_rooms)

            elif game_state == STATE_REVEAL and active_reveal:
                active_reveal.draw(screen)

            elif game_state == STATE_GAME_OVER and game_over_modal:
                game_over_modal.draw(screen)

            # 3.7 Subtle Journal Toast Notification (§2.3)
            evidence_mgr.render_toast(screen)

        display_surface = pygame.display.get_surface()
        scaled_frame = pygame.transform.smoothscale(screen, display_surface.get_size())
        display_surface.blit(scaled_frame, (0, 0))
        pygame.display.flip()

    stop_menu_music()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
