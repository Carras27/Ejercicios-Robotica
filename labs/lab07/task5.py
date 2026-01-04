#!/usr/bin/env python3

import cv2
import easygopigo3 as go
import os
import numpy as np
import time

gospeed = 120
camera = None
my_robot = go.EasyGoPiGo3()
values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV
width = 1280
center = width/2 #480

#States
START = 0
SEARCHING_PILARS0 = 1
SEARCHING_PILARS1 = 2
PILARS_DETECTED = 3
CROSSING = 4
CROSSED = 5
CENTERING = 6
APPROACH = 7
COMPARING = 8


def init_camera():
    global camera

    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc("M", "J", "P", "G"))
    
    # Improve video frame rate
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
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
    blobparams.minArea = 400
    blobparams.maxArea = 100000
    blobparams.filterByCircularity = False
    blobparams.filterByInertia = False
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
        
        frontal = False
        distance = 0
        if (state == START):
            #print("0")
            if (len(keypoints) == 0):
                state = SEARCHING_PILARS0
            elif (len(keypoints) == 1):
                state = SEARCHING_PILARS1
            elif (len(keypoints) >= 2):
                state = PILARS_DETECTED
                
        elif (state == SEARCHING_PILARS0):
            #print("1")
            my_robot.set_speed(gospeed)
            my_robot.spin_left()
            if (len(keypoints) >= 1):
                state = SEARCHING_PILARS1
                
        elif (state == SEARCHING_PILARS1):
            my_robot.set_speed(gospeed/4)
            if len(keypoints) == 0:
                state = SEARCHING_PILARS0
            elif len(keypoints) >= 2:
                state = PILARS_DETECTED
            else:
                if keypoints[0].pt[0] <= center:
                    my_robot.spin_left()
                else:
                    my_robot.spin_right()
                    
        elif (state == PILARS_DETECTED):
            my_robot.set_speed(gospeed)
            if (len(keypoints) < 2):
                state = SEARCHING_PILARS1
                continue
            if (keypoints[0].pt[0] > keypoints[1].pt[0]):
                        right = keypoints[0]
                        left = keypoints[1]
            else:
                right = keypoints[1]
                left = keypoints[0]
            #Center if the robot is not centered
            gap = (right.pt[0] + left.pt[0]) / 2
            error = gap - center
            print("error: ", error)
            size_difference = right.size - left.size
            print("sizeDif : ", size_difference)
            state = APPROACH             
            
            
            if (frontal):
                state = CENTERING
        elif (state == COMPARING):
            if (len(keypoints) < 2):
                state = SEARCHING_PILARS1
                continue
            if (keypoints[0].pt[0] > keypoints[1].pt[0]):
                        right = keypoints[0]
                        left = keypoints[1]
            else:
                right = keypoints[1]
                left = keypoints[0]
            my_robot.set_speed(gospeed)
            print("rightsize :", right.size)
            print("leftsize :", left.size)
            if ((right.size > 180 or left.size > 180)):
                    
                    size_difference = right.size - left.size
                    print("before if: ", size_difference)
                    if (size_difference > 25):
                       #print("size difference: ", size_difference)
                        my_robot.turn_degrees(-90, True)
                        my_robot.forward()
                        p = abs(size_difference) * 0.05
                        time.sleep(p)
                        camera.read()
                        camera.read()
                        camera.read()
                        my_robot.turn_degrees(95, True)
                        gap = (right.pt[0] + left.pt[0]) / 2
                        error = gap - center
                        if (error < -100):
                            my_robot.set_speed(gospeed/2)
                            my_robot.spin_left()
                            time.sleep(0.01)
                        elif (error > 100):
                            my_robot.set_speed(gospeed/2)
                            my_robot.spin_right()
                            time.sleep(0.01)
                    elif (size_difference < -25):
                        my_robot.turn_degrees(90, True)
                        my_robot.forward()
                        p = abs(size_difference) * 0.05
                        time.sleep(p)
                        camera.read()
                        camera.read()
                        camera.read()
                        my_robot.turn_degrees(-95, True)
                        gap = (right.pt[0] + left.pt[0]) / 2
                        error = gap - center
                        if (error < -100):
                            my_robot.set_speed(gospeed/2)
                            my_robot.spin_left()
                            time.sleep(0.01)
                        elif (error > 100):
                            my_robot.set_speed(gospeed/2)
                            my_robot.spin_right()
                            time.sleep(error * 0.01)
                    
                    size_difference = right.size - left.size 
                    distance = right.pt[0] - left.pt[0]
                    print("distance :", distance)
                    if (abs(size_difference) < 10):
                        state = CENTERING
                
        
        elif (state == APPROACH):
            if (len(keypoints) < 2):
                state = SEARCHING_PILARS1
                continue
            if (keypoints[0].pt[0] > keypoints[1].pt[0]):
                        right = keypoints[0]
                        left = keypoints[1]
            else:
                right = keypoints[1]
                left = keypoints[0]
            gap = (right.pt[0] + left.pt[0]) / 2
            error = gap - center
            if (abs(error) > 40):
                    if (error < - 40):
                        my_robot.set_speed(gospeed/4)
                        my_robot.spin_left()
                    elif (error > 40):
                        my_robot.set_speed(gospeed/4)
                        my_robot.spin_right()
            else:
                if (right.size < 180 or left.size < 180):
                    my_robot.set_speed(gospeed)
                    my_robot.forward()
                else:
                    state = COMPARING
                
        elif (state == CENTERING):
            if (keypoints[0].pt[0] > keypoints[1].pt[0]):
                        right = keypoints[0]
                        left = keypoints[1]
            else:
                right = keypoints[1]
                left = keypoints[0]
            my_robot.steer(0, 0)
            my_robot.set_speed(gospeed/5)
            length = len(keypoints)
            print("length :", length)
            if (length > 1):
                gap = (right.pt[0] + left.pt[0]) / 2
                error = gap - center
            else:
                error = 11
            print("error: ", error)
            if error > 10:
                my_robot.spin_right()
            elif error < -10:
                my_robot.spin_left()
            else:
                state = CROSSING
        elif (state == CROSSING):
            if (len(keypoints) < 2):
                my_robot.set_speed(gospeed*3)
                my_robot.forward()
                time.sleep(5)
                state = CROSSED
                continue
            elif (keypoints[0].pt[0] > keypoints[1].pt[0]):
                        right = keypoints[0]
                        left = keypoints[1]
            else:
                right = keypoints[1]
                left = keypoints[0]
                
            gap = (right.pt[0] + left.pt[0]) / 2
            error = gap - center
            K_p = 2
            P_out = K_p * error
            baseSpeed = 200
            my_robot.set_motor_dps(my_robot.MOTOR_LEFT, baseSpeed + P_out)
            my_robot.set_motor_dps(my_robot.MOTOR_RIGHT, baseSpeed - P_out)
#             if (error > 10):
#                 my_robot.set_speed(gospeed/5)
#                 my_robot.spin_right()
#                 p = error * 0.01
#                 time.sleep(p)
#             elif (error < -10):
#                 my_robot.set_speed(gospeed/5)
#                 my_robot.spin_left()
#                 p = -error * 0.01
#                 time.sleep(p)
#             else:
#                 my_robot.set_speed(gospeed/2)
#                 my_robot.forward()
            
        elif (state == CROSSED):
            my_robot.stop()
        
         
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
        
    camera.release()
    cv2.destroyAllWindows()
    my_robot.stop()

if __name__ == "__main__":
    main()