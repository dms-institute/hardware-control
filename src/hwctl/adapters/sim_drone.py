"""Minimal point-mass quad. Good enough to test control and safety logic."""
from __future__ import annotations

from typing import Any

from ..core import Channel, Device, Direction as D


class SimDrone(Device):
    channels = {c.name: c for c in [
        Channel("alt_m", D.INPUT, "m"),
        Channel("x_m", D.INPUT, "m"),
        Channel("y_m", D.INPUT, "m"),
        Channel("battery_v", D.INPUT, "V"),
        Channel("battery_min_v", D.INPUT, "V"),
        Channel("armed", D.INPUT),
        Channel("flight_mode", D.INPUT),
        Channel("mode", D.OUTPUT),  # MANUAL, LAND
        Channel("arm", D.OUTPUT, lo=0, hi=1, default=0),
        Channel("throttle", D.OUTPUT, "0-1", 0, 1, default=0.5),  # 0.5 = hover
        Channel("vx", D.OUTPUT, "m/s", -5, 5, default=0),
        Channel("vy", D.OUTPUT, "m/s", -5, 5, default=0),
    ]}

    def __init__(self) -> None:
        self.s = dict(alt_m=0.0, x_m=0.0, y_m=0.0, battery_v=16.4,
                      battery_min_v=14.0, armed=0, flight_mode="MANUAL")
        self.cmd = dict(throttle=0.0, vx=0.0, vy=0.0)

    def read(self) -> dict[str, Any]:
        return dict(self.s)

    def write(self, values: dict[str, Any]) -> None:
        if "arm" in values:
            self.s["armed"] = int(values["arm"])
        if values.get("mode") == "LAND":
            self.s["flight_mode"] = "LAND"
        for k in self.cmd:
            if k in values:
                self.cmd[k] = float(values[k])

    def step(self, dt: float) -> None:
        if not self.s["armed"]:
            return
        if self.s["flight_mode"] == "LAND":
            climb, self.cmd["vx"], self.cmd["vy"] = -1.0, 0.0, 0.0
        else:
            climb = (self.cmd["throttle"] - 0.5) * 6  # m/s
        self.s["alt_m"] = max(0.0, self.s["alt_m"] + climb * dt)
        if self.s["alt_m"] > 0:
            self.s["x_m"] += self.cmd["vx"] * dt
            self.s["y_m"] += self.cmd["vy"] * dt
        self.s["battery_v"] -= 0.002 * dt
        if self.s["flight_mode"] == "LAND" and self.s["alt_m"] == 0:
            self.s["armed"] = 0
