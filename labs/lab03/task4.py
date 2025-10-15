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
    
    if speed < -10 or speed > 10:
        print("Speed out of range (-10..10) - Insert a correct value")
        return
        
    pwm_zero= 1500000
    pwm_input = int(pwm_zero + (speed/10*100000))

    servo.duty_ns(pwm_input)
    time.sleep(0.05)


def main():
    servo = PWM(Pin(22))
    servo.freq(50)
    
    while True:
        data_in = select.select([sys.stdin], [], [], 0)[0]  # this gets the user input
        if not data_in:
            time.sleep_us(1)
        else:
            line = data_in[0].readline().strip()
            if line:
                print(f"You typed: {line}")
                speed = int(line)
                rotate_servo_cont(servo, speed)



if __name__ == "__main__":
    main()
