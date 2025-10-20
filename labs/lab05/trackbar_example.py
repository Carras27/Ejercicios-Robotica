#!/usr/bin/env python3

import cv2

# A callback function for a trackbar
# It is triggered every time the trackbar slider is used
def update_exposure(new):
    global exposure
    exposure = new
    camera.set(cv2.CAP_PROP_EXPOSURE, new)


def main():
    # Open the default video camera
    global camera
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

    # Read a single frame from the camera before changing any camera settings, otherwise they will reset
    camera.read()

    # Global variable for the latest trackbar value (exposure is a float here)
    global exposure
    exposure = camera.get(cv2.CAP_PROP_EXPOSURE)

    # setting to manual mode of the video capture device
    camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)

    # Create a named window so we have somewhere to put the trackbar
    WIN_NAME = "Output"
    cv2.namedWindow(WIN_NAME)

    # Attach a trackbar to the named window
    cv2.createTrackbar("Exposure", WIN_NAME, int(exposure), 500, update_exposure)

    # An infinite while-loop
    while True:
        # Read a single frame from the capture device (i.e. the camera)
        _, frame = camera.read()

        # Add the trackbar value as text on the read frame
        cv2.putText(frame, str(exposure), (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 125, 255), 2)

        # Display the frame in the named window
        cv2.imshow(WIN_NAME, frame)

        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    print("Closing program")
    # Close the video capturing device
    camera.release()
    # Close any windows associated with OpenCV GUI
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
