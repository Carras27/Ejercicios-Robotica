#!/usr/bin/env python3

import cv2
import numpy as np
import os

values = [8]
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
    f = open(file_path, "r")
    
    # Read file lines
    line = f.readline().strip()
    i = 0
    while line != "":
        values[i] = int(line.split(":")[1])
        line=f.readline().strip()
        i += 1
    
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
    file_path = os.path.join(script_path, "lab05/trackbar_defaults.txt")
    
    # Check if file exists
    if not os.path.isfile(file_path):
        global values
        values[0] = 500; values[1] = 1000; values[2] = 0; values[3] = 179;
        values[4] = 0; values[5] = 255; values[6] = 0; values[7] = 255
        open(file_path, "x") # Creates the file
    else:
        values = get_values_from_file(file_path)
        
    camera = init_camera()
    # Do things
    write_values_to_file(file_path)


if __name__ == "__main__":
    main()

