from evdev import InputDevice, ecodes, ff
import select
import time

INPUT_DEVICE = "/dev/input/g920"

WHEEL_MIN = 0
WHEEL_MAX = 65535
WHEEL_RANGE_DEG = 900

PEDAL_MIN = 0
PEDAL_MAX = 255

SHIFTER_MAP = {
    299: -1,  # R
    300:  1,
    301:  2,
    302:  3,
    303:  4,
    704:  5,
    705:  6,
}

device = InputDevice(INPUT_DEVICE)

def setup_return_to_center():
    spring = ff.Effect(
        ecodes.FF_SPRING, # type: ignore
        -1,  # Auto-assign ID
        0,
        ff.Trigger(0, 0),
        ff.Replay(0, 0),  # Infinite duration
        ff.EffectType(
            ff_condition_effect=(
                ff.Condition(
                    right_saturation=0x7FFF,
                    left_saturation=0x7FFF,
                    right_coeff=0x2000,  # Medium spring strength
                    left_coeff=0x2000,
                    deadband=0x00,
                    center=0x0,
                ),
                ff.Condition(0, 0, 0, 0, 0, 0),  # Second axis (unused)
            )
        ),
    )
    spring_effect_id = device.upload_effect(spring)
    device.write(ecodes.EV_FF, spring_effect_id, 1) # type: ignore

    return spring_effect_id

wheel_angle_deg = 0 # [-450, 450] by default. Can be changed in the wheel settings
accel_pedal = 0 # [0, 1]
brake_pedal = 0 # [0, 1]
clutch_pedal = 0 # [0, 1]
gear = 0 # 0=neutral, -1=reverse, 1-6=gears

spring_effect_id = setup_return_to_center()

try:
    while True:
        r, w, x = select.select([device], [], [], 0)
        if r:
            for event in device.read():
                if event.type == ecodes.EV_ABS: # type: ignore
                    if event.code == ecodes.ABS_X: # type: ignore
                        wheel_angle_deg = (event.value - (WHEEL_MAX / 2)) / WHEEL_MAX * WHEEL_RANGE_DEG
                    elif event.code == ecodes.ABS_Y: # type: ignore
                        accel_pedal = (PEDAL_MAX - event.value) / PEDAL_MAX
                    elif event.code == ecodes.ABS_Z: # type: ignore
                        brake_pedal = (PEDAL_MAX - event.value) / PEDAL_MAX
                    elif event.code == ecodes.ABS_RZ: # type: ignore
                        clutch_pedal = (PEDAL_MAX - event.value) / PEDAL_MAX
                elif event.type == ecodes.EV_KEY: # type: ignore
                    if event.code in SHIFTER_MAP:
                        gear = SHIFTER_MAP[event.code] if event.value == 1 else 0

        print(f"Wheel Angle: {wheel_angle_deg:.2f}°, Accel: {accel_pedal:.2f}, Brake: {brake_pedal:.2f}, Clutch: {clutch_pedal:.2f}, Gear: {gear}")
        time.sleep(0.01)
except KeyboardInterrupt:
    # Cleanup FF
    device.write(ecodes.EV_FF, spring_effect_id, 0) # type: ignore
    device.erase_effect(spring_effect_id)

    # Close connection
    device.close()