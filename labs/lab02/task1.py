#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from machine import Pin
import time

# Defining row pins for ease of use.
# You should enter the GPIO numbers that you connected your display to.
pin_numbers = [9, 14, 8, 12, 1, 7, 2]
pins = []

def init():
    global pins

    # This loop will create a list of machine Pin objects and set them to value 1
    for pin_number in pin_numbers:
        pin = Pin(pin_number, Pin.OUT)
        pins.append(pin)
        pin.value(1) # Turn off LED

def main():
    init()

    i = 0
    up = True
    while True:
        # Write the code here to control the row pins in the desired way.
        pins[i].value(0)
        time.sleep(0.1)
        pins[i].value(1)
        if up:
            i = i + 1
            if i == 6:
                up = False
        else:
            i = i - 1
            if i == 0:
                up = True
        pass


if __name__ == "__main__":
    main()
