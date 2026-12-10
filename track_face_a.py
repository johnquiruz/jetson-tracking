import time
import cv2
import serial
from ultralytics import YOLO
from control_a import next_angles

UPDATE_INTERVAL = 0.25

model = YOLO("face_yolo11n.engine", task="detect")
s = serial.Serial("/dev/ttyUSB0", 38400, timeout=0.5)
time.sleep(2)
s.reset_input_buffer()
cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"UYVY"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # keep only the newest frame

pan, tilt = 90.0, 20.0
sent = (90, 20)
s.write(b"A 90 20\n")
s.readline()
last = 0.0
while True:
    ok, frame = cap.read()
    result = model.predict(frame, conf=0.4, iou=0.4, verbose=False)[0]
    boxes = result.boxes
    if len(boxes) and time.time() - last >= UPDATE_INTERVAL:
        x1, y1, x2, y2 = boxes.xyxy[int(boxes.conf.argmax())].tolist()
        pan, tilt = next_angles(pan, tilt, (x1 + x2) / 2, (y1 + y2) / 2)
        cmd = (round(pan), round(tilt))
        if cmd != sent:
            s.write(f"A {cmd[0]} {cmd[1]}\n".encode())
            s.readline()
            sent = cmd
        last = time.time()
    cv2.imshow("track", result.plot())
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
s.write(b"A 90 20\n")
s.readline()
