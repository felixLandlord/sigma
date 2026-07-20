"""Event renderers for Sigma coding frontends and print modes."""

from __future__ import annotations

from sigma_coding.extensions.api import CustomMessageMarkup
from sigma_coding.rendering.base import EventRenderer, PrintOutputMode
from sigma_coding.rendering.json import JsonEventRenderer
from sigma_coding.rendering.plain import FinalTextRenderer
from sigma_coding.rendering.transcript import TranscriptRenderer


def create_event_renderer(
    mode: PrintOutputMode,
    *,
    custom_message_renderer: CustomMessageMarkup | None = None,
) -> EventRenderer:
    """Create a renderer for a print output mode."""
    if mode is PrintOutputMode.text:
        return FinalTextRenderer()
    if mode is PrintOutputMode.json:
        return JsonEventRenderer()
    return TranscriptRenderer(custom_message_renderer=custom_message_renderer)


__all__ = [
    "EventRenderer",
    "FinalTextRenderer",
    "JsonEventRenderer",
    "PrintOutputMode",
    "TranscriptRenderer",
    "create_event_renderer",
]
