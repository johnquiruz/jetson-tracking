# Config A control: target pixel position -> new pan and tilt angles.
PAN_DEG_PER_PX = 0.0667
TILT_DEG_PER_PX = 0.0635
CENTER_X, CENTER_Y = 640, 360
GAIN = 0.5                    # fraction of the correction applied per update
PAN_MIN, PAN_MAX = 0, 180
TILT_MIN, TILT_MAX = 0, 90    # config A: tilt can't go past 90


def next_angles(pan, tilt, target_x, target_y):
    pan -= GAIN * (target_x - CENTER_X) * PAN_DEG_PER_PX     # target right of center -> decrease pan
    tilt -= GAIN * (target_y - CENTER_Y) * TILT_DEG_PER_PX   # target below center -> decrease tilt
    pan = max(PAN_MIN, min(PAN_MAX, pan))
    tilt = max(TILT_MIN, min(TILT_MAX, tilt))
    return pan, tilt
