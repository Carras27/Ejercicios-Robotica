#!/usr/bin/env python3

import cv2
import os

values = [200, 1000, 0, 179, 0, 255, 0, 255] #Exposure, WB, lH, hH, lS, hS, lV, hV

def nothing(x):
    pass

def main():
    # Open the sample01.png image
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "sample01.png")
    img = cv2.imread(file_path) #The image is grayscaled yet
    # Resize the image
    original_height, original_width = img.shape[:2]
    new_width = 800
    aspect_ratio = new_width / original_width
    new_height = int(original_height * aspect_ratio) 
    img = cv2.resize(img, (new_width, new_height))

    mask = cv2.bitwise_not(img)
    
    # Draw a white rectangle around the mask image to trick the blob detector
    h, w = mask.shape[:2]
    cv2.rectangle(mask, (0, 0), (w-1, h-1), (255, 255, 255), 2)
    
    
    cv2.namedWindow("Trackbars", cv2.WINDOW_NORMAL)
    
    # Create trackbars
    cv2.createTrackbar("filterByArea", "Trackbars", 1, 1, nothing)
    cv2.createTrackbar("minArea", "Trackbars", 50, 5000, nothing)
    cv2.createTrackbar("maxArea", "Trackbars", 5000, 25000, nothing)
    cv2.createTrackbar("minCircularity", "Trackbars", 0, 100, nothing)
    cv2.createTrackbar("maxCircularity", "Trackbars", 0, 100, nothing)
    cv2.createTrackbar("minInertia", "Trackbars", 0, 100, nothing)
    cv2.createTrackbar("distBetweenBlobs", "Trackbars",0, 1000, nothing)

    #Display the images
    cv2.imshow("Original", img)
            
    while True:
        
        # Get trackbars value
        fArea = cv2.getTrackbarPos("filterByArea", "Trackbars")
        minArea = cv2.getTrackbarPos("minArea", "Trackbars")
        maxArea = cv2.getTrackbarPos("maxArea", "Trackbars")
        minCirc = cv2.getTrackbarPos("minCircularity", "Trackbars") / 100
        maxCirc = cv2.getTrackbarPos("maxCircularity", "Trackbars") / 100
        minIner = cv2.getTrackbarPos("minInertia", "Trackbars") / 100
        distBlob = cv2.getTrackbarPos("distBetweenBlobs", "Trackbars")

        
        #Set blob parameters
        blobparams = cv2.SimpleBlobDetector_Params()
        blobparams.filterByArea = fArea
        blobparams.minArea = minArea
        blobparams.maxArea = maxArea
        blobparams.filterByCircularity = True
        blobparams.minCircularity = minCirc
        blobparams.maxCircularity = maxCirc
        blobparams.filterByInertia = True
        blobparams.minInertiaRatio = minIner
        blobparams.filterByConvexity = False
        blobparams.minDistBetweenBlobs = distBlob
        
        detector = cv2.SimpleBlobDetector_create(blobparams)
        keypoints = detector.detect(mask)
        
        draw = img.copy()

        for i, kp in enumerate(keypoints):
            x, y = int(kp.pt[0]), int(kp.pt[1])
            s = int(kp.size / 2)

            # Draw circle
            cv2.circle(draw, (x, y), s, (0, 0, 255), 2)

            # Write index and coordinates
            cv2.putText(draw, f"{i}", (x+10, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
            cv2.putText(draw, f"({x},{y})", (x+10, y+20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,0), 2)


        cv2.imshow("Original", draw) 
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break
    
    cv2.destroyAllWindows()

    
    
if __name__ == "__main__":
    main()
    
    