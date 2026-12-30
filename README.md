# DMSI Hardware Control

Open-source software for controlling hardware, from the [Dynamical Motif Systems Institute (DMSI)](https://dmsinstitute.org).

New contributors: see [START_HERE.md](START_HERE.md).

Each device is described the same way: **inputs** (what it reports, such as
sensors and telemetry) and **outputs** (what you can command, such as motors
and setpoints). Controllers, including AI agents, read inputs and send
outputs through a safety layer that always gets the last word.

## Modules

| Folder | What it is |
|---|---|
| [`hwctl/`](hwctl/) | Core Python library: device I/O model, safety gate, simulated drone, MAVLink connector |

Planned: a connector for cheap Wi-Fi toy drones, and AI control on top.

## Safety

Test in the simulator first. Keep props off real hardware until bench tests
pass, and fly only where it's legal and safe.

## License

Apache License 2.0. See [LICENSE](LICENSE).
