# Type a pretend target position "x y"; the control function computes new angles and sends them.
import time

import serial

from control_a import next_angles

s = serial.Serial("/dev/ttyUSB0", 38400, timeout=2)
time.sleep(2)                 # opening the port resets the Pro Mini

pan, tilt = 90, 20
s.write(b"A 90 20\n")
print(s.readline().decode().strip())

while True:
    text = input("target x y (Enter alone to quit): ").strip()
    if not text:
        break
    x, y = map(float, text.split())
    pan, tilt = next_angles(pan, tilt, x, y)
    s.write(f"A {round(pan)} {round(tilt)}\n".encode())
    print(s.readline().decode().strip())

s.write(b"A 90 20\n")         # return to start
s.readline()
