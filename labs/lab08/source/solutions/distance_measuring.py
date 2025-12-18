#!/usr/bin/env python3


# Feel free to add variables and helper functions to this file.
# Do NOT rename or remove the given functions!
previous_encoder = 0

def measure_with_ultrasonic(raspberry_pico):
    """
    Do NOT rename or remove this function!
    Use the pico to measure distance with ultrasonic sensor.
    :param raspberry_pico: look at pico_facade.py file to find the right function to use
    :return: measured distance from the wall
    """
    

    distance = raspberry_pico.get_us_distance()

    #print("distanceUS: ", distance)
    return distance


def measure_with_encoders(robot):
    """
    Do NOT rename or remove this function!
    Use gopigo robot to measure distance with encoders.
    :param robot: same gopigo robot object that you have used in previous labs
    :return: measured distance from the wall
    """

    speed = robot.get_speed() #DPS
    encoder = robot.read_encoders_average()
    distance = 1800 - encoder*10
    #print("distanceENC: ", distance)
    return distance


def init_camera(camera):
    """
    Do NOT rename or remove this function!
    Set the exposure and white balance of the camera to the values you got from thresholding.
    :param camera: same camera object that you have used in previous labs
    :return: camera object
    """

    # ADD YOUR IMPLEMENTATION HERE

    return camera

def measure_with_camera(camera):
    """
    Do NOT rename or remove this function!
    Use camera to measure distance with blob size detection.
    :param camera: the same camera object you have used in previous labs
    :return: measured distance from the wall. If no blobs are detected return None.
    """

    #ADD YOUR IMPLEMENTATION HERE

    return 1800
