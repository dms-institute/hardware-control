"""Safety layer between controllers and devices. It always gets the last word."""
from __future__ import annotations

import math
import time
from typing import Any, Callable

from .core import Device


class SafetyError(RuntimeError):
    pass


class SafetyGate:
    def __init__(self, device: Device, *, command_timeout: float = 0.5,
                 geofence_m: float | None = None, max_alt_m: float | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self.dev = device
        self.timeout = command_timeout
        self.geofence_m = geofence_m
        self.max_alt_m = max_alt_m
        self.clock = clock
        self.armed = False
        self.last_cmd = clock()
        self.events: list[str] = []
        self.in_failsafe = False

    def arm(self) -> None:
        state = self.dev.read()
        if state.get("battery_v", 99) < state.get("battery_min_v", 0):
            raise SafetyError("battery too low to arm")
        self.armed = True
        self.in_failsafe = False
        self.last_cmd = self.clock()
        self.dev.write({"arm": 1})
        self.events.append("armed")

    def disarm(self, reason: str = "user") -> None:
        self.armed = False
        self.dev.write({**self._failsafe_values(), "arm": 0})
        self.events.append(f"disarmed:{reason}")

    def command(self, values: dict[str, Any]) -> dict[str, Any]:
        outs = self.dev.outputs
        unknown = set(values) - set(outs)
        if unknown:
            raise SafetyError(f"not output channels: {sorted(unknown)}")
        if not self.armed:
            raise SafetyError("not armed")
        if self.in_failsafe:
            raise SafetyError("failsafe active")
        clean = {k: outs[k].clamp(float(v)) for k, v in values.items()}
        self.last_cmd = self.clock()
        self.dev.write(clean)
        return clean

    def tick(self) -> dict[str, Any]:
        """Call every loop. Reads inputs and enforces failsafes."""
        state = self.dev.read()
        if self.armed and not self.in_failsafe:
            if self.clock() - self.last_cmd > self.timeout:
                self._failsafe("command timeout")
            elif self.geofence_m is not None and math.hypot(
                    state.get("x_m", 0), state.get("y_m", 0)) > self.geofence_m:
                self._failsafe("geofence")
            elif self.max_alt_m is not None and state.get("alt_m", 0) > self.max_alt_m:
                self._failsafe("max altitude")
        return state

    def _failsafe_values(self) -> dict[str, Any]:
        return {k: c.default for k, c in self.dev.outputs.items()
                if c.default is not None and k != "arm"}

    def _failsafe(self, reason: str) -> None:
        # Hand off to the device's own land/RTL mode if it has one; else neutral outputs.
        vals = self._failsafe_values()
        if "mode" in self.dev.outputs:
            vals["mode"] = "LAND"
        self.dev.write(vals)
        self.events.append(f"failsafe:{reason}")
        self.in_failsafe = True  # latched; controller commands are refused until re-arm
        self.last_cmd = self.clock()
