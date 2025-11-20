#!/usr/bin/env python3

import cv2
import easygopigo3 as go
import numpy as np
import os
import time

gospeed = 1000
camera = None
my_robot = go.EasyGoPiGo3()

values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV
j=0
integral_error = 0
previous_error = 0

def init_camera():
    global camera

    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc("M", "J", "P", "G"))
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # Read a single frame from the camera before changing any camera settings, otherwise they will reset
    camera.read()
    
    # Disable automatic exposure and WB changes
    camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
    camera.set(cv2.CAP_PROP_AUTO_WB, 0)
    
    # Set exposure and WB values
    camera.set(cv2.CAP_PROP_EXPOSURE, values[0])
    camera.set(cv2.CAP_PROP_WB_TEMPERATURE, values[1])

def get_values_from_file(file_path):
    """
    This function reads the trackbar valus from the text file if it exists,
    otherwise uses some default values. Finally it returns the values.
    """
    global values
    
    # Open file in read mode
    with open(file_path, "r") as f:
        # Read file lines
        for i, line in enumerate(f):
            line = line.strip()
            if line:
                values[i] = int(line.split(":")[1])
    f.close()
    return values

def get_line_location(frame):

    roi = frame[720-100:720, :]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    
    lower_limits = np.array([values[2], values[4], values[6]])
    upper_limits = np.array([values[3], values[5], values[7]])
    thresholded = cv2.inRange(hsv, lower_limits, upper_limits)
    #cv2.imshow("Original", roi)
    
    _, x = np.nonzero(thresholded)
    if (len(x)!=0):
        line = np.mean(x)
    else:
        line = 640
    
    return line 


def bang_bang(linelocation):
    width = 1280
    center = width/2
    
    if (linelocation <= center):
        my_robot.left()
    elif (linelocation > center):
        my_robot.right()


def bang_bang_hysteresis(linelocation):
    global j
    width = 1280
    center = width/2
    margin = 200
    
    switch_left = center - margin
    switch_right = center + margin
    
    if (j==0):
        if (linelocation <= center):
            my_robot.left()
        elif (linelocation > center):
            my_robot.right()
        j=1
    else:
        if (linelocation <= switch_left):
            my_robot.left()
        elif (linelocation >= switch_right):
            my_robot.right()
        


def proportional_controller(linelocation):
    width = 1280
    setPoint = width/2
    
    error = linelocation - setPoint # If line on the right, positive error
    K_p = 0.5
    P_out = K_p * error
    
    baseSpeed = 450
    my_robot.set_motor_dps(my_robot.MOTOR_LEFT, baseSpeed + P_out)
    my_robot.set_motor_dps(my_robot.MOTOR_RIGHT, baseSpeed - P_out)
        


def pid_controller(linelocation):
    global integral_error, previous_error
    width = 1280
    setPoint = width/2
    Dt= 0.065 # 1/average_fps (15.36)
    
    error = linelocation - setPoint # If line on the right, positive error
    
    # Coefficients
    K_u = 0.9
    K_p = 0.6 * K_u
    T_u = 24.66 # 9.63/6   9.79/6  9.49/6 - average fps = 15.36 -> completes oscillation every 24,66 frames
    K_i = (1.2 * K_u) / T_u
    K_d = 0.1#(3 * K_u * T_u)/40
    
    # P: Proportional part
    P_out = K_p * error 
    
    #I: Integral part
    integral_error += error * Dt
    I_out = K_i * integral_error

    #D: Derivative part
    derivative_error = (error - previous_error) / Dt
    D_out = K_d * derivative_error
    previous_error = error # Save current error for next iteration
    
    PID_out = P_out + I_out + D_out
    
    baseSpeed = 450
    my_robot.set_motor_dps(my_robot.MOTOR_LEFT, baseSpeed + PID_out)
    my_robot.set_motor_dps(my_robot.MOTOR_RIGHT, baseSpeed - PID_out)

def main():
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "trackbar_defaults.txt")
    my_robot.set_speed(gospeed)
    get_values_from_file(file_path)
    
    try:
        last_time = time.time_ns()
        while True:
            ret, frame = camera.read()            
            # Calculate and show the frame rate
            current_time = time.time_ns()
            difference = current_time - last_time
            fps = 1 / (difference / 1_000_000_000)
            last_time = time.time_ns()
            
            roi = frame[720-100:720, :]
            cv2.imshow("ROI", roi)
        
            linelocation = get_line_location(frame)
            
            #bang_bang(linelocation)
            #bang_bang_hysteresis(linelocation)
            #proportional_controller(linelocation)
            pid_controller(linelocation)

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
