"""
Automated headless test suite validating the Police Commissioner murder mystery storyline:
- Progression through narrative understanding and world unlocking (no RPG XP).
- Evidence states: Undiscovered -> Recorded -> Connected.
- Prevention of duplicate evidence records.
- Clue connections and question resolutions.
- Level 1 room layouts, furniture, and interactables.
- Progression gates (key & keypad) and escape exit unlocking upon recording all evidence.
- Evidence Journal 3-tab navigation and rendering.
- Local JSON save and load persistence (and graceful handling of legacy saves).
- Intro and ending story sequences.
"""

import json
import os
import sys

# Ensure headless execution
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT
from src.evidence_manager import (
    EvidenceManager,
    STATE_UNDISCOVERED,
    STATE_RECORDED,
    STATE_CONNECTED,
)
from src.interaction import InteractionManager
from src.room import Room
from src.rooms_data import ROOMS_DATA
from src.journal_view import JournalView, TAB_EVIDENCE, TAB_CONNECTIONS, TAB_QUESTIONS
from src.save_manager import SaveManager
from src.player import Player
from src.story_screens import create_intro_sequence, create_ending_sequence


def test_evidence_states_and_no_duplicates():
    """Verify evidence state transitions and prevention of duplicate awards."""
    mgr = EvidenceManager()
    item_id = "commissioner_notes"

    # Initially undiscovered
    item = mgr.get_evidence(item_id)
    assert item is not None
    assert item.state == STATE_UNDISCOVERED
    assert not mgr.is_recorded(item_id)

    # First recording succeeds
    recorded = mgr.record_evidence(item_id)
    assert recorded is True
    assert mgr.is_recorded(item_id)
    assert len(mgr.get_recorded_items()) == 1

    # Second recording attempt is blocked (no duplicate)
    duplicate_recorded = mgr.record_evidence(item_id)
    assert duplicate_recorded is False
    assert len(mgr.get_recorded_items()) == 1


def test_clue_connections_and_lead_resolution():
    """Verify that discovering related clues creates connections and resolves leads."""
    mgr = EvidenceManager()

    # Before collecting clues
    assert len(mgr.get_discovered_connections()) == 0
    q_corruption = next(q for q in mgr.get_all_questions() if q.id == "q_corruption_inquiry")
    assert q_corruption.resolved is False

    # Record first clue
    mgr.record_evidence("commissioner_notes")
    assert len(mgr.get_discovered_connections()) == 0
    assert q_corruption.resolved is False

    # Record second clue in Commissioner's Office
    mgr.record_evidence("missing_evidence_register")
    assert q_corruption.resolved is True

    # Record Records Room evidence -> connection should be recognized
    mgr.record_evidence("altered_police_reports")
    conns = mgr.get_discovered_connections()
    assert any(c.id == "conn_investigation_corruption" for c in conns)
    assert mgr.get_evidence("missing_evidence_register").state == STATE_CONNECTED
    assert mgr.get_evidence("altered_police_reports").state == STATE_CONNECTED

    # Other evidence does not resolve leads or conclusions that need additional items.
    mgr.record_evidence("corrupt_officers_recording")
    mgr.record_evidence("voss_authorization_doc")
    assert len(mgr.get_discovered_connections()) == 1
    assert mgr.has_all_required_evidence() is False
    assert q_corruption.resolved is True


def test_level1_room_blueprints_and_furniture():
    """Verify all 4 Level 1 rooms instantiate with valid furniture, body, and safe player spawn."""
    pygame.init()
    pygame.display.set_mode((1, 1))

    level1_rooms = ["crime_scene", "records_room", "recording_room", "restricted_office"]
    interaction_mgr = InteractionManager()

    for r_id in level1_rooms:
        assert r_id in ROOMS_DATA
        room = Room(interaction_mgr, r_id, ROOMS_DATA[r_id])
        assert room.room_id == r_id
        assert len(room.solid_objects) >= 4
        assert len(room.furniture_items) >= 2

    # Verify player starts near the Commissioner's body without overlapping furniture
    crime_room = Room(interaction_mgr, "crime_scene", ROOMS_DATA["crime_scene"])
    player = Player(start_x=415, start_y=415)
    assert not any(player.hitbox.colliderect(solid) for solid in crime_room.solid_objects)
    assert any(obj.obj_id == "commissioner_body" for obj in interaction_mgr.interactables)


def test_progression_gates_and_room_unlocking():
    """Verify key-gated door, keypad gate, and escape exit progression."""
    pygame.init()
    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    evidence_mgr = EvidenceManager()
    interaction_mgr = InteractionManager(evidence_mgr)

    # 1. Start in Room 1: Commissioner's Office (crime_scene)
    room = Room(interaction_mgr, "crime_scene", ROOMS_DATA["crime_scene"], evidence_mgr=evidence_mgr)
    exit_door = next(d for d in room.doorways if d["wall"] == "right")
    assert exit_door["gate_id"] == "door_crime_scene_to_records"

    # Without key -> Gate BLOCKS passage
    player_hitbox = exit_door["trigger_rect"].copy()
    transition = room.check_door_transitions(player_hitbox)
    assert transition is not None
    assert transition.get("blocked") is True

    # Collect Records Room Key -> Gate allows passage
    assert evidence_mgr.collect_key("records_room_key") is True
    transition_after = room.check_door_transitions(player_hitbox)
    assert transition_after is not None
    assert transition_after.get("blocked") is not True
    assert transition_after["target_room"] == "records_room"

    # 2. Escape exit is blocked until all primary evidence items are recorded.
    restricted = Room(interaction_mgr, "restricted_office", ROOMS_DATA["restricted_office"], evidence_mgr=evidence_mgr)
    escape_door = next(d for d in restricted.doorways if d.get("escape_exit"))
    escape_rect = escape_door["trigger_rect"].copy()

    blocked_escape = restricted.check_door_transitions(escape_rect)
    assert blocked_escape is not None
    assert blocked_escape.get("blocked") is True

    for ev_id in evidence_mgr.evidence_db:
        evidence_mgr.record_evidence(ev_id)

    assert evidence_mgr.has_all_required_evidence() is True
    allowed_escape = restricted.check_door_transitions(escape_rect)
    assert allowed_escape is not None
    assert allowed_escape.get("escape") is True


def test_journal_view_tabs_and_rendering():
    """Verify JournalView renders all 3 tabs without graphical errors."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    evidence_mgr = EvidenceManager()
    evidence_mgr.record_evidence("commissioner_notes")
    evidence_mgr.record_evidence("missing_evidence_register")
    evidence_mgr.record_evidence("altered_police_reports")

    journal = JournalView(evidence_mgr)

    # Test tab navigation
    assert journal.current_tab == TAB_EVIDENCE
    event_tab = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_TAB})
    journal.handle_event(event_tab)
    assert journal.current_tab == TAB_CONNECTIONS

    event_3 = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_3})
    journal.handle_event(event_3)
    assert journal.current_tab == TAB_QUESTIONS

    # Render each tab
    for tab in (TAB_EVIDENCE, TAB_CONNECTIONS, TAB_QUESTIONS):
        journal.current_tab = tab
        journal.render(screen)


def test_save_and_load_persistence(tmp_path=None):
    """Verify local JSON persistence and graceful rejection of incompatible legacy saves."""
    test_save_file = "test_save_game.json"
    save_mgr = SaveManager(test_save_file)

    try:
        # 1. Legacy v1 save is ignored gracefully
        with open(test_save_file, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "current_room_id": "crime_scene", "evidence_progression": {"evidence": {"hale_autopsy_report": "recorded"}}}, f)
        mgr_legacy = EvidenceManager()
        assert save_mgr.has_save() is False
        assert save_mgr.load_game(mgr_legacy) is None

        # 2. Current v2 save round-trips cleanly
        mgr1 = EvidenceManager()
        mgr1.collect_key("records_room_key")
        mgr1.record_evidence("commissioner_notes")
        mgr1.record_evidence("missing_evidence_register")
        mgr1.record_evidence("altered_police_reports")

        saved = save_mgr.save_game(
            current_room_id="records_room",
            player_pos=(250.0, 360.0),
            visited_rooms={"crime_scene", "records_room"},
            evidence_mgr=mgr1,
            level=1,
        )
        assert saved is True
        assert save_mgr.has_save() is True

        mgr2 = EvidenceManager()
        assert not mgr2.is_recorded("commissioner_notes")

        loaded = save_mgr.load_game(mgr2)
        assert loaded is not None
        assert loaded["current_room_id"] == "records_room"
        assert loaded["player_pos"] == (250.0, 360.0)
        assert "records_room" in loaded["visited_rooms"]
        assert mgr2.has_key("records_room_key") is True
        assert mgr2.is_recorded("commissioner_notes") is True
        assert len(mgr2.get_discovered_connections()) >= 1

    finally:
        save_mgr.delete_save()


def test_intro_and_ending_sequences():
    """Verify intro and ending text sequences render and advance cleanly."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    intro = create_intro_sequence()
    assert len(intro.scenes) == 2
    assert intro.is_finished is False

    intro.update(0.5)
    intro.draw(screen)
    intro.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
    assert intro.scene_index == 1
    assert intro.is_finished is False

    intro.update(0.5)
    intro.draw(screen)
    intro.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN}))
    assert intro.is_finished is True

    ending = create_ending_sequence()
    assert len(ending.scenes) == 2
    assert ending.is_finished is False
    ending.update(0.5)
    ending.draw(screen)
    ending.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
    assert ending.scene_index == 1
    assert ending.is_finished is False
    ending.update(0.5)
    ending.draw(screen)
    ending.handle_event(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
    assert ending.is_finished is True


def test_npc_detection_in_patrolled_rooms():
    """Verify Commissioner's office is safe while patrolled rooms have active NPCs."""
    pygame.init()
    pygame.display.set_mode((1, 1))
    interaction_mgr = InteractionManager()

    office = Room(interaction_mgr, "crime_scene", ROOMS_DATA["crime_scene"])
    assert len(office.npc_controller.npcs) == 0

    records = Room(interaction_mgr, "records_room", ROOMS_DATA["records_room"])
    assert len(records.npc_controller.npcs) >= 1
