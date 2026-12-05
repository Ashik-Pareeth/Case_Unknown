import pygame

from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT


def window_to_game_position(position: tuple[int, int]) -> tuple[int, int]:
    window_width, window_height = pygame.display.get_window_size()
    return (
        round(position[0] * SCREEN_WIDTH / window_width),
        round(position[1] * SCREEN_HEIGHT / window_height),
    )


def scale_mouse_event(event: pygame.event.Event) -> pygame.event.Event:
    if event.type not in (
        pygame.MOUSEBUTTONDOWN,
        pygame.MOUSEBUTTONUP,
        pygame.MOUSEMOTION,
    ):
        return event

    attributes = event.dict.copy()
    if "pos" in attributes:
        attributes["pos"] = window_to_game_position(attributes["pos"])
    if "rel" in attributes:
        window_width, window_height = pygame.display.get_window_size()
        attributes["rel"] = (
            round(attributes["rel"][0] * SCREEN_WIDTH / window_width),
            round(attributes["rel"][1] * SCREEN_HEIGHT / window_height),
        )
    return pygame.event.Event(event.type, attributes)
