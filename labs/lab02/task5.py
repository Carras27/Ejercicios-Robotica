#!/usr/bin/env python3

import machine
from machine import Pin, PWM
import time
from pololu import IMU

#Constant for sensor
SENSITIVITY_acc = 0.061 / 1000 * 9.8 # 0.061 (mg/LSB) / 1000 * 9.8 (m/s2)

# Variable for the multi-sensor object
m_sense = None

def init_sensor():
    global m_sense
    i2c = machine.I2C(0,
                  scl=machine.Pin(5),
                  sda=machine.Pin(4))
    m_sense = IMU(i2c)
    m_sense.accelerometer_init(IMU.ACCELEROMETER_FREQ_13HZ, IMU.ACCELEROMETER_SCALE_2G) # initialize accelerometer defining frequency and scale
    time.sleep(1)
    
def servo_dir_speed_calc(servo, input_acc):
   
    
    pwm_zero= 1500000
    pwm_input = int(pwm_zero + (input_acc/9.8*100000))

    servo.duty_ns(pwm_input)
    time.sleep(0.05)


def main():
    init_sensor()
    servo = PWM(Pin(22))
    servo.freq(50)
    
    
    while True:
        acc_raw = m_sense.accelerometer_raw_data()
        accZ = acc_raw.get("z") * SENSITIVITY_acc
        if (accZ > 9.8):
            accZ = 9.8
        if (accZ < -9.8):
            accZ = -9.8
        print(f"Ax: {accZ:.2f} m/s2")
        
        servo_dir_speed_calc(servo, accZ)
        time.sleep(0.1)
        

if __name__ == "__main__":
    # Run the main function
    main()