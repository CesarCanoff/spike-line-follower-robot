# Line-Following Robot — LEGO SPIKE

Final project of the educational robotics training run by the city government's robotics program for students in the municipal school network.

The robot follows a black line using two color sensors and four motors, and reacts to colored markers along the course.

## How it works

| Situation | Robot action |
|---|---|
| Sensor sees white / black | Adjusts the speed of each side to follow the line |
| Green on the left (E green, B white) | 90° counterclockwise turn |
| Green on the right (E white, B green) | 90° clockwise turn |
| Green on both sensors | U-turn (~175°) |
| Red on both sensors | End of the course (stops everything) |

**Hardware:** LEGO SPIKE hub, 4 motors (ports A, C, D, F) and 2 color sensors (ports B and E).

## Files

- `line-follower-robot.lms` — original block-based project (LEGO SPIKE app)
- `line-follower-robot.py` — Python version (SPIKE App 3)

## Usage

1. Open the LEGO SPIKE app (version 3).
2. For the block version, open `line-follower-robot.lms`.
3. For the Python version, create a Python project, paste the contents of `line-follower-robot.py` and upload it to the hub.

## Tuning

- `MAX_SPEED`: conversion from % to degrees/s (approximate value).
- `YAW_SIGN`: set to `-1` if the robot does not stop at the turns.
- Colors used: black = 0, green = 5, red = 9, white = 10.

## Credits

Developed by **Team DK (Drift King)** — **Robótica Navieducation**, Naviraí, MS, Brazil (2026).

## License

[MIT](LICENSE)
