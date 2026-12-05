"""
Lightweight text-based intro and ending screens for Case Unknown.
"""

from __future__ import annotations
import pygame
from src.audio_manager import play_sound
from src.settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    UI_PANEL_BG,
    UI_PANEL_BORDER,
    UI_TEXT_TITLE,
    UI_TEXT_BODY,
    UI_TEXT_MUTED,
    UI_ACCENT_GOLD,
)


class StorySequenceScreen:
    """Simple dark-screen text sequence advanced by a key press or click."""

    FADE_DURATION = 0.35

    def __init__(self, scenes: list[dict]):
        self.scenes = scenes
        self.scene_index = 0
        self.fade_timer = 0.0
        self.is_finished = False

        pygame.font.init()
        self.font_kicker = pygame.font.SysFont("trebuchetms", 11, bold=True)
        self.font_title = pygame.font.SysFont("trebuchetms", 22, bold=True)
        self.font_speaker = pygame.font.SysFont("trebuchetms", 14, bold=True)
        self.font_body = pygame.font.SysFont("trebuchetms", 15)
        self.font_italic = pygame.font.SysFont("trebuchetms", 15, italic=True)
        self.font_prompt = pygame.font.SysFont("trebuchetms", 12, bold=True)

    @property
    def current_scene(self) -> dict:
        return self.scenes[self.scene_index]

    def update(self, delta_time: float):
        if self.fade_timer < self.FADE_DURATION:
            self.fade_timer = min(self.FADE_DURATION, self.fade_timer + delta_time)

    def advance(self):
        play_sound("ui_select")
        if self.scene_index + 1 < len(self.scenes):
            self.scene_index += 1
            self.fade_timer = 0.0
        else:
            self.is_finished = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.is_finished:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
                self.advance()
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.advance()
            return True
        return False

    def _wrap_text(self, text: str, font: pygame.font.Font, max_width: int) -> list[str]:
        lines: list[str] = []
        for paragraph in text.split("\n"):
            words = paragraph.split(" ")
            cur: list[str] = []
            for word in words:
                candidate = " ".join(cur + [word])
                if font.size(candidate)[0] <= max_width:
                    cur.append(word)
                else:
                    if cur:
                        lines.append(" ".join(cur))
                    cur = [word]
            if cur:
                lines.append(" ".join(cur))
        return lines

    def draw(self, surface: pygame.Surface):
        surface.fill((8, 10, 14))

        panel_w = 740
        panel_h = 460
        panel_x = (SCREEN_WIDTH - panel_w) // 2
        panel_y = (SCREEN_HEIGHT - panel_h) // 2

        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((*UI_PANEL_BG[:3], 240))
        pygame.draw.rect(panel, UI_PANEL_BORDER, (0, 0, panel_w, panel_h), 1, border_radius=6)
        pygame.draw.rect(panel, (56, 52, 42), (6, 6, panel_w - 12, panel_h - 12), 1, border_radius=4)

        scene = self.current_scene
        kicker_text = scene.get("kicker", "CASE UNKNOWN")
        kicker_surf = self.font_kicker.render(kicker_text, True, UI_ACCENT_GOLD)
        panel.blit(kicker_surf, (36, 26))

        title_surf = self.font_title.render(scene.get("title", ""), True, UI_TEXT_TITLE)
        panel.blit(title_surf, (36, 46))
        pygame.draw.line(panel, (84, 76, 58), (36, 82), (panel_w - 36, 82), 1)

        y = 100
        max_text_w = panel_w - 72
        for speaker, text in scene.get("lines", []):
            if speaker == "italic":
                y += 6
                for wrapped in self._wrap_text(text, self.font_italic, max_text_w):
                    surf = self.font_italic.render(wrapped, True, UI_ACCENT_GOLD)
                    panel.blit(surf, (36, y))
                    y += 22
            elif speaker:
                prefix = f"{speaker}: "
                prefix_surf = self.font_speaker.render(prefix, True, UI_ACCENT_GOLD)
                prefix_w = prefix_surf.get_width()
                wrapped_lines = self._wrap_text(text, self.font_body, max_text_w - prefix_w)
                panel.blit(prefix_surf, (36, y + 1))
                for idx, wrapped in enumerate(wrapped_lines):
                    x_pos = 36 + prefix_w if idx == 0 else 52
                    surf = self.font_body.render(wrapped, True, UI_TEXT_BODY)
                    panel.blit(surf, (x_pos, y))
                    y += 21
            else:
                for wrapped in self._wrap_text(text, self.font_body, max_text_w):
                    surf = self.font_body.render(wrapped, True, UI_TEXT_BODY)
                    panel.blit(surf, (36, y))
                    y += 21
            y += 9

        prompt_text = scene.get("prompt", "Press [SPACE] or [ENTER] to continue")
        prompt_surf = self.font_prompt.render(prompt_text, True, UI_TEXT_MUTED)
        panel.blit(prompt_surf, (panel_w - prompt_surf.get_width() - 36, panel_h - 36))

        alpha = int(255 * min(1.0, self.fade_timer / self.FADE_DURATION))
        panel.set_alpha(alpha)
        surface.blit(panel, (panel_x, panel_y))


def create_intro_sequence() -> StorySequenceScreen:
    """Creates the opening phone call and title card sequence (§5)."""
    scenes = [
        {
            "kicker": "OPENING — PHONE CALL",
            "title": "10:05 PM",
            "lines": [
                ("Commissioner", '"I need you at the precinct."'),
                ("Detective", '"At this hour? What\'s happened?"'),
                ("Commissioner", '"Something I should have noticed a long time ago. There are things happening inside this department that I can\'t explain over the phone."'),
                ("Detective", '"Have you informed anyone?"'),
                ("Commissioner", '"No. That\'s the problem. I don\'t know who I can trust anymore."'),
                ("Detective", '"I\'ll come."'),
                ("Commissioner", '"Come alone. And don\'t use the main entrance if you can avoid it."'),
                ("", "The call ends."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to continue",
        },
        {
            "kicker": "PRECINCT 13 — CASE FILE 001",
            "title": "CASE UNKNOWN",
            "lines": [
                ("italic", "11:47 PM"),
                ("", "You enter the Commissioner's Office alone."),
                ("", "The Commissioner lies motionless beside his desk. Papers are scattered across the floor, and officers are searching the precinct for what he left behind."),
                ("italic", "Reconstruct what happened through the records left behind."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to begin investigation",
        },
    ]
    return StorySequenceScreen(scenes)


def create_ending_sequence() -> StorySequenceScreen:
    """Creates the closing sequence after a correct final deduction (§11)."""
    scenes = [
        {
            "kicker": "FINAL JOURNAL ENTRY",
            "title": "The Silent Witness",
            "lines": [
                ("", "Deputy Commissioner Adrian Voss. The authorization records, access logs, correspondence, and the events surrounding the Commissioner's death point to the same conclusion."),
                ("", "The Commissioner was killed because he discovered what was happening inside his own department."),
                ("", "The officers involved were not acting independently. Someone with authority had organized the operation and made sure the evidence disappeared."),
                ("italic", "The investigation is no longer about missing files. It is about the people who made them disappear."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to continue",
        },
        {
            "kicker": "PRECINCT 13",
            "title": "CASE FILE 001 — CLOSED",
            "lines": [
                ("", "The detective exits the precinct with the collected evidence."),
                ("italic", "The evidence has been recovered."),
                ("italic", "The investigation has only begun."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to return to menu",
        },
    ]
    return StorySequenceScreen(scenes)


def create_lesser_ending_sequence() -> StorySequenceScreen:
    """Creates the lesser ending when the final accusation is incorrect (§10)."""
    scenes = [
        {
            "kicker": "PRECINCT 13 — INCONCLUSIVE REPORT",
            "title": "CASE FILE 001 — UNRESOLVED",
            "lines": [
                ("", "You leave the precinct with the recovered documents, but your final report fails to connect the evidence-diversion scheme, the motive, and the murderer's opportunity."),
                ("", "Without an airtight case against the true architect inside the department, internal review stalls the inquiry."),
                ("italic", "The files are out of the building, but the person who ordered the cover-up remains in command."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to return to menu",
        },
    ]
    return StorySequenceScreen(scenes)
