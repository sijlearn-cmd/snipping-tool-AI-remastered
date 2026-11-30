"""A tiny plug-in registry, shared by annotations and image operations.

Each kind of annotation/operation is a dataclass with a unique `kind` name.
`@registry.register` adds it, and `from_dict` turns saved JSON back into the
right class. Adding a new kind = writing one class; nothing else needs a list
of all kinds (open/closed principle: open to extension, closed to modification).
"""

from __future__ import annotations

import dataclasses
import logging
from typing import Any, ClassVar, Generic, TypeVar

log = logging.getLogger(__name__)


class Unknown:
    """Placeholder for a kind this version doesn't know (e.g. saved by a newer SnapDoc).

    It keeps the original data so saving again doesn't lose it, and does nothing when applied.
    """

    kind = "unknown"

    def __init__(self, data: dict[str, Any]):
        self.data = dict(data)

    def to_dict(self) -> dict[str, Any]:
        return dict(self.data)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Unknown) and other.data == self.data

    def __repr__(self) -> str:
        return f"Unknown({self.data!r})"


class Serializable:
    """Base for registered dataclasses: `kind` + dataclass fields <-> dict."""

    kind: ClassVar[str] = ""

    def to_dict(self) -> dict[str, Any]:
        return {"kind": self.kind, **dataclasses.asdict(self)}  # type: ignore[call-overload]


T = TypeVar("T", bound=Serializable)


class Registry(Generic[T]):
    def __init__(self, name: str):
        self.name = name
        self._kinds: dict[str, type[T]] = {}

    def register(self, cls: type[T]) -> type[T]:
        if not cls.kind or cls.kind in self._kinds:
            raise ValueError(f"{self.name}: kind {cls.kind!r} is empty or already registered")
        self._kinds[cls.kind] = cls
        return cls

    def kinds(self) -> list[str]:
        return list(self._kinds)

    def from_dict(self, data: dict[str, Any]) -> T | Unknown:
        cls = self._kinds.get(data.get("kind", ""))
        if cls is None:
            log.warning("Unknown %s kind %r kept as-is", self.name, data.get("kind"))
            return Unknown(data)
        names = {f.name for f in dataclasses.fields(cls)}  # type: ignore[arg-type]
        return cls(**{k: v for k, v in data.items() if k in names})
