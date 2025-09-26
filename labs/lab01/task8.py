#!/usr/bin/env python3

from machine import Pin
import board
import busio
import adafruit_character_lcd.character_lcd_rgb_i2c as character_lcd
import time
import machine
import math

#Set the echo and trigger pins
echo_pin = 1
trig_pin = 0
trigger = Pin(trig_pin, Pin.OUT)
echo = Pin(echo_pin, Pin.IN)

delay = 10 # us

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
    # Initialisation of LCD with correct parameters
    lcd_columns = 16
    lcd_rows = 2

    scl_pin = board.GP15
    sda_pin = board.GP14

    i2c = busio.I2C(scl_pin, sda_pin)
    lcd = character_lcd.Character_LCD_RGB_I2C(i2c, lcd_columns, lcd_rows)

    lcd.clear()
    current_state = "YELLOW"
    lcd.color = [100, 100, 0] # Set the color screen to yellow

    # The main loop that runs until the program is closed
    while True:
        lcd.clear()
        #Calculate the distance (in milimeters)
        duration = get_ultrasonic_reading()
        dist_mm = get_distance_in_mm(duration)

        dist_text = f"{dist_mm:.03f} mm"
        
        if current_state == "YELLOW":
            if dist_mm > 500:
                current_state = "GREEN"
                lcd.color = [0, 100, 0]
            elif dist_mm < 100:
                current_state = "RED"
                lcd.color = [100, 0, 0]
            
            if lcd.select_button:
                lcd.clear()
                lcd.color = [0, 0, 0]
                exit();
        
        elif current_state == "RED":
            if dist_mm > 500:
                current_state = "GREEN"
                lcd.color = [0, 100, 0]       
            elif dist_mm > 150 and dist_mm <= 500:
                current_state = "YELLOW"
                lcd.color = [100, 100, 0]
                
            if lcd.select_button:
                lcd.clear()
                lcd.color = [0, 0, 0]
                exit();
                
        elif current_state == "GREEN":
            if dist_mm < 100:
                current_state = "RED"
                lcd.color = [100, 0, 0]    
            elif dist_mm > 100 and dist_mm < 450:
                current_state = "YELLOW"
                lcd.color = [100, 100, 0]
                
            if lcd.select_button:
                lcd.clear()
                lcd.color = [0, 0, 0]
                exit();
        
        #Print the information on the LCD screen
        lcd.message = dist_text + "\n" + current_state
        time.sleep(1)

if __name__ == "__main__":
    #Run the main function
    main()
