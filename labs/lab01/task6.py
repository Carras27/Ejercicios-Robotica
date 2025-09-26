#!/usr/bin/env python3

from machine import Pin
import time

echo_pin = 1 # < --- YOU HAVE TO ENTER THE GP<x> PIN, YOU HAVE CONNECTED ECHO TO
trig_pin = 0 # < --- YOU HAVE TO ENTER THE GP<x> PIN, YOU HAVE CONNECTED TRIGGER TO

delay = 10 # < --- YOU HAVE TO FIND THE MINIMAL VALUE FROM THE TIMING DIAGRAM

"""
Set the following pins to correct modes!
"""
trigger = Pin(trig_pin, Pin.OUT)
echo = Pin(echo_pin, Pin.IN)


def get_ultrasonic_reading(timeout=100, default_value=None):
    measurement_start_time = time.ticks_ms()

    # Ensure that the trigger pin is low when starting a measurement
    trigger.low()
    time.sleep_us(2)

    # Wait for the echo pin to go low
    while echo.value() != 0:
        if time.ticks_diff(time.ticks_ms(), measurement_start_time) > timeout:
            return default_value # Return if timeout occurs

    # Generate the trigger impulse
    trigger.high()
    time.sleep_us(delay)
    trigger.low()

    # Wait for the echo pin to go high
    while echo.value() == 0:
        if time.ticks_diff(time.ticks_ms(), measurement_start_time) > timeout:
            return default_value
    signal_rise = time.ticks_us()

    # Wait for the echo pin to go back low
    while echo.value() == 1:
        if time.ticks_diff(time.ticks_ms(), measurement_start_time) > timeout:
            return default_value
    signal_fall = time.ticks_us()

    # Calculate the time difference
    duration = signal_fall - signal_rise

    return duration


def get_distance_in_mm(duration):
    """
    YOU HAVE TO CALCULATE THE distance_mm BASED ON THE duration. The duration is given in microseconds.
    """
      
    ratio = 0.343 #Speed of sound. 343 m/s - 0.343 mm/µs
    
    distance_from_object_in_mm = duration/2 * ratio

    return distance_from_object_in_mm

def main():
    while True:
        duration = get_ultrasonic_reading()
        dist_mm = get_distance_in_mm(duration)
        print("The distance from object is:", dist_mm, "mm")

        time.sleep(1)

if __name__ == "__main__":
    # Run the main function
    main()
