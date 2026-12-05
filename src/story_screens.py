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
    """Creates the 2-scene opening cutscene for a new game."""
    scenes = [
        {
            "kicker": "OPENING — SCENE 1",
            "title": "The Phone Call",
            "lines": [
                ("Commissioner", '"I need you to come to the precinct. There\'s something I\'ve been investigating, and I think I\'ve finally found the connection."'),
                ("Detective", '"What is it? Can\'t you tell me over the phone?"'),
                ("Commissioner", '"No. I don\'t think this line is secure. There are people in this department I can\'t trust anymore."'),
                ("Detective", '"What happened?"'),
                ("Commissioner", '"Just get here. Come alone. I\'ll explain everything when you arrive."'),
                ("", "The call ends."),
                ("italic", "11:47 PM — Central Police Precinct"),
            ],
            "prompt": "Press [SPACE] or [ENTER] to continue",
        },
        {
            "kicker": "OPENING — SCENE 2",
            "title": "The Discovery",
            "lines": [
                ("", "The precinct is unusually quiet. The detective enters the Commissioner's office. The door is slightly open."),
                ("", "The Commissioner is lying motionless on the floor beside his desk. Papers are scattered around the room, and a chair has been knocked over."),
                ("", "The detective approaches and checks for a pulse."),
                ("Detective", '"No... God damn it."'),
                ("", "A short pause. Footsteps can be heard outside."),
                ("Unknown Officer", '"Check his office. He must have kept it somewhere."'),
                ("", "The detective turns towards the door."),
                ("italic", "Someone is still inside the precinct."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to begin investigation",
        },
    ]
    return StorySequenceScreen(scenes)


def create_ending_sequence() -> StorySequenceScreen:
    """Creates the short ending screen after escaping with the evidence."""
    scenes = [
        {
            "kicker": "CASE CLOSED — ESCAPE",
            "title": "Out of the Precinct",
            "lines": [
                ("", "The detective finally makes it out of the precinct with the evidence."),
                ("", "He now knows who killed the Commissioner and why."),
                ("italic", "But the documents reveal that the corruption may extend beyond the officers he encountered that night."),
            ],
            "prompt": "Press [SPACE] or [ENTER] to return to menu",
        },
    ]
    return StorySequenceScreen(scenes)
