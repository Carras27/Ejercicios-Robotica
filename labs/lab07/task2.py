#!/usr/bin/env python3

import cv2
import easygopigo3 as go
import numpy as np
import os
import time

gospeed = 50
camera = None
my_robot = go.EasyGoPiGo3()
values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV


def init_camera():
    global camera

    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc("M", "J", "P", "G"))
    
    # Improve video frame rate
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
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

# Function for the robot to mantain the ball on the center of the image (using proportional controller)
def rotate_robot(location):
    width = 960
    center = width/2
    
    error = center - location
    K_p = 0.07
    if (abs(error) > 170):
        turn = error * K_p
        my_robot.turn_degrees(-turn, True) #positive turns right

# Function to maintain the ball to the same distance always
def move_robot(size):
    if (size>100):
        my_robot.backward()
    elif (size<60):
        my_robot.forward()
    else:
        my_robot.steer(0, 0)
        
        
def main():
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "trackbar_defaults.txt")
    #my_robot.set_speed(gospeed)
    get_values_from_file(file_path)
    
    lower_limits = np.array([values[2], values[4], values[6]])
    upper_limits = np.array([values[3], values[5], values[7]])
    init_camera()
    
    #Set parameters for blob detector
    blobparams = cv2.SimpleBlobDetector_Params()
    blobparams.filterByArea = True
    blobparams.minArea = 1000
    blobparams.maxArea = 100000
    blobparams.filterByCircularity = False
    blobparams.filterByInertia = True
    blobparams.minInertiaRatio = 0.5
    blobparams.filterByConvexity = False
    blobparams.minDistBetweenBlobs = 0
    detector = cv2.SimpleBlobDetector_create(blobparams)

    
    last_time = time.time_ns()
    while True:
        _, frame = camera.read()
        roi = frame[360-200:360+200, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        thresh = cv2.inRange(hsv, lower_limits, upper_limits)
        mask = cv2.bitwise_not(thresh)
        
        kp = detector.detect(mask)
        
        roi = cv2.drawKeypoints(roi, kp, None, (0,255,0), cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)    


        # Calculate and show the frame rate
        current_time = time.time_ns()
        difference = current_time - last_time
        fps = 1 / (difference / 1_000_000_000)
        last_time = time.time_ns()

            
        cv2.imshow("ROI", roi)
        cv2.putText(roi, "fps: {fps}" , (250, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        
        if (kp):
            rotate_robot(kp[0].pt[0])
            move_robot(kp[0].size)
            #print(kp[0].size)
            
        if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        
    camera.release()
    cv2.destroyAllWindows()
    my_robot.stop()

if __name__ == "__main__":
    main()
