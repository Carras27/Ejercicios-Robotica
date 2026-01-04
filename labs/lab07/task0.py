#!/usr/bin/env python3

import cv2
import os
import numpy as np


values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV


def init_camera():
    """
    This function initializes the camera by opening it and disabling automatic
    parameter changes for exposure and white balance.
    Also, it sets the desired values for exposure and white balance.
    """
    global values
    
    # Open the camera
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    
    # Read a single frame from the camera before changing any camera settings, otherwise they will reset
    camera.read()
    
    # Disable automatic exposure and WB changes
    camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
    camera.set(cv2.CAP_PROP_AUTO_WB, 0)
    
    # Set exposure and WB values
    camera.set(cv2.CAP_PROP_EXPOSURE, values[0])
    camera.set(cv2.CAP_PROP_WB_TEMPERATURE, values[1])
    
    return camera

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
    
    camera = init_camera()
    ret, frame = camera.read()
    lower_limits = np.array([values[2], values[4], values[6]])
    upper_limits = np.array([values[3], values[5], values[7]])
    
    blobparams = cv2.SimpleBlobDetector_Params()
    blobparams.filterByArea = True
    blobparams.minArea = 150
    blobparams.maxArea = 100000
    blobparams.filterByCircularity = False
    blobparams.filterByInertia = False
    blobparams.filterByConvexity = False
    blobparams.minDistBetweenBlobs = 200
    
    detector = cv2.SimpleBlobDetector_create(blobparams)

    
    while True:
        ret, frame = camera.read()
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, lower_limits, upper_limits)
        mask = cv2.bitwise_not(mask)
    
        keypoints = detector.detect(mask)
    
        frame = cv2.drawKeypoints(frame, keypoints, None, (0,255,0), cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS)    


        cv2.imshow("Original", frame)
        cv2.imshow("Thresholded", mask)
        
        if keypoints[0]:
            cv2.putText(frame, f"{int(keypoints[0].pt[0])},{int(keypoints[0].pt[1])}", (int(keypoints[0].pt[0]), int(keypoints[0].pt[1])), cv2.FONT_HERSHEY_SIMPLEX, 15, 1, 1 )
    
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
    
    
if __name__ == "__main__":
    main()
    