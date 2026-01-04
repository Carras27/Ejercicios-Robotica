#!/usr/bin/env python3

import cv2
import numpy as np
import time

# Colour detection limits
lH = 0
lS = 0
lV = 0
hH = 179
hS = 255
hV = 255

def nothing(x):
    pass

def main():
    global lH, lS, lV, hH, hS, hV
    
    # Open the camera
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

    cv2.namedWindow("Original")
    cv2.namedWindow("Thresholded")
    
    #Trackbars
    cv2.createTrackbar("H low", "Thresholded", lH, hH, nothing)
    cv2.createTrackbar("H high", "Thresholded", hH, hH, nothing)
    cv2.createTrackbar("S low", "Thresholded", lS, hS, nothing)
    cv2.createTrackbar("S high", "Thresholded", hS, hS, nothing)
    cv2.createTrackbar("V low", "Thresholded", lV, hV, nothing)
    cv2.createTrackbar("V high", "Thresholded", hV, hV, nothing)
    cv2.createTrackbar("Exposure", "Thresholded", 500, 500, nothing)
    cv2.createTrackbar("WB", "Thresholded", 500, 6500, nothing)

    
    last_time = time.time_ns()
    while True:
        # Read the image from the camera
        _, frame = camera.read()
        camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
        camera.set(cv2.CAP_PROP_AUTO_WB, 0)

        # You will need this later
        frameHSV = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Calculate and show the frame rate
        current_time = time.time_ns()
        difference = current_time - last_time
        fps = 1 / (difference / 1_000_000_000)
        cv2.putText(frame, "fps: %0.2f"%fps, (5, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
        last_time = time.time_ns()        
        
        #Get values from trackbars
        lH = cv2.getTrackbarPos("H low", "Thresholded")
        hH = cv2.getTrackbarPos("H high", "Thresholded")
        lS = cv2.getTrackbarPos("S low", "Thresholded")
        hS = cv2.getTrackbarPos("S high", "Thresholded")
        lV = cv2.getTrackbarPos("V low", "Thresholded")
        hV = cv2.getTrackbarPos("V high", "Thresholded")
        exposure = cv2.getTrackbarPos("Exposure", "Thresholded")
        WB = cv2.getTrackbarPos("WB", "Thresholded")
        
        camera.set(cv2.CAP_PROP_EXPOSURE, exposure)
        camera.set(cv2.CAP_PROP_WB_TEMPERATURE, WB)
            
        lower_limits = np.array([lH, lS, lV])
        upper_limits = np.array([hH, hS, hV])
        thresholded = cv2.inRange(frameHSV, lower_limits, upper_limits)
        
        aY, aX = np.nonzero(thresholded)
        centerX = 20
        centerY = 20
        if (len(aY)!=0):
            centerX = np.median(aX)
            centerY = np.median(aY) 
        cv2.drawMarker(frame, (int(centerX), int(centerY)), (0,0,0), markerType=1, thickness=5)
        cv2.putText(frame, "x: %d y: %d" %(centerX, centerY), (int(centerX),int(centerY)-20), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
        
        # Display the images
        cv2.imshow("Original", frame)
        cv2.imshow("HSV", frameHSV)
        cv2.imshow("Thresholded", thresholded)
  
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    # When everything done, release the camera
    print("Closing program")
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()