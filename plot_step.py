# Plot a step test log: horizontal error (target_x - 640) and pan angle over time.
import sys

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "step_log.csv")
fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)
ax1.plot(df["t"], df["target_x"] - 640, ".-")
ax1.axhspan(-40, 40, color="green", alpha=0.15)      # center box (deadband)
ax1.set_ylabel("error x (px)")
ax2.plot(df["t"], df["pan"], ".-")
ax2.set_ylabel("pan (deg)")
ax2.set_xlabel("time (s)")
plt.show()
