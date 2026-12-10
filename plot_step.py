# Plot a step test log: horizontal error (target_x - 640) and pan angle over time.
import csv
import sys

import matplotlib.pyplot as plt

t, err, pan_t, pan = [], [], [], []
with open(sys.argv[1] if len(sys.argv) > 1 else "step_log.csv") as f:
    for row in csv.DictReader(f):
        pan_t.append(float(row["t"]))
        pan.append(float(row["pan"]))
        if row["target_x"]:                      # blank when no face was detected in that frame
            t.append(float(row["t"]))
            err.append(float(row["target_x"]) - 640)

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
ax1.plot(t, err, ".-")
ax1.axhspan(-40, 40, color="green", alpha=0.15)  # center box (deadband)
ax1.set_ylabel("error x (px)")
ax2.plot(pan_t, pan, ".-")
ax2.set_ylabel("pan (deg)")
ax2.set_xlabel("time (s)")
plt.show()
