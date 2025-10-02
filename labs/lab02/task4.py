#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import machine
import time

from pololu import IMU

# Constants for sensors
SENSITIVITY_baro = 4096 # (LSB/hPa)
SENSITIVITY_acc = 0.061 / 1000 * 9.8 # 0.061 (mg/LSB) / 1000 * 9.8 (m/s2)
SENSITIVITY_gyro = 4.375 / 1000  # 4,375 (mdps/LSB) / 1000  [dps - "degree per second"]
SENSITIVITY_magn =  6842 # (LSB/gauss)
SENSITIVITY_temp = 480 # (LSB/°C) - LPS25H 

# Variable for the multi-sensor object
m_sense = None


def init():
    global m_sense
    i2c = machine.I2C(0,
                  scl=machine.Pin(5),
                  sda=machine.Pin(4))
    m_sense = IMU(i2c)
    m_sense.barometer_init(IMU.BAROMETER_FREQ_1HZ)
    m_sense.accelerometer_init(IMU.ACCELEROMETER_FREQ_13HZ, IMU.ACCELEROMETER_SCALE_2G) # initialize accelerometer defining frequency and scale
    m_sense.gyroscope_init(IMU.GYROSCOPE_FREQ_13HZ, IMU.GYROSCOPE_SCALE_125DPS) # initialize gyroscope defining frequency and scale
    m_sense.magnetometer_init(IMU.MAGNETOMETER_FREQ_1_25HZ, IMU.MAGNETOMETER_SCALE_4GAUSS)
    
    time.sleep(3)


def main():
    init()

    while True:
        baro_raw = m_sense.barometer_raw_data()
        baro = baro_raw / SENSITIVITY_baro
        print(f"B: {baro:.2f} hPa")
        
        acc_raw = m_sense.accelerometer_raw_data()
        acc = {"x": acc_raw.get("x") * SENSITIVITY_acc, "y": acc_raw.get("y") * SENSITIVITY_acc , "z": acc_raw.get("z") * SENSITIVITY_acc}
        print(f"Ax: {acc.get("x"):.2f} m/s2, Ay: {acc.get("y"):.2f} m/s2, Az: {acc.get("z"):.2f} m/s2")
        
        gyro_raw = m_sense.gyroscope_raw_data()
        gyro = {"x": gyro_raw.get("x") * SENSITIVITY_gyro  , "y": gyro_raw.get("y") * SENSITIVITY_gyro  , "z": gyro_raw.get("z") * SENSITIVITY_gyro}
        print(f"Gx: {gyro.get("x"):.2f} dps, Gy: {gyro.get("y"):.2f} dps, Gz: {gyro.get("z"):.2f} dps")
        
        magn_raw = m_sense.magnetometer_raw_data()
        magn = {"x": magn_raw.get("x") / SENSITIVITY_magn  , "y": magn_raw.get("y") / SENSITIVITY_magn  , "z": magn_raw.get("z") / SENSITIVITY_magn }
        print(f"Mx: {magn.get("x"):.2f} gauss, My: {magn.get("y"):.2f} gauss, Mz: {magn.get("z"):.2f} gauss")

        
        temp_raw = m_sense.lps25h_raw_temp()
        temp = 42.5 + (temp_raw / SENSITIVITY_temp)
        print(f"T: {temp:.2f} °C")
        
        time.sleep(1)


if __name__ == "__main__":
    main()
