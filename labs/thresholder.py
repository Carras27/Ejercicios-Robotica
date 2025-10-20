#!/usr/bin/env python3

import cv2
import numpy as np
import os


# NB! This function will be re-used in the future labs
def init_camera():
    """
    This function initializes the camera by opening it and disabling automatic
    parameter changes for exposure and white balance.
    Also, it sets the desired values for exposure and white balance.
    """
    pass


# NB! This function will be re-used in the future labs
def get_values_from_file(file_path):
    """
    This function reads the trackbar valus from the text file if it exists,
    otherwise uses some default values. Finally it returns the values.
    """
    return


def write_values_to_file(file_path):
    """
    This function writes the updated trackbar values into the text file
    """
    pass


def main():
    script_path = os.path.dirname(__file__)
    file_path = os.path.join(script_path, "trackbar_defaults.txt")
    # This function should run successfully even when there is no text file in the folder
    get_values_from_file(file_path)
    init_camera()
    # Do things
    write_values_to_file(file_path)


if __name__ == "__main__":
    main()

