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
    init_sensor()
    servo = PWM(Pin(22))
    servo.freq(50)
    
    
    while True:
        acc_raw = m_sense.accelerometer_raw_data()
        accX = acc_raw.get("x") * SENSITIVITY_acc
        print(f"Ax: {accX:.2f} m/s2")
        
        if (accX >= 0):
            turn_servo_deg(servo, 120)
            time.sleep(1)
        else:
            turn_servo_deg(servo, 45)
            time.sleep(1)

if __name__ == "__main__":
    # Run the main function
    main()