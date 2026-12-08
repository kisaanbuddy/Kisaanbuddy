"""High-priority deterministic control routing preserving STOP/START, menu IDs, and safety."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from services.whatsapp.intelligence.language_engine import UnderstoodMessage

EXACT_STOP_TOKENS = {
    "stop", "unsubscribe", "opt out", "optout", "quit", "बंद", "रोकें", "ನಿಲ್ಲಿಸಿ",
}
EXACT_START_TOKENS = {
    "start", "subscribe", "opt in", "optin", "resume", "शुरू", "चालू करें", "ಪ್ರಾರಂಭಿಸಿ",
}


@dataclass
class ControlAction:
    kind: str  # stop | start | menu | language_menu | help | interactive_menu_selection | none
    menu_selection: Optional[str] = None


def evaluate_control_command(understood: UnderstoodMessage) -> ControlAction:
    """Distinguish real WhatsApp control commands from agricultural phrasing like 'stop irrigating wheat'."""
    norm = understood.normalized
    clean_low = understood.clean_text.lower().strip(" .!?।")

    # 1. Opt-out MUST match standalone control tokens, NEVER 'stop irrigating wheat' or 'stop urea spray'
    if clean_low in EXACT_STOP_TOKENS:
        return ControlAction(kind="stop")

    if clean_low in EXACT_START_TOKENS:
        return ControlAction(kind="start")

    # 2. Explicit interactive UI IDs from list/button replies always honor user tap reliably
    if norm.selected_id:
        if norm.selected_id.startswith("lang_"):
            return ControlAction(kind="language_applied")
        if norm.menu_selection:
            return ControlAction(kind="interactive_menu_selection", menu_selection=norm.menu_selection)

    # 3. Exact global menu / language / help commands (single token / menu phrase)
    if norm.global_command == "menu" or clean_low in {"menu", "main menu", "मेनू", "ಮೆನು"}:
        return ControlAction(kind="menu")

    if norm.global_command == "language" or clean_low in {"language", "lang", "change language", "भाषा", "ಭಾಷೆ"}:
        return ControlAction(kind="language_menu")

    if norm.global_command == "help" or clean_low in {"help", "commands", "मदद", "ಸಹಾಯ"}:
        return ControlAction(kind="help")

    if norm.menu_selection and len(understood.tokens) <= 2 and clean_low.isdigit():
        return ControlAction(kind="interactive_menu_selection", menu_selection=norm.menu_selection)

    return ControlAction(kind="none")
