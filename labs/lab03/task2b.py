#!/usr/bin/env python3

from machine import Pin, PWM
import time


pump = Pin(27, Pin.OUT)
valve = Pin(26, Pin.OUT)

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
    servo_front = PWM(Pin(21))
    servo_back = PWM(Pin(20))
    servo_front.freq(50)
    servo_back.freq(50)   
    brake = 180 # degree value to engage the brake of the servos
    notBrake = 0 # degree value to disengage the brake of the servos
    
    turn_servo_deg(servo_front, notBrake)
    turn_servo_deg(servo_back, brake)
    time.sleep(1) # wait to the servos to settle
    
    while True:
        valve.high()
        pump.high()
        while (valve):
            time.sleep(0.1) # wait to the air to fill the cylinder
        pump.low()
        
        turn_servo_deg(servo_front, brake)
        turn_servo_deg(servo_back, notBrake)
        time.sleep(1) # wait to the servos to settle

        valve.high()
        pump.high()
        while (valve == 1):
            time.sleep(0.1) # wait to the cylinder being empty
        pump.low()
        
        turn_servo_deg(servo_front, notBrake)
        turn_servo_deg(servo_back, brake)
        time.sleep(1) # wait for the servos to settle
        
        
if __name__ == "__main__":
    main()
2