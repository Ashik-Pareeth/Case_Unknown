"""
End-to-end automated playthrough test for the four-room Case Unknown storyline.

Exercises:
- Intro sequence completion
- TreasureManager reset and save/load persistence
- Walking/positioning in each of the 4 rooms, inspecting evidence & key objects
- Immediate save/reload mid-investigation
- Key-gated door, 3-digit PIN keypad puzzle (4-1-7), and evidence-gated escape exit
- All 5 evidence items, 3 clue connections, 4 resolved questions, and ending sequence
"""

import os
import sys
import tempfile
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.evidence_manager import EvidenceManager
from src.interaction import InteractionManager
from src.journal_view import JournalView, TAB_EVIDENCE, TAB_CONNECTIONS, TAB_QUESTIONS, TAB_THEORIES, TAB_DEDUCTION
from src.player import Player
from src.puzzles import NumberLockPuzzle
from src.room import Room
from src.rooms_data import ROOMS_DATA
from src.save_manager import SaveManager
from src.settings import SCREEN_HEIGHT, SCREEN_WIDTH
from src.story_screens import create_ending_sequence, create_intro_sequence, create_lesser_ending_sequence
from src.treasure import TreasureManager


class TestEndToEndPlaythrough(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.font.init()
        pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    def _interact_with_object(self, interaction_mgr: InteractionManager, player: Player, obj_id: str):
        """Positions player reach over the target interactable and presses [E] twice (open & close)."""
        target = next(o for o in interaction_mgr.interactables if o.obj_id == obj_id)
        player.pos = pygame.Vector2(target.trigger_rect.centerx, target.trigger_rect.centery)
        player.update_rects()
        interaction_mgr.update(0.016, target.trigger_rect)
        self.assertIsNotNone(interaction_mgr.active_object)
        self.assertEqual(interaction_mgr.active_object.obj_id, obj_id)

        press_e = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_e})
        self.assertTrue(interaction_mgr.handle_event(press_e))
        self.assertTrue(interaction_mgr.is_inspecting)
        self.assertTrue(interaction_mgr.handle_event(press_e))
        self.assertFalse(interaction_mgr.is_inspecting)

    def test_treasure_reset_and_save_persistence(self):
        """Verify TreasureManager.reset() clears unlocks and SaveManager persists them."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            save_path = os.path.join(tmp_dir, "save_game.json")
            save_mgr = SaveManager(save_path)
            evidence_mgr = EvidenceManager()
            treasure_mgr = TreasureManager()

            treasure_mgr.unlock_treasure("office_safe")
            self.assertTrue(treasure_mgr.is_unlocked("office_safe"))

            self.assertTrue(
                save_mgr.save_game(
                    "crime_scene",
                    (415.0, 415.0),
                    {"crime_scene"},
                    evidence_mgr,
                    treasure_mgr=treasure_mgr,
                )
            )

            # New Game reset clears unlocks
            treasure_mgr.reset()
            self.assertFalse(treasure_mgr.is_unlocked("office_safe"))

            # Reloading from save restores treasure unlocks
            loaded = save_mgr.load_game(EvidenceManager(), treasure_mgr=treasure_mgr)
            self.assertIsNotNone(loaded)
            self.assertTrue(treasure_mgr.is_unlocked("office_safe"))

    def test_full_four_room_playthrough(self):
        """Play from intro through all 4 rooms, puzzles, save/reload, and ending."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            save_path = os.path.join(tmp_dir, "save_game.json")
            save_mgr = SaveManager(save_path)

            # 1. Intro sequence
            intro = create_intro_sequence()
            for _ in range(10):
                if intro.is_finished:
                    break
                intro.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
                intro.update(1.0)
            self.assertTrue(intro.is_finished)

            evidence_mgr = EvidenceManager()
            treasure_mgr = TreasureManager()
            treasure_mgr.reset()
            interaction_mgr = InteractionManager(evidence_mgr)
            player = Player(start_x=415, start_y=415)

            # 2. Room 1: Crime Scene
            current_room_id = "crime_scene"
            visited_rooms = {current_room_id}
            room = Room(interaction_mgr, current_room_id, ROOMS_DATA[current_room_id], treasure_mgr, evidence_mgr)

            # East door is initially locked
            east_door = next(d for d in room.doorways if d["wall"] == "right")
            self.assertTrue(room.check_door_transitions(east_door["trigger_rect"]).get("blocked"))

            # Inspect desk, filing cabinet, bookshelf, body, and hidden key
            self._interact_with_object(interaction_mgr, player, "commissioner_desk")
            self._interact_with_object(interaction_mgr, player, "commissioner_cabinet")
            self._interact_with_object(interaction_mgr, player, "commissioner_bookshelf")
            self._interact_with_object(interaction_mgr, player, "commissioner_body")
            self._interact_with_object(interaction_mgr, player, "hidden_records_key")

            self.assertTrue(evidence_mgr.is_recorded("commissioner_notes"))
            self.assertTrue(evidence_mgr.is_recorded("missing_evidence_register"))
            self.assertTrue(evidence_mgr.is_recorded("commissioner_appointment_record"))
            self.assertTrue(evidence_mgr.is_recorded("crime_scene_observations"))
            self.assertTrue(evidence_mgr.has_key("records_room_key"))

            # Immediate save & reload check mid-case
            self.assertTrue(
                save_mgr.save_game(
                    current_room_id,
                    (player.pos.x, player.pos.y),
                    visited_rooms,
                    evidence_mgr,
                    treasure_mgr=treasure_mgr,
                )
            )
            reloaded_ev = EvidenceManager()
            reloaded_tm = TreasureManager()
            loaded_state = save_mgr.load_game(reloaded_ev, treasure_mgr=reloaded_tm)
            self.assertIsNotNone(loaded_state)
            self.assertEqual(loaded_state["current_room_id"], "crime_scene")
            self.assertTrue(reloaded_ev.is_recorded("commissioner_notes"))
            self.assertTrue(reloaded_ev.is_recorded("missing_evidence_register"))
            self.assertTrue(reloaded_ev.has_key("records_room_key"))

            # Transition to Records Room
            transition = room.check_door_transitions(east_door["trigger_rect"])
            self.assertEqual(transition["target_room"], "records_room")
            current_room_id = transition["target_room"]
            visited_rooms.add(current_room_id)
            room = Room(interaction_mgr, current_room_id, ROOMS_DATA[current_room_id], treasure_mgr, evidence_mgr)

            # 3. Room 2: Records Room
            self._interact_with_object(interaction_mgr, player, "ledger_cabinet")
            self._interact_with_object(interaction_mgr, player, "clerk_table")
            self._interact_with_object(interaction_mgr, player, "railway_painting")
            self.assertTrue(evidence_mgr.is_recorded("altered_police_reports"))
            self.assertTrue(evidence_mgr.is_recorded("records_movement_log"))

            keypad_door = next(d for d in room.doorways if d["wall"] == "right")
            door_check = room.check_door_transitions(keypad_door["trigger_rect"])
            self.assertTrue(door_check.get("door_code"))

            # Solve keypad with 4-1-7
            puzzle = NumberLockPuzzle(
                title="East Passage Keypad",
                target_code=door_check["door"]["pin_code"],
                hint=door_check["door"].get("door_hint", ""),
                reward_name="Recording Room Access",
            )
            for key in (pygame.K_4, pygame.K_1, pygame.K_7, pygame.K_RETURN):
                puzzle.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": key}))
            self.assertTrue(puzzle.is_solved)

            evidence_mgr.unlocked_gates.add(door_check["door"]["gate_id"])
            transition = room.check_door_transitions(keypad_door["trigger_rect"])
            self.assertEqual(transition["target_room"], "recording_room")
            current_room_id = transition["target_room"]
            visited_rooms.add(current_room_id)
            room = Room(interaction_mgr, current_room_id, ROOMS_DATA[current_room_id], treasure_mgr, evidence_mgr)

            # 4. Room 3: Recording Room
            self._interact_with_object(interaction_mgr, player, "audio_console")
            self.assertTrue(evidence_mgr.is_recorded("corrupt_officers_recording"))

            east_door = next(d for d in room.doorways if d["wall"] == "right")
            transition = room.check_door_transitions(east_door["trigger_rect"])
            self.assertEqual(transition["target_room"], "restricted_office")
            current_room_id = transition["target_room"]
            visited_rooms.add(current_room_id)
            room = Room(interaction_mgr, current_room_id, ROOMS_DATA[current_room_id], treasure_mgr, evidence_mgr)

            # 5. Room 4: Restricted Office
            escape_door = next(d for d in room.doorways if d.get("escape_exit"))
            self.assertTrue(room.check_door_transitions(escape_door["trigger_rect"]).get("blocked"))

            self._interact_with_object(interaction_mgr, player, "voss_desk")
            self._interact_with_object(interaction_mgr, player, "voss_safe")
            self._interact_with_object(interaction_mgr, player, "executive_sofa")
            self.assertEqual(len(evidence_mgr.get_recorded_items()), 10)
            self.assertTrue(evidence_mgr.has_all_required_evidence())
            self.assertEqual(len(evidence_mgr.get_discovered_connections()), 3)
            self.assertTrue(all(q.resolved for q in evidence_mgr.get_all_questions()))

            # Verify competing theories updated and can be focused
            theories = {t.id: t for t in evidence_mgr.get_theories()}
            self.assertEqual(theories["theory_a"].status, "Strongly Supported")
            self.assertEqual(theories["theory_b"].status, "Contradicted")
            self.assertEqual(theories["theory_c"].status, "Contradicted")
            self.assertTrue(evidence_mgr.select_theory("theory_a"))

            # Verify Journal renders all 5 tabs without error
            screen = pygame.display.get_surface()
            journal = JournalView(evidence_mgr)
            for tab in (TAB_EVIDENCE, TAB_CONNECTIONS, TAB_QUESTIONS, TAB_THEORIES, TAB_DEDUCTION):
                journal.current_tab = tab
                journal.render(screen)

            # Verify Final Deduction (wrong vs correct)
            self.assertFalse(evidence_mgr.submit_final_deduction([0, 0, 0]))
            lesser = create_lesser_ending_sequence()
            self.assertFalse(lesser.is_finished)

            self.assertTrue(evidence_mgr.submit_final_deduction([1, 0, 2]))
            self.assertTrue(evidence_mgr.deduction_correct)

            escape_result = room.check_door_transitions(escape_door["trigger_rect"])
            self.assertTrue(escape_result.get("escape"))

            # 6. Ending sequence
            ending = create_ending_sequence()
            for _ in range(10):
                if ending.is_finished:
                    break
                ending.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
                ending.update(1.0)
            self.assertTrue(ending.is_finished)


if __name__ == "__main__":
    unittest.main()
