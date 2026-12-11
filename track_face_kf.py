# Face tracking, config A, with an alpha-beta filter (simplified Kalman) on the target angle.
import time
import cv2
import serial
from ultralytics import YOLO
from control_a import PAN_DEG_PER_PX, TILT_DEG_PER_PX, CENTER_X, CENTER_Y, PAN_MIN, PAN_MAX, TILT_MIN, TILT_MAX

UPDATE_INTERVAL = 0.1
GAIN = 0.4
DEADBAND_DEG = 2.0    # about 30 px
ALPHA = 0.5           # how strongly each detection corrects the position estimate
BETA = 0.1            # how strongly each detection corrects the speed estimate
LEAD = 0.1            # aim this many seconds ahead

def filt(state, meas, dt):
    pos, vel = state
    pos += vel * dt
    r = meas - pos
    pos += ALPHA * r
    vel += BETA * r / dt
    return [pos, vel]

model = YOLO("face_yolo11n.engine", task="detect")
s = serial.Serial("/dev/ttyUSB0", 38400, timeout=0.5)
time.sleep(2)
s.reset_input_buffer()
cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"UYVY"))
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

pan, tilt = 90.0, 20.0
sent = (90, 20)
s.write(b"A 90 20\n")
s.readline()
fp = ft = None        # filter state [angle, speed] for pan and tilt
t_prev = 0.0
last = 0.0
while True:
    ok, frame = cap.read()
    now = time.time()
    result = model.predict(frame, conf=0.4, iou=0.4, verbose=False)[0]
    boxes = result.boxes
    if len(boxes):
        x1, y1, x2, y2 = boxes.xyxy[int(boxes.conf.argmax())].tolist()
        meas_p = sent[0] - ((x1 + x2) / 2 - CENTER_X) * PAN_DEG_PER_PX
        meas_t = sent[1] - ((y1 + y2) / 2 - CENTER_Y) * TILT_DEG_PER_PX
        if fp is None or now - t_prev > 0.5:      # first detection or lost for a while: restart filter
            fp, ft = [meas_p, 0.0], [meas_t, 0.0]
        else:
            fp = filt(fp, meas_p, now - t_prev)
            ft = filt(ft, meas_t, now - t_prev)
        t_prev = now
    if fp is not None and now - last >= UPDATE_INTERVAL:
        aim_p = fp[0] + fp[1] * LEAD
        aim_t = ft[0] + ft[1] * LEAD
        if abs(aim_p - pan) > DEADBAND_DEG:
            pan += GAIN * (aim_p - pan)
        if abs(aim_t - tilt) > DEADBAND_DEG:
            tilt += GAIN * (aim_t - tilt)
        pan = max(PAN_MIN, min(PAN_MAX, pan))
        tilt = max(TILT_MIN, min(TILT_MAX, tilt))
        cmd = (round(pan), round(tilt))
        if cmd != sent:
            s.write(f"A {cmd[0]} {cmd[1]}\n".encode())
            s.readline()
            sent = cmd
        last = now
    cv2.imshow("track", result.plot())
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
s.write(b"A 90 20\n")
s.readline()
