# Projeto_1.lms (LEGO SPIKE - Word Blocks) converted to Python (SPIKE App 3)
#
# Line-follower robot with 2 color sensors and 4 motors:
#   - Sensor E controls motors F and C
#   - Sensor B controls motors A and D
#   - Green on the sensors = turn / U-turn marker
#   - Red on both sensors = end of the course

from hub import port, motion_sensor
import color_sensor
import motor
import runloop

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
SENSOR_E = port.E
SENSOR_B = port.B

M_A, M_C, M_D, M_F = port.A, port.C, port.D, port.F
SIDE_AD = (M_A, M_D)
SIDE_FC = (M_F, M_C)
ALL_MOTORS = (M_A, M_C, M_D, M_F)

# Color values used by the original blocks project
BLACK = 0
GREEN = 5
RED = 9
WHITE = 10

CLOCKWISE = 1
COUNTERCLOCKWISE = -1

# Blocks use speed in %, the Python API uses degrees/second.
# 100% ~ 1050 deg/s (approximate value for SPIKE motors).
MAX_SPEED = 1050

# If the robot keeps spinning during turns, change this to -1
# (the yaw sign may be inverted compared to the blocks version).
YAW_SIGN = 1

# Replaces the blocks' "message 1" / "stop other stacks" / "stop all"
state = {"following": True, "finished": False}


# ----------------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------------
def speed(pct):
    return int(pct * MAX_SPEED / 100)


def start(ports, pct, direction):
    """Set the speed (%) and start the motors in the given direction."""
    for p in ports:
        motor.run(p, direction * speed(pct))


def stop(ports=ALL_MOTORS):
    for p in ports:
        motor.stop(p)


def read_color(sensor):
    return color_sensor.color(sensor)


def yaw():
    """Yaw in degrees (tilt_angles returns decidegrees)."""
    return YAW_SIGN * motion_sensor.tilt_angles()[0] / 10


async def wait_for_yaw(target):
    """Equivalent to 'wait until yaw = target' (uses >= / <= for safety)."""
    if target > 0:
        await runloop.until(lambda: yaw() >= target)
    else:
        await runloop.until(lambda: yaw() <= target)


async def turn_rotations(movements, rotations):
    """
    Equivalent to a 'fork' block with several 'turn for N rotations' blocks.
    movements: list of (ports, pct, direction), all run in parallel.
    """
    degrees = rotations * 360
    pending = []
    for ports, pct, direction in movements:
        for p in ports:
            motor.reset_relative_position(p, 0)
    for ports, pct, direction in movements:
        start(ports, pct, direction)
        pending.extend(ports)

    while pending:
        remaining = []
        for p in pending:
            if abs(motor.relative_position(p)) >= degrees:
                motor.stop(p)
            else:
                remaining.append(p)
        pending = remaining
        await runloop.sleep_ms(5)


def pivot(direction):
    """Spin in place: C and A at 20%, F and D at 10%, all in the same direction."""
    start((M_C,), 20, direction)
    start((M_F,), 10, direction)
    start((M_A,), 20, direction)
    start((M_D,), 10, direction)


async def move_forward(rotations):
    await turn_rotations(
        [(SIDE_AD, 10, COUNTERCLOCKWISE), (SIDE_FC, 10, CLOCKWISE)], rotations
    )


# ----------------------------------------------------------------------------
# Line follower ("when program starts" / "message 1" scripts)
# ----------------------------------------------------------------------------
async def wait_for_color(sensor, value):
    """Wait until the sensor sees 'value'. Returns False if following was paused."""
    while state["following"] and not state["finished"]:
        if read_color(sensor) == value:
            return True
        await runloop.sleep_ms(10)
    return False


async def follow_line(sensor, motors, white_direction):
    """
    White -> 15% in white_direction
    Black -> 58% in the opposite direction
    """
    while not state["finished"]:
        if not state["following"]:
            await runloop.sleep_ms(10)
            continue

        if not await wait_for_color(sensor, WHITE):
            continue
        start(motors, 15, white_direction)

        if not await wait_for_color(sensor, BLACK):
            continue
        start(motors, 58, -white_direction)


async def follow_line_E():
    await follow_line(SENSOR_E, SIDE_FC, CLOCKWISE)


async def follow_line_B():
    await follow_line(SENSOR_B, SIDE_AD, COUNTERCLOCKWISE)


# ----------------------------------------------------------------------------
# Main program (green / red markers)
# ----------------------------------------------------------------------------
async def main():
    while not state["finished"]:
        e = read_color(SENSOR_E)
        b = read_color(SENSOR_B)

        # E green + B white -> 90 degree turn (counterclockwise)
        if e == GREEN and b == WHITE:
            state["following"] = False          # stop other stacks
            motion_sensor.reset_yaw(0)
            await move_forward(0.3)
            stop()
            await runloop.sleep_ms(1000)
            pivot(COUNTERCLOCKWISE)
            await wait_for_yaw(90)
            stop()
            await runloop.sleep_ms(1000)
            await move_forward(0.1)
            state["following"] = True           # broadcast "message 1"

        # E white + B green -> 90 degree turn (clockwise)
        if e == WHITE and b == GREEN:
            state["following"] = False
            motion_sensor.reset_yaw(0)
            await move_forward(0.3)
            stop()
            await runloop.sleep_ms(1000)
            pivot(CLOCKWISE)
            await wait_for_yaw(-90)
            stop()
            await runloop.sleep_ms(1000)
            await move_forward(0.1)
            state["following"] = True

        # Both green -> U-turn (~175 degrees, clockwise)
        if e == GREEN and b == GREEN:
            state["following"] = False
            motion_sensor.reset_yaw(0)
            stop()
            await runloop.sleep_ms(1000)
            pivot(CLOCKWISE)
            await wait_for_yaw(-175)
            stop()
            await runloop.sleep_ms(1000)
            state["following"] = True

        # Both red -> end of the course (stop everything)
        if e == RED and b == RED:
            state["following"] = False
            state["finished"] = True
            stop()
            return

        await runloop.sleep_ms(10)


runloop.run(follow_line_E(), follow_line_B(), main())
