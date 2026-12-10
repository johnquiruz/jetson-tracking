# Plot one or more step test logs: horizontal error (target_x - 640) and pan angle over time.
# Usage: python3 config_a/plot_step.py step_p.csv step_smooth.csv
import csv
import sys

import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
for name in sys.argv[1:]:
    t, err, pan_t, pan = [], [], [], []
    with open(name) as f:
        for row in csv.DictReader(f):
            pan_t.append(float(row["t"]))
            pan.append(float(row["pan"]))
            if row["target_x"]:                  # blank when no face was detected in that frame
                t.append(float(row["t"]))
                err.append(float(row["target_x"]) - 640)
    ax1.plot(t, err, ".-", label=name)
    ax2.plot(pan_t, pan, ".-", label=name)

ax1.axhspan(-40, 40, color="green", alpha=0.15)  # center box (deadband)
ax1.set_ylabel("error x (px)")
ax1.legend()
ax2.set_ylabel("pan (deg)")
ax2.set_xlabel("time (s)")
plt.show()
