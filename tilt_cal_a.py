# Config A tilt calibration around pan 90 / tilt 20. Shows a frame at tilt 10 and tilt 30; pan stays at 90.
# Hover over the same still feature in each, type its x and y.
import time

import cv2
import matplotlib.pyplot as plt
import serial

PAN = 90
TILT_A, TILT_B = 10, 30       # 20 degrees apart, centered on tilt 20
HOME = (90, 20)               # position to return to at the end

s = serial.Serial("/dev/ttyUSB0", 38400, timeout=2)
time.sleep(2)                 # opening the port resets the Pro Mini
s.reset_input_buffer()

cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"UYVY"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

points = []
for tilt in (TILT_A, TILT_B):
    s.write(f"A {PAN} {tilt}\n".encode())
    print(s.readline().decode().strip())
    time.sleep(1)             # let the servo settle
    for _ in range(15):       # discard frames taken before or during the move
        cap.read()
    ok, frame = cap.read()
    plt.imshow(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    plt.plot(640, 360, "y+", markersize=20, mew=2)     # image center
    plt.title(f"Tilt {tilt}: hover over a still feature, note x and y, then close this window")
    plt.grid(alpha=0.4)
    plt.show()
    x = float(input(f"x of the feature at tilt {tilt}: "))
    y = float(input(f"y of the feature at tilt {tilt}: "))
    points.append((x, y))

s.write(f"A {HOME[0]} {HOME[1]}\n".encode())   # return to 90 20
s.readline()
cap.release()
s.close()

step = TILT_B - TILT_A
dx = points[1][0] - points[0][0]
dy = points[1][1] - points[0][1]
dist = (dx ** 2 + dy ** 2) ** 0.5
print(f"Shift from tilt {TILT_A} to tilt {TILT_B}: dx {dx:+.1f} px, dy {dy:+.1f} px, total {dist:.1f} px")
if dist > 0:
    print(f"Degrees per pixel (tilt): {step / dist:.4f}")
    print("Tilt moves the image mostly along", "x (left/right)" if abs(dx) > abs(dy) else "y (up/down)")
