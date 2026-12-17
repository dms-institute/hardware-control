"""Device = named input channels + named output channels."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any


class Direction(Enum):
    INPUT = "input"    # device -> us (sensor, telemetry)
    OUTPUT = "output"  # us -> device (actuator, setpoint)


@dataclass(frozen=True)
class Channel:
    name: str
    direction: Direction
    unit: str = ""
    lo: float | None = None
    hi: float | None = None
    default: Any = None  # safe value for outputs on failsafe

    def clamp(self, v: float) -> float:
        if self.lo is not None:
            v = max(self.lo, v)
        if self.hi is not None:
            v = min(self.hi, v)
        return v


class Device(ABC):
    """Adapter base. Subclasses declare channels and talk to hardware."""

    channels: dict[str, Channel]

    @property
    def inputs(self) -> dict[str, Channel]:
        return {k: c for k, c in self.channels.items() if c.direction is Direction.INPUT}

    @property
    def outputs(self) -> dict[str, Channel]:
        return {k: c for k, c in self.channels.items() if c.direction is Direction.OUTPUT}

    @abstractmethod
    def read(self) -> dict[str, Any]:
        """Latest value of every input channel."""

    @abstractmethod
    def write(self, values: dict[str, Any]) -> None:
        """Apply output values (already validated by SafetyGate)."""

    def connect(self) -> None: ...
    def close(self) -> None: ...

    def describe(self) -> str:
        rows = [f"{c.direction.value:6} {c.name:14} {c.unit:6} [{c.lo}, {c.hi}]"
                for c in self.channels.values()]
        return "\n".join(rows)
