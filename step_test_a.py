# Step test, config A: start 20 degrees left of the face (pan 86), track for 8 seconds, log every frame to step_log.csv.
import csv
import time

import cv2
import serial
from ultralytics import YOLO

from control_a import next_angles

UPDATE_INTERVAL = 0.25
REFERENCE = (106, 22)         # angles that center the face photo
START = (86, 22)              # 20 degrees of pan away from the reference
DURATION = 8.0                # seconds to record

model = YOLO("face_yolo11n.engine", task="detect")

s = serial.Serial("/dev/ttyUSB0", 38400, timeout=0.5)
time.sleep(2)                 # opening the port resets the Pro Mini
s.reset_input_buffer()

cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"UYVY"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

pan, tilt = float(START[0]), float(START[1])
sent = START
s.write(f"A {START[0]} {START[1]}\n".encode())
s.readline()
time.sleep(1)                 # let the mount reach the start position

log = open("step_log.csv", "w", newline="")
writer = csv.writer(log)
writer.writerow(["t", "target_x", "target_y", "pan", "tilt"])

t0 = time.time()
last = 0.0
while time.time() - t0 < DURATION:
    ok, frame = cap.read()
    result = model.predict(frame, conf=0.4, iou=0.4, verbose=False)[0]
    boxes = result.boxes
    tx = ty = ""
    if len(boxes):
        x1, y1, x2, y2 = boxes.xyxy[int(boxes.conf.argmax())].tolist()
        tx, ty = (x1 + x2) / 2, (y1 + y2) / 2
        if time.time() - last >= UPDATE_INTERVAL:
            pan, tilt = next_angles(pan, tilt, tx, ty)
            cmd = (round(pan), round(tilt))
            if cmd != sent:
                s.write(f"A {cmd[0]} {cmd[1]}\n".encode())
                s.readline()
                sent = cmd
            last = time.time()
    writer.writerow([round(time.time() - t0, 3), tx, ty, sent[0], sent[1]])

log.close()
s.write(f"A {REFERENCE[0]} {REFERENCE[1]}\n".encode())   # return to the reference
s.readline()
print("Saved step_log.csv")
