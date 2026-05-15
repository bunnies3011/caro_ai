from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class Button:
    rect: object
    label: str
    action: Callable[[], None]
    enabled: bool = True

    def contains(self, pos: tuple[int, int]) -> bool:
        return bool(self.enabled and self.rect.collidepoint(pos))

    def click(self) -> None:
        if self.enabled:
            self.action()


class SidebarControls:
    def __init__(self) -> None:
        self.buttons: list[Button] = []

    def set_buttons(self, buttons: list[Button]) -> None:
        self.buttons = buttons

    def handle_click(self, pos: tuple[int, int]) -> bool:
        for button in self.buttons:
            if button.contains(pos):
                button.click()
                return True
        return False

