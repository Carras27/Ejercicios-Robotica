#!/usr/bin/env python3

import cv2


def main():
    camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

    while True:
        _, frame = camera.read()
        cv2.imshow("Live camera feed", frame)

        # Quit the program when "q" is pressed
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    print("Closing program")
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
