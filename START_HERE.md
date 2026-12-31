# Start here: DMSI Hardware Control

This repo is a Python library for controlling devices. Each device has inputs and outputs, and a safety layer sits between controllers and hardware.

## Read in

1. [README.md](README.md): what it is and the safety rules.
2. [hwctl/README.md](hwctl/README.md): how the parts fit together.
3. `hwctl/src/hwctl/core.py`, then `safety.py`.

## Setup

```
cd hwctl
pip install -e .[dev] && pytest
python -m hwctl.demo
```

The demo flies a simulated drone, so you need no hardware.

## Good first tasks

1. Add a test to `hwctl/tests/test_safety.py` for a safety limit that has none.
2. Add a simulated device other than a drone, using `hwctl/src/hwctl/adapters/sim_drone.py` as the example.

Test in the simulator first, and keep props off real hardware until bench tests pass.

## How to contribute

1. Create a branch from `main` and keep the change small.
2. Open a pull request against `main` on [DMSI Git](https://git.dmsinstitute.org/DMSI/hardware-control).

## Who to ask

David (DMSI). Ask in your pull request, or email contact@dmsinstitute.org.
