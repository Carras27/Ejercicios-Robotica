#!/usr/bin/env python3

from machine import Pin, PWM, ADC
import time
import sys
import select


def rotate_servo_cont(servo, speed):  # You can copy this function from the previous task
    """
    Arguments:
        servo:            -- PWM, servo object
        speed:            -- int, speed value
    Returns:
        nothing
    """
    pass # Remove this line when implementing


def calculate_rpm(als_value, low_thresh, high_thresh):
    """
    Arguments:
        als_value        -- float, light intensity value
        low_thresh       -- int, lower threshold for RPM calculation
        high_thresh      -- int, upper threshold for RPM calculation

    Returns:
        nothing
    """
    pass # Remove this line when implementing


def print_als_reading(als_value):
    """
    Arguments:
        als_value       -- float, light intensity value

    Returns:
        nothing
    """
    pass # Remove this line when implementing


def main():
    servo = ... # Initialise servo connection here
    #servo.freq(50) # Uncomment this
    
    als = ... # Initialise ALS connection here
    low_thresh = ... # Choose a suitable value
    high_thresh = ... # Choose a suitable value

    while True:
        data_in = select.select([sys.stdin], [], [], 0)[0]
        if not data_in:
            als_value = ... # You can use the implementation from task 3 to read data from the ALS
            #print_als_reading(als_value) # Comment this out to only see RPM printed
            calculate_rpm(als_value, low_thresh, high_thresh)
        else:
            line = data_in[0].readline().strip()
            if line:
                print(f"You typed: {line}")


if __name__ == "__main__":
    main()
