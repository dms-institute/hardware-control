from .adapters.sim_drone import SimDrone
from .safety import SafetyGate

t, dt = 0.0, 0.05
dev = SimDrone()
gate = SafetyGate(dev, geofence_m=20, max_alt_m=30, clock=lambda: t)
print(dev.describe(), "\n")
gate.arm()
for i in range(200):
    if i < 60:
        gate.command({"throttle": 0.8})                # climb
    elif i < 120:
        gate.command({"throttle": 0.5, "vx": 1.0})     # cruise
    # after 120: controller goes silent -> command-timeout failsafe lands it
    dev.step(dt); t += dt
    s = gate.tick()
    if i % 20 == 0:
        print(f"t={t:4.1f} alt={s['alt_m']:5.2f} x={s['x_m']:5.2f} mode={s['flight_mode']}")
print("events:", gate.events, "| landed armed =", dev.read()["armed"])
