#!/usr/bin/env python3

import cv2
import os
import numpy as np

# default trackbar value
trackbar_value = 50

def nothing(x):
    pass

def main():
    # Working with image files stored in the same folder as the .py file
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "noisy_ellipse.png")

    # Load the image from the given location
    img_orig = cv2.imread(file_path)

    # Convert the image to grayscale
    img_grey = cv2.cvtColor(img_orig, cv2.COLOR_BGR2GRAY)

    # Threshold the grayscaled image, so the ellipse is visible
    _, img_thresholded = cv2.threshold(img_grey, 156, 255, cv2.THRESH_BINARY)
        
    
    
    cv2.namedWindow("Original")
    
    # Display the images
    
    cv2.createTrackbar("Threshold", "Original", 156, 255, nothing)
    
    while True:
        thresh = cv2.getTrackbarPos("Threshold", "Original")
        _, img_thresholded = cv2.threshold(img_grey, thresh, 255, cv2.THRESH_BINARY)
        img_orig = cv2.imread(file_path)

        aY, aX = np.nonzero(img_thresholded) #Array of non-zero bits (pixels), 2-dimensional
        if (len(aY)!=0):
            centerX = np.median(aX)
            centerY = np.median(aY)    
        else:
            centerX=0
            centerY=0
            
        cv2.drawMarker(img_orig, (int(centerX), int(centerY)), (0,0,0), markerType=1, thickness=3)
        
        cv2.imshow("Thresholded", img_thresholded)
        cv2.imshow("Original", img_orig)
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break
    
    # Wait here for any keypress to keep the window open
    #cv2.waitKey(0)
        

    print("Closing program")
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()