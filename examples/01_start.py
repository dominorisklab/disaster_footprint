"""The same experiment as dfm demo, plus the no-shock check."""

from disaster_footprint import LaborShock, Simulation, demo_economy

model = Simulation(demo_economy(), steps=40)
assert model.run().summary().abs().max() < 1e-8
event = LaborShock("c02.n02", reduction=0.6, start=3, duration=15, recovery=4)
result = model.run([event])
print(result.summary().round(2))
print(result.losses("region").round(2))
print("99% recovery step:", result.recovery_step())
result.export("output/start")
result.plot_recovery().figure.savefig("output/start/recovery.png", dpi=160)
