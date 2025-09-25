#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import machine
import time

from pololu import IMU

# Constants for sensors
SENSITIVITY_baro = 4096 # (LSB/hPa)
SENSITIVITY_accel = {0.061:"2", 0.122:"4", 0.244:"8", 0.488:"16"} # (mg/LSB)
SENSITIVITY_gyro = {4.375:"125", 8.75:"245", 17.5:"500", 35:"1000", 70:"2000"}  # (mdps/LSB)
SENSITIVITY_mag =  {6842:"4", 3421:"8", 2281:"12", 1711:"16"}  # (LSB/gauss)

# Variable for the multi-sensor object
m_sense = None


def init():
    global m_sense
    i2c = machine.I2C(0,
                  scl=machine.Pin(5),
                  sda=machine.Pin(4))
    m_sense = IMU(i2c)
    m_sense.barometer_init(IMU.BAROMETER_FREQ_1HZ)
    m_sense.
    
    time.sleep(1)


def main():
    init()

    while True:
        baro_raw = m_sense.barometer_raw_data()
        baro = baro_raw / SENSITIVITY_baro
        print(f"B: {baro:.2f} hPa")
        time.sleep(1)


if __name__ == "__main__":
    main()
