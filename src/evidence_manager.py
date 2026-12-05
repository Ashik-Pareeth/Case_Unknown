"""
Evidence & Narrative Progression Engine for Case Unknown.

Strictly adheres to directives.txt:
- No conventional XP, levels, or rank points.
- Tracks evidence across states: Undiscovered -> Discovered -> Recorded -> Connected.
- Manages investigative Questions, Clue Connections, and Progression Gates.
- Provides subtle, non-intrusive atmospheric HUD notifications on journal updates.
"""

from __future__ import annotations
from dataclasses import dataclass, field
import pygame
from src.audio_manager import play_sound
from src.settings import (
    SCREEN_WIDTH,
    UI_PANEL_BG,
    UI_PANEL_BORDER,
    UI_TEXT_TITLE,
    UI_TEXT_BODY,
    UI_TEXT_MUTED,
    UI_ACCENT_GOLD,
    UI_SUCCESS_GREEN,
)

# Evidence States (§2.2)
STATE_UNDISCOVERED = "undiscovered"
STATE_DISCOVERED = "discovered"
STATE_RECORDED = "recorded"
STATE_CONNECTED = "connected"

# Object Classifications (§5.2)
TYPE_ENVIRONMENTAL = "environmental"
TYPE_EXAMINABLE = "examinable"
TYPE_EVIDENCE = "evidence"


@dataclass
class EvidenceItem:
    id: str
    name: str
    room_id: str
    room_name: str
    short_desc: str
    full_text: str
    importance: str = "primary"  # "primary", "secondary", "context"
    state: str = STATE_UNDISCOVERED
    connected_to: list[str] = field(default_factory=list)


@dataclass
class InvestigationQuestion:
    id: str
    question: str
    lead: str
    resolved: bool = False
    required_evidence: list[str] = field(default_factory=list)


@dataclass
class EvidenceConnection:
    id: str
    title: str
    evidence_ids: list[str]
    deduction: str
    discovered: bool = False


@dataclass
class JournalToast:
    title: str
    subtitle: str
    timer: float = 3.6
    max_duration: float = 3.6
    elapsed: float = 0.0


class EvidenceManager:
    """Core evidence tracking and narrative progression manager."""

    def __init__(self):
        self.evidence_db: dict[str, EvidenceItem] = {}
        self.questions: list[InvestigationQuestion] = []
        self.connections: list[EvidenceConnection] = []
        self.unlocked_gates: set[str] = set()
        self.found_keys: set[str] = set()

        # Toast notification system
        self.active_toast: JournalToast | None = None
        self.toast_queue: list[JournalToast] = []

        # Fonts
        pygame.font.init()
        self.font_title = pygame.font.SysFont("trebuchetms", 14, bold=True)
        self.font_sub = pygame.font.SysFont("trebuchetms", 12)

        self._init_level1_narrative()

    def _init_level1_narrative(self):
        """Initializes default Level 1 investigative items and questions."""
        # Level 1 — Room 1 (Commissioner's Office)
        self.register_evidence(
            EvidenceItem(
                id="commissioner_notes",
                name="Commissioner's Investigation Notes",
                room_id="crime_scene",
                room_name="Commissioner's Office",
                short_desc="Handwritten notes detailing suspected corruption inside the precinct.",
                full_text=(
                    "COMMISSIONER'S PRIVATE NOTES:\n"
                    "Several active criminal investigations have been quietly stalled or buried.\n"
                    "Case files are being altered to shield an outside criminal operation.\n"
                    "I cannot trust the chain of command — I need to secure the proof before\n"
                    "anyone inside the department realizes how much I know."
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="missing_evidence_register",
                name="Missing Evidence Register",
                room_id="crime_scene",
                room_name="Commissioner's Office",
                short_desc="Internal audit log flagging multiple physical evidence items removed from custody.",
                full_text=(
                    "EVIDENCE CUSTODY AUDIT:\n"
                    "Four felony case folders show missing exhibits and unsigned release slips.\n"
                    "All removals were routed through the Precinct Records Room after hours.\n"
                    "Note in the Commissioner's margin: 'Check the Records Room ledgers tonight.'"
                ),
                importance="primary",
            )
        )

        # Level 1 — Room 2 (Records Room)
        self.register_evidence(
            EvidenceItem(
                id="altered_police_reports",
                name="Altered Police Reports",
                room_id="records_room",
                room_name="Records Room",
                short_desc="Official case reports with witness names and charges altered by the Records Officer.",
                full_text=(
                    "PRECINCT RECORDS LOG — ALTERED FILES:\n"
                    "Three investigation reports have been rewritten to drop key suspect links.\n"
                    "Transfer initials on the correction slips belong to the night-shift Records Officer.\n"
                    "A scribbled note tucked inside reads: 'Done per Deputy Commissioner's order.'"
                ),
                importance="primary",
            )
        )

        # Level 1 — Room 3 (Recording Room)
        self.register_evidence(
            EvidenceItem(
                id="corrupt_officers_recording",
                name="Corrupt Officers' Recording",
                room_id="recording_room",
                room_name="Recording Room",
                short_desc="Recorded conversation between corrupt officers implicating Adrian Voss.",
                full_text=(
                    "AUDIO TRANSCRIPT [RECORDED EVIDENCE]:\n"
                    "OFFICER 1: 'The Commissioner knows about the altered files. He's taking it public.'\n"
                    "OFFICER 2: 'Voss already handled him in his office. Just find the remaining copies.'\n"
                    "OFFICER 1: 'Check every room. If those documents leave this precinct, we're all finished.'"
                ),
                importance="primary",
            )
        )

        # Level 1 — Room 4 (Restricted Office)
        self.register_evidence(
            EvidenceItem(
                id="voss_authorization_doc",
                name="Voss's Authorization Document",
                room_id="restricted_office",
                room_name="Restricted Office",
                short_desc="Signed directive from Deputy Commissioner Adrian Voss ordering the evidence cover-up.",
                full_text=(
                    "INTERNAL AUTHORIZATION — DEPUTY COMMISSIONER:\n"
                    "Issued by: Adrian Voss, Deputy Commissioner.\n"
                    "Directive: Suppress all case exhibits linked to the dockside operation and\n"
                    "reassign the investigating detectives immediately.\n"
                    "Handwritten postscript: 'Ensure the Commissioner's private notes are recovered tonight.'"
                ),
                importance="primary",
            )
        )

        # Questions (§6)
        self.questions = [
            InvestigationQuestion(
                id="q_corruption_inquiry",
                question="Why was the Commissioner investigating his own department?",
                lead="Examine the Commissioner's desk and filing cabinet in his office.",
                required_evidence=["commissioner_notes", "missing_evidence_register"],
            ),
            InvestigationQuestion(
                id="q_altered_evidence",
                question="Who was responsible for removing and altering police evidence?",
                lead="Check the custody logs and altered files in the Records Room.",
                required_evidence=["missing_evidence_register", "altered_police_reports"],
            ),
            InvestigationQuestion(
                id="q_voss_murder",
                question="What connects Adrian Voss to the Commissioner's murder?",
                lead="Search the Recording Room and Voss's Restricted Office.",
                required_evidence=["corrupt_officers_recording", "voss_authorization_doc"],
            ),
        ]

        # Connections (§6)
        self.connections = [
            EvidenceConnection(
                id="conn_records_manipulation",
                title="Deliberate Records Manipulation",
                evidence_ids=["missing_evidence_register", "altered_police_reports"],
                deduction="The missing evidence register and altered reports prove the Records Officer helped cover up the corruption.",
            ),
            EvidenceConnection(
                id="conn_voss_involvement",
                title="Deputy Commissioner's Involvement",
                evidence_ids=["corrupt_officers_recording", "voss_authorization_doc"],
                deduction="The officers' recording and Voss's signed authorization directly link Deputy Commissioner Adrian Voss to the cover-up.",
            ),
            EvidenceConnection(
                id="conn_motive_for_murder",
                title="Motive for the Murder",
                evidence_ids=["commissioner_notes", "corrupt_officers_recording"],
                deduction="The Commissioner's notes and the recording confirm Adrian Voss killed him to stop the corruption from being exposed.",
            ),
        ]

    def register_evidence(self, item: EvidenceItem):
        """Adds or updates an evidence item in the registry."""
        self.evidence_db[item.id] = item

    def get_evidence(self, item_id: str) -> EvidenceItem | None:
        return self.evidence_db.get(item_id)

    def is_recorded(self, item_id: str) -> bool:
        item = self.evidence_db.get(item_id)
        return item is not None and item.state in (STATE_RECORDED, STATE_CONNECTED)

    def record_evidence(self, item_id: str) -> bool:
        """
        Marks an item as RECORDED in the journal (§2.2).
        Guarantees no duplicate reward or entry.
        Returns True if newly recorded, False if already recorded.
        """
        item = self.evidence_db.get(item_id)
        if not item:
            return False

        if item.state in (STATE_RECORDED, STATE_CONNECTED):
            return False  # Already recorded, prevent duplicates (§9)

        item.state = STATE_RECORDED
        self._queue_toast(
            title="EVIDENCE RECORDED",
            subtitle=item.name,
        )

        # Check for connections & question progression
        self._evaluate_progress()
        return True

    def _evaluate_progress(self):
        """Checks connections and progression gates after evidence updates."""
        # Check connections
        for conn in self.connections:
            if not conn.discovered:
                all_recorded = all(self.is_recorded(e_id) for e_id in conn.evidence_ids)
                if all_recorded:
                    conn.discovered = True
                    for e_id in conn.evidence_ids:
                        if self.evidence_db[e_id].state == STATE_RECORDED:
                            self.evidence_db[e_id].state = STATE_CONNECTED
                    self._queue_toast(
                        title="NEW CLUE CONNECTION",
                        subtitle=conn.title,
                    )

        # Check questions resolution
        for q in self.questions:
            if not q.resolved and q.required_evidence:
                if all(self.is_recorded(e_id) for e_id in q.required_evidence):
                    q.resolved = True

        # Passage access is earned by finding keys and solving door mechanisms,
        # rather than by recording evidence.

    def is_gate_unlocked(self, gate_id: str) -> bool:
        """Returns True if the world progression gate is open."""
        return gate_id in self.unlocked_gates

    def collect_key(self, key_id: str) -> bool:
        """Record a discovered key and return whether it was newly found."""
        if key_id in self.found_keys:
            return False
        self.found_keys.add(key_id)
        return True

    def has_key(self, key_id: str) -> bool:
        return key_id in self.found_keys

    def has_all_required_evidence(self) -> bool:
        """Returns True once all primary case evidence items have been recorded."""
        if not self.evidence_db:
            return False
        return all(self.is_recorded(item_id) for item_id in self.evidence_db)

    def get_recorded_items(self) -> list[EvidenceItem]:
        """Returns all evidence items that have been added to the journal."""
        return [
            item for item in self.evidence_db.values()
            if item.state in (STATE_RECORDED, STATE_CONNECTED)
        ]

    def get_discovered_connections(self) -> list[EvidenceConnection]:
        """Returns all resolved evidence connections."""
        return [conn for conn in self.connections if conn.discovered]

    def get_all_questions(self) -> list[InvestigationQuestion]:
        """Returns investigative leads."""
        return self.questions

    def _queue_toast(self, title: str, subtitle: str, duration: float = 3.6):
        play_sound("ui_toast")
        toast = JournalToast(title=title, subtitle=subtitle, timer=duration, max_duration=duration)
        if self.active_toast is None:
            self.active_toast = toast
        else:
            self.toast_queue.append(toast)

    def show_or_extend_toast(self, title: str, subtitle: str, duration: float = 1.2):
        """Show a toast now, or extend its current/queued lifetime without stacking it."""
        if self.active_toast and self.active_toast.title == title:
            self.active_toast.subtitle = subtitle
            self.active_toast.max_duration = duration
            self.active_toast.timer = duration
            self.toast_queue = [toast for toast in self.toast_queue if toast.title != title]
            return

        matching_queued = next((toast for toast in self.toast_queue if toast.title == title), None)
        if matching_queued:
            matching_queued.subtitle = subtitle
            matching_queued.max_duration = duration
            matching_queued.timer = duration
            kept_matching_toast = False
            deduplicated_queue = []
            for toast in self.toast_queue:
                if toast.title == title:
                    if not kept_matching_toast:
                        deduplicated_queue.append(toast)
                        kept_matching_toast = True
                else:
                    deduplicated_queue.append(toast)
            self.toast_queue = deduplicated_queue
            return

        self._queue_toast(title, subtitle, duration)

    def update(self, dt: float):
        """Updates toast notification animations."""
        if self.active_toast:
            self.active_toast.elapsed += dt
            self.active_toast.timer -= dt
            if self.active_toast.timer <= 0:
                if self.toast_queue:
                    self.active_toast = self.toast_queue.pop(0)
                else:
                    self.active_toast = None

    def render_toast(self, surface: pygame.Surface):
        """Renders subtle, atmospheric journal notifications without XP bars."""
        if not self.active_toast:
            return

        toast = self.active_toast
        elapsed = toast.elapsed
        alpha = 255
        if elapsed < 0.35:
            alpha = int((elapsed / 0.35) * 255)
        elif toast.timer < 0.4:
            alpha = int((toast.timer / 0.4) * 255)
        alpha = max(0, min(255, alpha))

        w, h = 350, 58
        x = (SCREEN_WIDTH - w) // 2
        y = 18

        toast_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        # Background
        toast_surf.fill((*UI_PANEL_BG[:3], int(alpha * 0.94)))
        # Border
        pygame.draw.rect(toast_surf, (112, 112, 94, alpha), (0, 0, w, h), width=1, border_radius=5)
        pygame.draw.rect(toast_surf, (165, 137, 86, alpha), (0, 0, 3, h), border_top_left_radius=5, border_bottom_left_radius=5)
        pygame.draw.rect(toast_surf, (66, 75, 66, alpha), (13, 15, 24, 29), border_radius=2)
        pygame.draw.rect(toast_surf, (147, 157, 137, alpha), (13, 15, 24, 29), width=1, border_radius=2)
        pygame.draw.line(toast_surf, (147, 157, 137, alpha), (19, 22), (31, 22), 1)
        pygame.draw.line(toast_surf, (147, 157, 137, alpha), (19, 28), (31, 28), 1)
        pygame.draw.line(toast_surf, (147, 157, 137, alpha), (19, 34), (28, 34), 1)

        # Title
        title_surf = self.font_title.render(toast.title, True, (213, 194, 150))
        title_surf.set_alpha(alpha)
        toast_surf.blit(title_surf, (48, 8))

        # Subtitle
        sub_text = toast.subtitle
        if len(sub_text) > 46:
            sub_text = sub_text[:43] + "..."
        sub_surf = self.font_sub.render(sub_text, True, (184, 190, 179))
        sub_surf.set_alpha(alpha)
        sub_surf.blit(sub_surf, (48, 31))

        surface.blit(toast_surf, (x, y))

    def export_save_data(self) -> dict:
        """Returns JSON-serializable progression state (§9)."""
        return {
            "evidence": {
                item_id: item.state
                for item_id, item in self.evidence_db.items()
                if item.state != STATE_UNDISCOVERED
            },
            "unlocked_gates": list(self.unlocked_gates),
            "found_keys": list(self.found_keys),
            "connections": [c.id for c in self.connections if c.discovered],
        }

    def import_save_data(self, data: dict):
        """Restores state from save data."""
        evidence_dict = data.get("evidence", {})
        for item_id, state in evidence_dict.items():
            if item_id in self.evidence_db:
                self.evidence_db[item_id].state = state

        self.unlocked_gates = set(data.get("unlocked_gates", []))
        self.found_keys = set(data.get("found_keys", []))
        discovered_conns = set(data.get("connections", []))
        for c in self.connections:
            if c.id in discovered_conns:
                c.discovered = True
        for q in self.questions:
            if q.required_evidence and all(self.is_recorded(e_id) for e_id in q.required_evidence):
                q.resolved = True
