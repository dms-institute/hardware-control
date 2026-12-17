import pytest
from hwctl import SafetyGate, SafetyError
from hwctl.adapters.sim_drone import SimDrone


def make(**kw):
    clock = {"t": 0.0}
    dev = SimDrone()
    return dev, SafetyGate(dev, clock=lambda: clock["t"], **kw), clock


def test_rejects_when_disarmed_and_unknown_channels():
    dev, g, _ = make()
    with pytest.raises(SafetyError):
        g.command({"throttle": 0.6})
    g.arm()
    with pytest.raises(SafetyError):
        g.command({"alt_m": 5})


def test_clamps_outputs():
    dev, g, _ = make()
    g.arm()
    assert g.command({"throttle": 3, "vx": -99}) == {"throttle": 1.0, "vx": -5.0}


def test_low_battery_blocks_arm():
    dev, g, _ = make()
    dev.s["battery_v"] = 13.0
    with pytest.raises(SafetyError):
        g.arm()


def test_timeout_and_geofence_land():
    dev, g, c = make(geofence_m=2)
    g.arm(); g.command({"throttle": 0.8})
    c["t"] = 1.0; g.tick()
    assert dev.s["flight_mode"] == "LAND" and "failsafe:command timeout" in g.events
    dev2, g2, c2 = make(geofence_m=2)
    g2.arm(); dev2.s.update(alt_m=3, x_m=5); g2.command({"throttle": 0.5})
    g2.tick()
    assert "failsafe:geofence" in g2.events
