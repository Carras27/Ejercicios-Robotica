#!/usr/bin/env python3

import cv2
import numpy as np
import time

# Colour detection limits
lB = 0
lG = 0
lR = 0
hB = 255
hG = 255
hR = 255

def nothing(x):
    pass

def main():
    global lB, lG, lR, hB, hG, hR
    
    # Open the camera
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    
    cv2.namedWindow("Original")
    cv2.namedWindow("Thresholded")
    
    #Trackbars
    cv2.createTrackbar("B low", "Thresholded", lB, hB, nothing)
    cv2.createTrackbar("B high", "Thresholded", hB, hB, nothing)
    cv2.createTrackbar("G low", "Thresholded", lG, hG, nothing)
    cv2.createTrackbar("G high", "Thresholded", hG, hG, nothing)
    cv2.createTrackbar("R low", "Thresholded", lR, hR, nothing)
    cv2.createTrackbar("R high", "Thresholded", hR, hR, nothing)
    
    last_time = time.time_ns()
    while True:
        # Read the image from the camera
        _, frame = camera.read()

        # You will need this later
        #frame = cv2.cvtColor(frame, cv2.COLOR_)
        
        # Calculate and show the frame rate
        current_time = time.time_ns()
        difference = current_time - last_time
        fps = 1 / (difference / 1_000_000_000)
        cv2.putText(frame, "fps: %0.2f"%fps, (5, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), 2)
        last_time = time.time_ns()        
        
        #Get values from trackbars
        lB = cv2.getTrackbarPos("B low", "Thresholded")
        hB = cv2.getTrackbarPos("B high", "Thresholded")
        lG = cv2.getTrackbarPos("G low", "Thresholded")
        hG = cv2.getTrackbarPos("G high", "Thresholded")
        lR = cv2.getTrackbarPos("R low", "Thresholded")
        hR = cv2.getTrackbarPos("R high", "Thresholded")
            
        lower_limits = np.array([lB, lG, lR])
        upper_limits = np.array([hB, hG, hR])
        thresholded = cv2.inRange(frame, lower_limits, upper_limits)
        
        aY, aX = np.nonzero(thresholded)
        if (len(aY)!=0):
            centerX = np.median(aX)
            centerY = np.median(aY) 
        cv2.drawMarker(frame, (int(centerX), int(centerY)), (0,0,0), markerType=1, thickness=5)

        # Display the images
        cv2.imshow("Original", frame)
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
