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
class CaseTheory:
    id: str
    title: str
    summary: str
    status: str = "Plausible"
    note: str = "Initial hypothesis based on the crime scene."


@dataclass
class DeductionQuestion:
    id: str
    prompt: str
    options: list[str]
    correct_index: int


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
        self.theories: list[CaseTheory] = []
        self.selected_theory_id: str | None = None
        self.deduction_questions: list[DeductionQuestion] = []
        self.deduction_answers: list[int | None] = [None, None, None]
        self.deduction_submitted: bool = False
        self.deduction_correct: bool = False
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
        """Initializes all 10 primary evidence items, leads, connections, theories, and final deduction."""
        # Room 1 — Commissioner's Office (4 items)
        self.register_evidence(
            EvidenceItem(
                id="commissioner_notes",
                name="Commissioner's Investigation Notes",
                room_id="crime_scene",
                room_name="Commissioner's Office",
                short_desc="Handwritten notes tracking closed cases with missing exhibits and repeated transfer irregularities.",
                full_text=(
                    "COMMISSIONER'S PRIVATE NOTES:\n"
                    "Three felony investigations closed prematurely this quarter. Each file is missing\n"
                    "key physical exhibits, and the transfer slips share identical review codes.\n"
                    "Handwritten margin entry:\n"
                    "'Same authorization chain. Different cases. This is not an administrative mistake.'"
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
                short_desc="Internal custody register listing exhibits removed under incomplete or unsigned transfer slips.",
                full_text=(
                    "PRECINCT 13 — INTERNAL EVIDENCE REGISTER:\n"
                    "Case #412, #439, #458, #471: Primary exhibits logged as 'Transferred for Review'.\n"
                    "Corresponding chain-of-custody receipts are incomplete or unsigned.\n"
                    "Several removals reference transfer approvals issued by senior administration."
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="commissioner_appointment_record",
                name="Commissioner's Personal Appointment Record",
                room_id="crime_scene",
                room_name="Commissioner's Office",
                short_desc="Personal diary recording a private late-night meeting with Deputy Commissioner Adrian Voss.",
                full_text=(
                    "PERSONAL APPOINTMENT DIARY — TONIGHT:\n"
                    "22:24 — Private meeting: Deputy Commissioner Adrian Voss (Office).\n"
                    "Handwritten reminder beneath the entry:\n"
                    "'Ask Voss about the original transfer sheets. Do not accept another copy.'"
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="crime_scene_observations",
                name="Crime-scene Observations",
                room_id="crime_scene",
                room_name="Commissioner's Office",
                short_desc="Detective's inspection of the office: no forced entry, two drinking glasses, disturbed desk.",
                full_text=(
                    "DETECTIVE'S SCENE OBSERVATIONS (11:47 PM):\n"
                    "- No obvious signs of forced entry on the door or courtyard window.\n"
                    "- Two drinking glasses were left on the side of the desk.\n"
                    "- Furniture near the desk is disturbed from a brief struggle.\n"
                    "- A document on the blotter has been torn, leaving only part of its contents.\n"
                    "Assessment: The Commissioner was meeting someone he allowed into the office."
                ),
                importance="primary",
            )
        )

        # Room 2 — Records Room (2 items)
        self.register_evidence(
            EvidenceItem(
                id="altered_police_reports",
                name="Altered Police Reports",
                room_id="records_room",
                room_name="Records Room",
                short_desc="Case reports from unrelated investigations with amended entries removing key exhibits.",
                full_text=(
                    "PRECINCT 13 CASE REPORTS — AMENDED COPIES:\n"
                    "Original and amended entries show key physical exhibits were struck from the record.\n"
                    "All three unrelated cases share the same internal authorization reference (#AD-19).\n"
                    "A handwritten note clipped to the margin reads:\n"
                    "'Revised as per administrative instruction.'"
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="records_movement_log",
                name="Records Movement and Access Log",
                room_id="records_room",
                room_name="Records Room",
                short_desc="After-hours file transfer log and keycard access record contradicting Voss's departure log.",
                full_text=(
                    "RESTRICTED FILE MOVEMENT & ACCESS LOG:\n"
                    "- Case bundles #412, #439, #458 repeatedly moved between 23:00 and 02:00.\n"
                    "- Transfers authorized using senior-level administrative credentials.\n"
                    "- Keycard #002 (A. Voss): Entered Commissioner's Office 22:24 | Exited 22:46.\n"
                    "Note: Official precinct sign-out sheet lists Voss departing the building at 20:15."
                ),
                importance="primary",
            )
        )

        # Room 3 — Recording Room (1 item)
        self.register_evidence(
            EvidenceItem(
                id="corrupt_officers_recording",
                name="Corrupt Officers' Recording",
                room_id="recording_room",
                room_name="Recording Room",
                short_desc="Recorded exchange between two officers searching the precinct for the Commissioner's copies.",
                full_text=(
                    "AUDIO TRANSCRIPT [REEL #13-B — 22:53]:\n"
                    "OFFICER 1: 'Did you find the original register?'\n"
                    "OFFICER 2: 'No. He kept copies somewhere.'\n"
                    "OFFICER 1: 'The Deputy said we need everything before morning.'\n"
                    "OFFICER 2: 'What about the Commissioner?'\n"
                    "OFFICER 1: 'He's not going to be a problem anymore.'\n"
                    "OFFICER 2: 'You said that before.'"
                ),
                importance="primary",
            )
        )

        # Room 4 — Restricted Office (3 items)
        self.register_evidence(
            EvidenceItem(
                id="voss_authorization_doc",
                name="Voss's Authorization Document",
                room_id="restricted_office",
                room_name="Restricted Office",
                short_desc="Formal administrative directive signed by Adrian Voss authorizing exhibit transfers.",
                full_text=(
                    "ADMINISTRATIVE DIRECTIVE #AD-19 — INTERNAL REVIEW:\n"
                    "Authorized by: Adrian Voss, Deputy Commissioner.\n"
                    "Subject: Consolidation and transfer of exhibits from Cases #412, #439, #458, #471.\n"
                    "All listed physical exhibits are to be held under Restricted Administrative Custody\n"
                    "pending departmental audit. Standard precinct disclosure is suspended."
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="cleared_safe_inventory",
                name="Cleared Safe Inventory",
                room_id="restricted_office",
                room_name="Restricted Office",
                short_desc="Inventory sheet listing original transfer records removed from Voss's safe tonight.",
                full_text=(
                    "SAFE INVENTORY LOG — RESTRICTED OFFICE:\n"
                    "Contents: Original Transfer Receipts (#412-#471), Administrative Correspondence.\n"
                    "Status: Items marked 'REMOVED' — dated tonight.\n"
                    "Handwritten note at bottom of sheet:\n"
                    "'Original records to be destroyed after review.'"
                ),
                importance="primary",
            )
        )

        self.register_evidence(
            EvidenceItem(
                id="private_correspondence",
                name="Private Correspondence",
                room_id="restricted_office",
                room_name="Restricted Office",
                short_desc="Retained correspondence between the Commissioner and Voss over mismatched transfer records.",
                full_text=(
                    "RETAINED CORRESPONDENCE:\n"
                    "FROM COMMISSIONER: 'Original transfer sheets do not match the official register.\n"
                    "Explain why these exhibits were removed.'\n"
                    "REPLY (A. VOSS): 'These matters fall under my administrative authority. Further inquiries\n"
                    "should be directed through the proper departmental channels. I expect this matter to remain internal.'\n"
                    "COMMISSIONER HANDWRITTEN NOTE: 'He knows I have the originals.'"
                ),
                importance="primary",
            )
        )

        # Active Leads / Questions
        self.questions = [
            InvestigationQuestion(
                id="q_corruption_inquiry",
                question="What was the Commissioner investigating before his death?",
                lead="Examine the Commissioner's Office for his private notes, register, and scene clues.",
                required_evidence=["commissioner_notes", "missing_evidence_register"],
            ),
            InvestigationQuestion(
                id="q_altered_evidence",
                question="Who authorized the removal and alteration of police evidence?",
                lead="Check the Records Room ledgers, access logs, and Restricted Office directives.",
                required_evidence=["altered_police_reports", "records_movement_log", "voss_authorization_doc"],
            ),
            InvestigationQuestion(
                id="q_final_meeting",
                question="What happened during the Commissioner's final meeting?",
                lead="Cross-reference the appointment diary, scene observations, access log, and recordings.",
                required_evidence=[
                    "commissioner_appointment_record",
                    "crime_scene_observations",
                    "records_movement_log",
                    "corrupt_officers_recording",
                    "private_correspondence",
                ],
            ),
            InvestigationQuestion(
                id="q_coverup_trail",
                question="What happened to the original transfer records?",
                lead="Inspect Voss's safe and office records in the Restricted Office.",
                required_evidence=["cleared_safe_inventory", "voss_authorization_doc"],
            ),
        ]

        # Three Conclusions / Clue Connections (§8)
        self.connections = [
            EvidenceConnection(
                id="conn_investigation_corruption",
                title="Conclusion 1: Investigating Corruption",
                evidence_ids=["commissioner_notes", "missing_evidence_register", "altered_police_reports"],
                deduction=(
                    "The Commissioner uncovered a deliberate pattern of evidence removal and altered "
                    "police reports inside his own department."
                ),
            ),
            EvidenceConnection(
                id="conn_voss_operation",
                title="Conclusion 2: Voss Controlled the Operation",
                evidence_ids=[
                    "records_movement_log",
                    "corrupt_officers_recording",
                    "voss_authorization_doc",
                    "cleared_safe_inventory",
                ],
                deduction=(
                    "Adrian Voss held direct administrative authority over the transfers, cleared his safe "
                    "of the original records, and directed officers to recover remaining copies."
                ),
            ),
            EvidenceConnection(
                id="conn_voss_murder",
                title="Conclusion 3: Voss Murdered the Commissioner",
                evidence_ids=[
                    "commissioner_appointment_record",
                    "crime_scene_observations",
                    "records_movement_log",
                    "private_correspondence",
                    "corrupt_officers_recording",
                ],
                deduction=(
                    "Voss met the Commissioner privately at 10:24 PM, falsified his departure log, had motive "
                    "to stop exposure of the originals, and sent officers to clean up afterward."
                ),
            ),
        ]

        # Competing Theories (§9)
        self.theories = [
            CaseTheory(
                id="theory_a",
                title="Theory A — Departmental Cover-up",
                summary="Someone inside the department murdered the Commissioner to prevent him from exposing corruption.",
            ),
            CaseTheory(
                id="theory_b",
                title="Theory B — Personal Conflict",
                summary="The Commissioner had a private disagreement with someone, and the murder was unrelated to missing evidence.",
            ),
            CaseTheory(
                id="theory_c",
                title="Theory C — Outside Operation",
                summary="Someone connected to the criminal operation discovered the Commissioner's investigation and intervened.",
            ),
        ]
        self._update_theory_statuses()

        # Final Deduction (§10)
        self.deduction_questions = [
            DeductionQuestion(
                id="dq_controller",
                prompt="1. Who controlled the evidence-diversion operation?",
                options=[
                    "A night-shift Records Officer acting alone",
                    "Deputy Commissioner Adrian Voss",
                    "An outside criminal enforcer",
                ],
                correct_index=1,
            ),
            DeductionQuestion(
                id="dq_motive",
                prompt="2. Why was the Commissioner murdered?",
                options=[
                    "To prevent him from exposing the evidence-diversion operation",
                    "Because of an unrelated personal financial dispute",
                    "During a random break-in for precinct cash",
                ],
                correct_index=0,
            ),
            DeductionQuestion(
                id="dq_opportunity",
                prompt="3. Who had the opportunity to murder him?",
                options=[
                    "An intruder who forced entry through the window",
                    "The Records Officer during the morning shift",
                    "Adrian Voss, during their private 10:24 PM meeting",
                ],
                correct_index=2,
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

        self._update_theory_statuses()

        # Passage access is earned by finding keys and solving door mechanisms,
        # rather than by recording evidence.

    def _update_theory_statuses(self):
        """Updates competing theory plausibility as evidence accumulates."""
        has_notes = self.is_recorded("commissioner_notes")
        has_register = self.is_recorded("missing_evidence_register")
        has_altered = self.is_recorded("altered_police_reports")
        has_access_log = self.is_recorded("records_movement_log")
        has_recording = self.is_recorded("corrupt_officers_recording")
        has_auth = self.is_recorded("voss_authorization_doc")
        has_correspondence = self.is_recorded("private_correspondence")

        admin_count = sum([has_notes, has_register, has_altered, has_access_log])

        for theory in self.theories:
            if theory.id == "theory_a":
                if has_auth and has_access_log and (has_recording or has_correspondence):
                    theory.status = "Strongly Supported"
                    theory.note = "Internal authorizations, access logs, and recordings point directly to a departmental cover-up."
                elif admin_count >= 2 or has_recording:
                    theory.status = "Gaining Support"
                    theory.note = "Multiple records show coordinated evidence tampering from inside the precinct."
                else:
                    theory.status = "Plausible"
                    theory.note = "Initial hypothesis based on the crime scene."
            elif theory.id == "theory_b":
                if has_altered or has_auth or has_correspondence:
                    theory.status = "Contradicted"
                    theory.note = "Administrative records and correspondence show the conflict was over missing case exhibits."
                elif has_notes or has_register:
                    theory.status = "Weakening"
                    theory.note = "The Commissioner's notes indicate an official investigation rather than a private dispute."
                else:
                    theory.status = "Plausible"
                    theory.note = "Initial hypothesis based on the crime scene."
            elif theory.id == "theory_c":
                if has_access_log and has_auth:
                    theory.status = "Contradicted"
                    theory.note = "Internal keycard logs and Voss's signed directives prove the operation was run from inside."
                elif has_altered or has_recording:
                    theory.status = "Weakening"
                    theory.note = "Evidence tampering and officer recordings point to precinct personnel, not an outsider."
                else:
                    theory.status = "Plausible"
                    theory.note = "Initial hypothesis based on the crime scene."

    def select_theory(self, theory_id: str) -> bool:
        """Sets the player's currently focused competing theory."""
        if any(t.id == theory_id for t in self.theories):
            self.selected_theory_id = theory_id
            return True
        return False

    def get_theories(self) -> list[CaseTheory]:
        """Returns the three competing theories with up-to-date status."""
        return self.theories

    def submit_final_deduction(self, answers: list[int]) -> bool:
        """Evaluates the 3-question final deduction and records the outcome."""
        if len(answers) != len(self.deduction_questions):
            return False
        self.deduction_answers = list(answers)
        self.deduction_submitted = True
        self.deduction_correct = all(
            ans == q.correct_index for q, ans in zip(self.deduction_questions, answers)
        )
        return self.deduction_correct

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
            "selected_theory_id": self.selected_theory_id,
            "deduction_answers": self.deduction_answers,
            "deduction_submitted": self.deduction_submitted,
            "deduction_correct": self.deduction_correct,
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
        self.selected_theory_id = data.get("selected_theory_id")
        saved_answers = data.get("deduction_answers")
        if isinstance(saved_answers, list) and len(saved_answers) == len(self.deduction_questions):
            self.deduction_answers = saved_answers
        self.deduction_submitted = bool(data.get("deduction_submitted", False))
        self.deduction_correct = bool(data.get("deduction_correct", False))
        self._update_theory_statuses()
