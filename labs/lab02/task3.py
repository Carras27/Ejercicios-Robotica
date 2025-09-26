#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from machine import Pin, PWM
import time

def turn_servo_deg(servo, input_degree):
    """
    Arguments:
        servo:            -- PWM, servo object
        input_degree:     -- int, degree between 0 and 180 for the non-continuous servo to rotate to.
    Returns:
        nothing
    """
    pwm_0_deg = 550000
    pwm_180_deg = 2370000
    one_degree = (pwm_180_deg - pwm_0_deg) / 180
    pwm_input = int(pwm_0_deg + (one_degree * input_degree))

    servo.duty_ns(pwm_input)
    time.sleep(0.05)


def main():
    servo = PWM(Pin(22))
    servo.freq(50)

    while True:
        turn_servo_deg(servo, 0)
        time.sleep(1)
        turn_servo_deg(servo, 180)
        time.sleep(2)
    

if __name__ == "__main__":
    # Run the main function
    main()


