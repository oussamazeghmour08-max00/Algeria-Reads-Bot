from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from app.core.constants import DEFAULT_LOCALE


@dataclass(frozen=True, slots=True)
class Translator:
    locale: str = DEFAULT_LOCALE
    messages: Mapping[str, str] | None = None

    def gettext(self, key: str, /, **values: object) -> str:
        template = (self.messages or {}).get(key, key)
        return template.format(**values) if values else template

    __call__ = gettext


def get_translator(locale: str = DEFAULT_LOCALE) -> Translator:
    return Translator(locale=locale)
