#!/usr/bin/env python3

from machine import Pin, ADC
import time

sensor = ADC(Pin(26, Pin.IN))
led = Pin(25, Pin.OUT)

THRESHOLD_1 = 6000 # below this value led ON
THRESHOLD_2 = 12000 # above this value led OFF

def main():
    led.value(0)
    led_on = False
    
    while True:
        light = sensor.read_u16() # raw analog value 0-65535
        
        print("Light value: ", light)
        if (not led_on and light < THRESHOLD_1):
            led.value(1)
            led_on = True
        elif (led_on and light > THRESHOLD_2):
            led.value(0)
            led_on = False
    
        time.sleep(0.2)
        
        
if __name__ == "__main__":
    main()