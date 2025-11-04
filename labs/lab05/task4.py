#!/usr/bin/env python3
import cv2
import os
import numpy as np
import time

def nothing(x):
    pass

def detect_ellipse(img):
    aY, aX = np.nonzero(img)
    
    if len(aY) == 0:
        return None
    
    centerX = int(np.median(aX))
    centerY = int(np.median(aY))
    
    return (centerX, centerY)

def blur_image(img, blur, kernel):
    if (blur==0): return cv2.blur(img, (kernel, kernel))
    elif (blur==1): return cv2.GaussianBlur(img, (kernel, kernel), 0)
    elif (blur==2): return cv2.medianBlur(img, kernel)
    elif (blur>2): return cv2.bilateralFilter(img, kernel, 255, 255)
    
def main():
    
    # Working with image files stored in the same folder as the .py file
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "noisy_ellipse.png")

    # Load the image from the given location
    img_orig = cv2.imread(file_path)
    
    #Depending on the blur value, use one blurring filter or other
    kernel_size = 1 
    blur = 3 # 0-Averaging 1-Gaussian 2-Median 3-Bilateral
    img_blur = blur_image(img_orig, blur, kernel_size)
    
        
    cv2.namedWindow("Original")
    cv2.namedWindow("Blurred")
    cv2.namedWindow("Thresholded_Original")
    cv2.namedWindow("Thresholded_Blurred")
    cv2.createTrackbar("Threshold", "Thresholded_Original", 150, 255, nothing)
    cv2.createTrackbar("Kernel Size", "Thresholded_Blurred", 3, 25, nothing)

    
    last_time = time.time()
    frame=0
    while True:
        thresh = cv2.getTrackbarPos("Threshold", "Thresholded_Original")
        kernel_size = cv2.getTrackbarPos("Kernel Size", "Thresholded_Blurred")
        # Kernel must be odd and >= 3
        if kernel_size < 3:
            kernel_size = 3
        if kernel_size % 2 == 0:
            kernel_size += 1
        
        img_orig = cv2.imread(file_path)
        img_blur = blur_image(img_orig, blur, kernel_size)
        
        # Convert the image to grayscale
        grey_orig= cv2.cvtColor(img_orig, cv2.COLOR_BGR2GRAY)
        grey_blur = cv2.cvtColor(img_blur, cv2.COLOR_BGR2GRAY)

        _, orig_thresholded = cv2.threshold(grey_orig, thresh, 255, cv2.THRESH_BINARY)
        _, blur_thresholded = cv2.threshold(grey_blur, thresh, 255, cv2.THRESH_BINARY)

        ellipse_orig = detect_ellipse(orig_thresholded)
        ellipse_blur = detect_ellipse(blur_thresholded)
        if ellipse_orig is not None:
            cv2.drawMarker(img_orig, ellipse_orig, (0,0,255), markerType=1, thickness=3)
        if ellipse_blur is not None:
            cv2.drawMarker(img_blur, ellipse_blur, (255,0,0), markerType=1, thickness=3)
            
        #FPS calculation
        frame += 1
        curr_time = time.time()
        elapsed = curr_time - last_time
        if elapsed >= 1.0:
            fps = frame / elapsed
            frame = 0
            last_time = curr_time
            cv2.displayOverlay("Original", f"FPS: {fps:.1f}")

            
        cv2.imshow("Thresholded_Original", orig_thresholded)
        cv2.imshow("Thresholded_Blurred", blur_thresholded)
        cv2.imshow("Original", img_orig)
        cv2.imshow("Blurred", img_blur)
        


        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break
        
    cv2.destroyAllWindows()

    
if __name__ == "__main__":
    main()