# Config A control: target pixel position -> new pan and tilt angles.
PAN_DEG_PER_PX = 0.0667
TILT_DEG_PER_PX = 0.0635
CENTER_X, CENTER_Y = 640, 360
GAIN = 0.5                    # fraction of the correction applied per update
DEADBAND_PX = 40              # center box: no movement while the target is within this many pixels of center
PAN_MIN, PAN_MAX = 0, 180
TILT_MIN, TILT_MAX = 0, 90    # config A: tilt can't go past 90


def next_angles(pan, tilt, target_x, target_y):
    err_x = target_x - CENTER_X
    err_y = target_y - CENTER_Y
    if abs(err_x) > DEADBAND_PX:
        pan -= GAIN * err_x * PAN_DEG_PER_PX      # target right of center -> decrease pan
    if abs(err_y) > DEADBAND_PX:
        tilt -= GAIN * err_y * TILT_DEG_PER_PX    # target below center -> decrease tilt
    pan = max(PAN_MIN, min(PAN_MAX, pan))
    tilt = max(TILT_MIN, min(TILT_MAX, tilt))
    return pan, tilt
