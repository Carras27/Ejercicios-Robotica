#!/usr/bin/env python3

import cv2
import easygopigo3 as go
import numpy as np

gospeed = 200
camera = None
my_robot = go.EasyGoPiGo3()


def init_camera():
    global camera

    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc("M", "J", "P", "G"))
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)


# TASK 1
def get_line_location(frame):

    pass


# TASK 2
def bang_bang(linelocation):

    pass

# TASK 3
def bang_bang_hysteresis(linelocation):

    pass

# TASK 4
def proportional_controller(linelocation):

    pass

# TASK 5
def pid_controller(linelocation):

    pass

def main():
    my_robot.set_speed(gospeed)

    try:
        while True:
            ret, frame = camera.read()
            cv2.imshow("Original", frame)
            # linelocation = get_line_location(frame)

            # bang_bang(linelocation)
            # bang_bang_hysteresis(linelocation)
            # proportional_controller(linelocation)
            # pid_controller(linelocation)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except KeyboardInterrupt:
        print("KeyboardInterrupt: closing program.")

    finally:
        camera.release()
        cv2.destroyAllWindows()
        my_robot.stop()


if __name__ == "__main__":
    init_camera()
    main()
