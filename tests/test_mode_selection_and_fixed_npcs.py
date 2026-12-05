"""
Tests for Difficulty Mode Selection UI, FixedPathNPC (Normal Mode), and mode persistence.
"""

import os
import sys
import tempfile
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.evidence_manager import EvidenceManager
from src.menu import MenuSystem
from src.npc import FixedPathNPC, NPC_FIXED_PATROL_PATHS, RoomNPCController
from src.rooms_data import ROOMS_DATA
from src.save_manager import SaveManager
from src.settings import ROOM_HEIGHT, ROOM_WIDTH, ROOM_X, ROOM_Y, SCREEN_HEIGHT, SCREEN_WIDTH, WALL_THICKNESS
from src.treasure import TreasureManager


class TestModeSelectionAndFixedNPCs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.font.init()
        cls.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        rect = pygame.Rect(ROOM_X, ROOM_Y, ROOM_WIDTH, ROOM_HEIGHT)
        cls.floor_rect = pygame.Rect(
            rect.left + WALL_THICKNESS,
            rect.top + 80,
            rect.width - 2 * WALL_THICKNESS,
            rect.height - 80 - WALL_THICKNESS,
        )

    def test_mode_selection_ui_flow(self):
        """Clicking Open Case File opens Mode Select, and choosing a mode returns NEW_GAME."""
        menu = MenuSystem(TreasureManager(), evidence_mgr=EvidenceManager())
        self.assertEqual(menu.current_screen, "MAIN")

        # Click "OPEN CASE FILE" (index 1)
        open_case_rect = menu.btn_rects[1]
        click_open = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"button": 1, "pos": open_case_rect.center}
        )
        action = menu.handle_event(click_open, has_active_game=False)
        self.assertIsNone(action)
        self.assertEqual(menu.current_screen, "MODE_SELECT")

        # Render mode selection screen cleanly
        menu.draw(self.screen, has_active_game=False)

        # ESC returns to MAIN
        esc_ev = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE})
        self.assertIsNone(menu.handle_event(esc_ev, has_active_game=False))
        self.assertEqual(menu.current_screen, "MAIN")

        # Re-open MODE_SELECT and click Normal Mode (card 0)
        menu.handle_event(click_open, has_active_game=False)
        self.assertEqual(menu.current_screen, "MODE_SELECT")
        click_normal = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, {"button": 1, "pos": menu.mode_card_rects[0].center}
        )
        action = menu.handle_event(click_normal, has_active_game=False)
        self.assertEqual(action, "NEW_GAME")
        self.assertEqual(menu.selected_mode, "normal")
        self.assertEqual(menu.current_screen, "MAIN")

        # Re-open MODE_SELECT and select Hard Mode via keyboard
        menu.handle_event(click_open, has_active_game=False)
        menu.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}), has_active_game=False)
        action = menu.handle_event(
            pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN}),
            has_active_game=False,
        )
        self.assertEqual(action, "NEW_GAME")
        self.assertEqual(menu.selected_mode, "hard")

    def test_fixed_path_npcs_normal_mode(self):
        """Normal mode spawns FixedPathNPCs on collision-free, deterministic loops."""
        for room_id in ("records_room", "recording_room", "restricted_office"):
            solids = [
                pygame.Rect(f["hitbox"])
                for f in ROOMS_DATA[room_id].get("furniture", [])
                if "hitbox" in f
            ]
            ctrl_a = RoomNPCController(room_id, self.floor_rect, solids, game_mode="normal")
            ctrl_b = RoomNPCController(room_id, self.floor_rect, solids, game_mode="normal")

            self.assertEqual(len(ctrl_a.npcs), len(NPC_FIXED_PATROL_PATHS[room_id]))
            for npc in ctrl_a.npcs:
                self.assertIsInstance(npc, FixedPathNPC)
                for pt in npc.path:
                    self.assertTrue(self.floor_rect.collidepoint(pt))

            # Deterministic simulation: both controllers stay identical and never pause
            for _ in range(300):
                ctrl_a.update(0.05, self.floor_rect, solids)
                ctrl_b.update(0.05, self.floor_rect, solids)
                for a, b in zip(ctrl_a.npcs, ctrl_b.npcs):
                    self.assertEqual(a.state, "walk")
                    self.assertEqual((round(a.pos.x, 3), round(a.pos.y, 3)), (round(b.pos.x, 3), round(b.pos.y, 3)))
                    self.assertEqual(a.direction, b.direction)
                    self.assertFalse(any(a.hitbox.colliderect(s) for s in solids))

    def test_save_manager_persists_game_mode(self):
        """SaveManager saves and restores game_mode."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            save_mgr = SaveManager(os.path.join(tmp_dir, "save_game.json"))
            ev_mgr = EvidenceManager()
            self.assertTrue(
                save_mgr.save_game(
                    "records_room",
                    (200.0, 350.0),
                    {"crime_scene", "records_room"},
                    ev_mgr,
                    game_mode="normal",
                )
            )
            loaded = save_mgr.load_game(EvidenceManager())
            self.assertIsNotNone(loaded)
            self.assertEqual(loaded["game_mode"], "normal")


if __name__ == "__main__":
    unittest.main()
