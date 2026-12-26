"""Illustrative capital values and construction suppliers, in benchmark money."""

from disaster_footprint import run_demo

# This scenario includes two damaged assets and a temporary route closure.
# Inspect or edit its assumptions with dfm init case1 --case rebuild.
result = run_demo("rebuild")
print(result.summary().round(2))
print(result.reconstruction.query("project == 0 and step < 12").round(2).to_string(index=False))
result.export("output/rebuild")
