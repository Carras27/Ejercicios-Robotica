#!/usr/bin/env python3
import cv2
import numpy as np

# Feel free to add variables and helper functions to this file.
# Do NOT rename or remove the given functions!
previous_encoder = 0

values = [300, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV
blobparams = cv2.SimpleBlobDetector_Params()
blobdetector = cv2.SimpleBlobDetector_create(blobparams)

def measure_with_ultrasonic(raspberry_pico):
    """
    Do NOT rename or remove this function!
    Use the pico to measure distance with ultrasonic sensor.
    :param raspberry_pico: look at pico_facade.py file to find the right function to use
    :return: measured distance from the wall
    """
    

    distance = raspberry_pico.get_us_distance()

    #print("distanceUS: ", distance)
    return distance


def measure_with_encoders(robot):
    """
    Do NOT rename or remove this function!
    Use gopigo robot to measure distance with encoders.
    :param robot: same gopigo robot object that you have used in previous labs
    :return: measured distance from the wall
    """

    speed = robot.get_speed() #DPS
    encoder = robot.read_encoders_average()
    distance = 1800 - encoder*10
    #print("distanceENC: ", distance)
    return distance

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

def init_camera(camera):
    """
    Do NOT rename or remove this function!
    Set the exposure and white balance of the camera to the values you got from thresholding.
    :param camera: same camera object that you have used in previous labs
    :return: camera object
    """
    global blob_detector, values
    
    camera.read()
    # Disable automatic exposure and WB changes
    camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
    camera.set(cv2.CAP_PROP_AUTO_WB, 0)
    
    values = get_values_from_file("source/solutions/trackbar_defaults.txt")
     # Set exposure and WB values
     
    camera.read()
    
    camera.set(cv2.CAP_PROP_EXPOSURE, values[0])
    camera.set(cv2.CAP_PROP_WB_TEMPERATURE, values[1])
    
    blobparams = cv2.SimpleBlobDetector_Params()
    blobparams.filterByArea = True
    blobparams.minArea = 150
    blobparams.maxArea = 10000000
    blobparams.filterByCircularity = True
    blobparams.minCircularity = 0.5
    blobparams.maxCircularity = 1.0
    blobparams.filterByInertia = False
    blobparams.filterByConvexity = False
    blobparams.minDistBetweenBlobs = 2000
    blobdetector = cv2.SimpleBlobDetector_create(blobparams)
    
    return camera


def measure_with_camera(camera):
    """
    Do NOT rename or remove this function!
    Use camera to measure distance with blob size detection.
    :param camera: the same camera object you have used in previous labs
    :return: measured distance from the wall. If no blobs are detected return None.
    """
    global blobdetector, values
    
    values =  get_values_from_file("source/solutions/trackbar_defaults.txt")
    lower_limits = np.array([values[2], values[4], values[6]])
    upper_limits = np.array([values[3], values[5], values[7]])
#
    #init_camera(camera)
    _, frame = camera.read()
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, lower_limits, upper_limits)
    mask = cv2.bitwise_not(mask)
    
    keypoints = blobdetector.detect(mask)
    length = len(keypoints)
    print("length: ", length)
    if length == 0:
        return None
    
    diameter = keypoints[0].size
    
    print("Diameter: ", diameter)
    return diameter
