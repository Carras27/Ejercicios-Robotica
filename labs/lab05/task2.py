#!/usr/bin/env python3

import cv2
import os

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

    # Threshold the grayscaled image
    _, img_thresholded = cv2.threshold(img_grey, trackbar_value, 255, cv2.THRESH_BINARY)

    # Display the images
    cv2.imshow("Thresholded", img_thresholded)

    # Attach a trackbar to the named window
    cv2.createTrackbar("Threshold", "Thresholded", trackbar_value, 255, nothing)
    
    while True:
        thresh = cv2.getTrackbarPos("Threshold", "Thresholded")
        _, img_thresholded = cv2.threshold(img_grey, thresh, 255, cv2.THRESH_BINARY)
        cv2.imshow("Thresholded", img_thresholded)
        
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break
        

    print("Closing program")
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
