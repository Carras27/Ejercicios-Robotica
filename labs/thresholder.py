#!/usr/bin/env python3

import cv2
import numpy as np
import os

values = [500, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV

def nothing(x):
    pass

# NB! This function will be re-used in the future labs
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

# NB! This function will be re-used in the future labs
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


def write_values_to_file(file_path):
    """
    This function writes the updated trackbar values into the text file
    """
    global values
    
    # Open file in write mode
    with open(file_path, "w") as f:   
        f.write("Exposure:%d\n" %values[0])
        f.write("WB:%d\n" %values[1])
        f.write("lH:%d\n" %values[2])
        f.write("hH:%d\n" %values[3])
        f.write("lS:%d\n" %values[4])
        f.write("hS:%d\n" %values[5])
        f.write("lV:%d\n" %values[6])
        f.write("hV:%d\n" %values[7])

    f.close()

def main():
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "lab08/source/solutions/trackbar_defaults.txt")
    
    # Check if file exists
    if os.path.isfile(file_path):
        get_values_from_file(file_path) 
    else:
        open(file_path, "x") # Creates the file
        write_values_to_file(file_path)

    camera = init_camera()
    
    cv2.namedWindow("Trackbars", cv2.WINDOW_NORMAL)
    # Camera parameters
    cv2.createTrackbar("Exposure", "Trackbars", values[0], 500, nothing)
    cv2.createTrackbar("WB", "Trackbars", values[1], 6500, nothing)
    # HSV thresholds
    cv2.createTrackbar("lH", "Trackbars", values[2], 179, nothing)
    cv2.createTrackbar("hH", "Trackbars", values[3], 179, nothing)
    cv2.createTrackbar("lS", "Trackbars", values[4], 255, nothing)
    cv2.createTrackbar("hS", "Trackbars", values[5], 255, nothing)
    cv2.createTrackbar("lV", "Trackbars", values[6], 255, nothing)
    cv2.createTrackbar("hV", "Trackbars", values[7], 255, nothing)
      
    exposure = values[0]
    wb = values[1]
    # Do things
    while True:
        _, frame = camera.read()
        values[0] = cv2.getTrackbarPos("Exposure", "Trackbars")
        values[1] = cv2.getTrackbarPos("WB", "Trackbars")
        values[2] = cv2.getTrackbarPos("lH", "Trackbars")
        values[3] = cv2.getTrackbarPos("hH", "Trackbars")
        values[4] = cv2.getTrackbarPos("lS", "Trackbars")
        values[5] = cv2.getTrackbarPos("hS", "Trackbars")
        values[6] = cv2.getTrackbarPos("lV", "Trackbars")
        values[7] = cv2.getTrackbarPos("hV", "Trackbars")
    
        if (exposure != values[0]):
            camera.set(cv2.CAP_PROP_EXPOSURE, values[0])
        if (wb != values[1]):
            camera.set(cv2.CAP_PROP_WB_TEMPERATURE, values[1])
    
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_limits = np.array([values[2], values[4], values[6]])
        upper_limits = np.array([values[3], values[5], values[7]])
        thresholded = cv2.inRange(hsv, lower_limits, upper_limits)
    
        # Display the images
        cv2.imshow("Original", frame)
        cv2.imshow("Thresholded", thresholded)

        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    write_values_to_file(file_path)
    camera.release()
    cv2.destroyAllWindows()
    
if __name__ == "__main__":
    main()

