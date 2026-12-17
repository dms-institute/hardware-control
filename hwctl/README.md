# DMSI Hardware Control (`hwctl`)

Every device is a set of **inputs** (what it reports: sensors, telemetry) and
**outputs** (what you can command: actuators, setpoints). Controllers read
inputs and write outputs; adapters translate to a real protocol. A safety
layer sits between them and always gets the last word.

```
controller ──commands──► SafetyGate ──► Device(adapter) ──► hardware / sim
     ▲                                        │
     └─────────────── inputs ◄────────────────┘
```

- `hwctl.core`: `Channel`, `Device`, typed bounds, snapshot of inputs
- `hwctl.safety`: arming, bounds clamping, command timeout failsafe, geofence
- `hwctl.adapters.sim_drone`: simple quad sim to develop without hardware
- `hwctl.adapters.mavlink`: ArduPilot/PX4 over MAVLink (`pip install .[mavlink]`)

The first target is a drone; the same model fits a robot arm, EEG rig, or printer.

```
pip install -e .[dev] && pytest
python -m hwctl.demo        # fly the sim: arm, climb, hold, land
```

Never fly real hardware with props on until the sim and bench tests pass.
