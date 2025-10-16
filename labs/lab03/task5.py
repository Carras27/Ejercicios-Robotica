#!/usr/bin/env python3

from machine import Pin, PWM, ADC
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

shade = False
last_time = 0
def calculate_rpm(als_value, low_thresh, high_thresh):
    """
    Arguments:
        als_value        -- float, light intensity value
        low_thresh       -- int, lower threshold for RPM calculation
        high_thresh      -- int, upper threshold for RPM calculation

    Returns:
        nothing
    """
    servo_rpm = 0
    global shade, last_time
    if (not shade and als_value < low_thresh):
        shade = True
        current_time = time.ticks_ms()
        cycle = time.ticks_diff(current_time, last_time)
        last_time = current_time
        servo_rpm = 60000 / cycle
        print("Servo speed: " , servo_rpm)
    elif (shade and als_value > high_thresh):
        shade = False



last_print = 0
def print_als_reading(als_value):
    """
    Arguments:
        als_value       -- float, light intensity value

    Returns:
        nothing
    """
    global last_print
    current_time = time.ticks_ms() #Get current time
    if (time.ticks_diff(current_time, last_print) > 50): #If 50ms (or more) passed since the last print, it will print again
        print(als_value)
        last_print = current_time #Update last print time
        


def main():
    servo = PWM(Pin(22))
    servo.freq(50)
    
    als = ADC(Pin(26, Pin.IN)) # Initialise ALS connection here
    low_thresh = 5000 # Choose a suitable value
    high_thresh = 6000 # Choose a suitable value

    while True:
        data_in = select.select([sys.stdin], [], [], 0)[0]
        if not data_in:
            als_value = als.read_u16() # raw analog value 0-65535
            #print_als_reading(als_value) # Comment this out to only see RPM printed
            calculate_rpm(als_value, low_thresh, high_thresh)
        else:
            line = data_in[0].readline().strip()
            if line:
                print(f"You typed: {line}")
                speed = int(line)
                rotate_servo_cont(servo, speed)

if __name__ == "__main__":
    main()
