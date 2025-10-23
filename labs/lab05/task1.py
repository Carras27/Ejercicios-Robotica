#!/usr/bin/env python3

import cv2
import time



def main():
    # Open the camera
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
    
    last_time = time.time_ns()
    while True:
        # Read a frame from the camera
        _, frame = camera.read()

        # Calculate and show the frame rate
        current_time = time.time_ns()
        difference = current_time - last_time
        fps = 1 / (difference / 1_000_000_000)
              
        cv2.putText(frame, "fps: %0.2f"%fps, (5, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
        last_time = time.time_ns()
        
        # Write some text onto the frame
        #cv2.putText(frame, "Hello", (5, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # Show the frame in a window named "Original"
        cv2.imshow("Original", frame)
        
        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    # When everything is done, release the camera
    print("Closing program")
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
