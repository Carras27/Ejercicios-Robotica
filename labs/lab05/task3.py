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
    _, img_thresholded = cv2.threshold(img_grey, 157, 255, cv2.THRESH_BINARY)

        
    a = np.nonzero(img_thresholded) #Array of non-zero bits (pixels), 2-dimensional
    aY = np.median(a, axis=0)
    aX = np.median(a, axis=1)
    
    centerY = np.median(aY)
    centerX = np.median(aX)
    sizeY = np.std(aY)
    sizeX = np.std(aX)
    #angle = 
    
    print("Data: %d" %centerX)
    
    
    cv2.ellipse(img_thresholded, (int(centerX), int(centerY)), (int(sizeX), int(sizeY)), -20, 0, 360, 255, 1, 1, 0)
    # Display the images
    cv2.imshow("Thresholded", img_thresholded)
    
    # Wait here for any keypress to keep the window open
    cv2.waitKey(0)
        

    print("Closing program")
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()