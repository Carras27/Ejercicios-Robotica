#!/usr/bin/env python3

import cv2
import easygopigo3 as go
import os
import numpy as np
import time

gospeed = 50
camera = None
my_robot = go.EasyGoPiGo3()
values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV
width = 960
center = width/2

#States
START = 0
SEARCHING_PILARS0 = 1
SEARCHING_PILARS1 = 2
PILARS_DETECTED = 3
CROSSING = 4
CROSSED = 5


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




def main():
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "trackbar_defaults.txt")
    get_values_from_file(file_path)
    my_robot.set_speed(gospeed)
    
    lower_limits = np.array([values[2], values[4], values[6]])
    upper_limits = np.array([values[3], values[5], values[7]])
    init_camera()
    
    
    #Set parameters for blob detector
    blobparams = cv2.SimpleBlobDetector_Params()
    blobparams.filterByArea = True
    blobparams.minArea = 100
    blobparams.maxArea = 100000
    blobparams.filterByCircularity = False
    blobparams.filterByInertia = True
    blobparams.minInertiaRatio = 0.5
    blobparams.filterByConvexity = False
    blobparams.minDistBetweenBlobs = 0
    detector = cv2.SimpleBlobDetector_create(blobparams)
    
    state = START
    while True:
        _, frame = camera.read()
        roi = frame[360-50:360+50, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        thresh = cv2.inRange(hsv, lower_limits, upper_limits)
        mask = cv2.bitwise_not(thresh)
        
        
        # Draw a white rectangle around the mask image to trick the blob detector
        h, w = mask.shape[:2]
        cv2.rectangle(mask, (0, 0), (w-1, h-1), (255, 255, 255), 2)
    
        keypoints = detector.detect(mask) 
        roi = cv2.drawKeypoints(roi, keypoints, None, (0,255,0), cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)
        

        cv2.imshow("ROI", roi)
        
        if (state == START):
            #print("0")
            if (len(keypoints) == 1):
                state = SEARCHING_PILARS1
            elif (len(keypoints) == 0):
                state = SEARCHING_PILARS0
            else:
                state = PILARS_DETECTED
        elif (state == SEARCHING_PILARS0):
            #print("1")
            my_robot.spin_left()
            if (keypoints): state = SEARCHING_PILARS1
        elif (state == SEARCHING_PILARS1):
            #print("2")
            if (keypoints[0].pt[0] < center):
                my_robot.spin_left()
            else:
                my_robot.spin_right()
            if (len(keypoints) == 1): state = PILARS_DETECTED
        elif (state == PILARS_DETECTED):
            my_robot.forward()
            if (not keypoints):
                s = 0
                state = CROSSING
            if (len(keypoints) == 1): state = SEARCHING_PILARS1
            
            gap = (keypoints[0].pt[0] + keypoints[1].pt[0]) / 2
            if (gap < center+50):
                my_robot.spin_left()
            elif (gap > center-50):
                my_robot.spin_right()
            else:
                my_robot.forward()
        elif (state == CROSSING):
            print("4")
            i = i+1
            my_robot.forward
            if (i > 5000): state = CROSSED
        elif (state == CROSSED):
            print("5")
            my_robot.stop
            
            
            
         
         
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        
    camera.release()
    cv2.destroyAllWindows()
    my_robot.stop()

if __name__ == "__main__":
    main()
        