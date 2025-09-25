#!/usr/bin/env python3

from machine import Pin, PWM
import time
import sys
import select


def rotate_servo_cont(servo, speed):
    """
    Arguments:
        servo:            -- PWM, servo object
        speed:            -- int, speed value
    Returns:
        nothing
    """
    pass # Remove this line when implementing


def main():

    while True:
        data_in = select.select([sys.stdin], [], [], 0)[0]  # this gets the user input
        if not data_in:
            time.sleep_us(1)
        else:
            line = data_in[0].readline().strip()
            if line:
                print(f"You typed: {line}")


if __name__ == "__main__":
    main()
