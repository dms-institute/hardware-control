"""ArduPilot / PX4 over MAVLink. Uses the autopilot's own failsafes underneath ours.

Betaflight-only flight controllers (e.g. stock JHEMCU F405) speak MSP, not full
MAVLink; flash ArduPilot or INAV, or add an MSP adapter.
"""
from __future__ import annotations

from typing import Any

from ..core import Channel, Device, Direction as D


class MavlinkDrone(Device):
    channels = {c.name: c for c in [
        Channel("alt_m", D.INPUT, "m"),
        Channel("lat", D.INPUT, "deg"),
        Channel("lon", D.INPUT, "deg"),
        Channel("battery_v", D.INPUT, "V"),
        Channel("armed", D.INPUT),
        Channel("flight_mode", D.INPUT),
        Channel("arm", D.OUTPUT, lo=0, hi=1, default=0),
        Channel("mode", D.OUTPUT),  # GUIDED, LOITER, LAND, RTL
        Channel("vx", D.OUTPUT, "m/s", -3, 3, default=0),
        Channel("vy", D.OUTPUT, "m/s", -3, 3, default=0),
        Channel("vz", D.OUTPUT, "m/s", -1, 1, default=0),  # NED: + is down
    ]}

    def __init__(self, url: str = "udp:127.0.0.1:14550"):
        self.url = url
        self.m = None
        self.state: dict[str, Any] = {}

    def connect(self) -> None:
        from pymavlink import mavutil
        self.mavutil = mavutil
        self.m = mavutil.mavlink_connection(self.url)
        self.m.wait_heartbeat(timeout=10)

    def read(self) -> dict[str, Any]:
        while (msg := self.m.recv_match(blocking=False)) is not None:
            t = msg.get_type()
            if t == "GLOBAL_POSITION_INT":
                self.state.update(alt_m=msg.relative_alt / 1000,
                                  lat=msg.lat / 1e7, lon=msg.lon / 1e7)
            elif t == "SYS_STATUS":
                self.state["battery_v"] = msg.voltage_battery / 1000
            elif t == "HEARTBEAT":
                self.state["armed"] = int(bool(msg.base_mode & 128))
                self.state["flight_mode"] = self.m.flightmode
        return dict(self.state)

    def write(self, values: dict[str, Any]) -> None:
        if "mode" in values:
            self.m.set_mode(values["mode"])
        if "arm" in values:
            (self.m.arducopter_arm if values["arm"] else self.m.arducopter_disarm)()
        if {"vx", "vy", "vz"} & values.keys():
            self.m.mav.set_position_target_local_ned_send(
                0, self.m.target_system, self.m.target_component,
                self.mavutil.mavlink.MAV_FRAME_LOCAL_NED, 0b0000111111000111,
                0, 0, 0, values.get("vx", 0), values.get("vy", 0), values.get("vz", 0),
                0, 0, 0, 0, 0)

    def close(self) -> None:
        if self.m:
            self.m.close()
