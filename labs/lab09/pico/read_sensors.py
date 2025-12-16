from machine import Pin
import utime
import json

# Pin definitions
pin_nr_ultrasonic_echo = 0
pin_nr_ultrasonic_trigger = 1
light_sensor_pin_numbers = [2, 3, 4, 5, 6]
led = Pin(25, Pin.OUT)

# As ultrasonic sensors on different robots would interfere with each
# other when measuring at the exact same time, it is needed to limit
# how fast it is being measured. This variable controls the interval
# between subsequent ultrasonic measurements.
ultrasonic_measurement_interval = 300

speed_of_sound = 0.343
delay = 60


def get_ultrasonic_reading(timeout=100, default_value = None):
    measurement_start_time = utime.ticks_ms()

    # Ensure that the trigger pin is low when starting a measurement
    pin_ultrasonic_trigger.low()
    utime.sleep_us(2)

    # Wait for the echo pin to go low
    while pin_ultrasonic_echo.value() != 0:
        if utime.ticks_ms() - measurement_start_time > timeout:
            return default_value # Return if timeout occurs

    # Generate the trigger impulse
    pin_ultrasonic_trigger.high()
    utime.sleep_us(delay)
    pin_ultrasonic_trigger.low()

    # Wait for the echo pin to go high
    while pin_ultrasonic_echo.value() == 0:
        if utime.ticks_ms() - measurement_start_time > timeout:
            return default_value # Return if timeout occurs
    signal_rise = utime.ticks_us()

    # Wait for the echo pin to go back low
    while pin_ultrasonic_echo.value() == 1:
        if utime.ticks_ms() - measurement_start_time > timeout:
            return default_value # Return if timeout occurs
    signal_fall = utime.ticks_us()

    # Calculate the time difference
    duration = signal_fall - signal_rise

    return duration

def get_distance_in_mm():
    duration = get_ultrasonic_reading()

    # Make sure previous function didn't time out
    if duration == None:
        return None

    # Calculate the distance using the time difference measured by the ultrasonic sensor
    distance_from_object_in_mm = speed_of_sound*(duration/2)

    if distance_from_object_in_mm > 4000:
        return None

    return int(distance_from_object_in_mm)

def main():
    # Initialize pins
    global pin_ultrasonic_echo, pin_ultrasonic_trigger
    pin_ultrasonic_echo = Pin(pin_nr_ultrasonic_echo, Pin.IN)
    pin_ultrasonic_trigger = Pin(pin_nr_ultrasonic_trigger, Pin.OUT)
    light_sensor_pins = [Pin(pin_nr, Pin.IN) for pin_nr in light_sensor_pin_numbers]

    last_ultrasonic_measurement_time = utime.ticks_ms()
    while True:
        measurements = {}

        # Measure the light sensor states
        for i, pin in enumerate(light_sensor_pins):
            measurements[f"ls{i+1}"] = pin.value()

        # If the timing is right, print the ultrasonic sensor value too
        current_time = utime.ticks_ms()
        if current_time - last_ultrasonic_measurement_time > ultrasonic_measurement_interval:
            last_ultrasonic_measurement_time = current_time
            measurements["us"] = get_distance_in_mm()

            led.toggle()

        # Encode the measurements as a JSON formatted string and print it
        print(json.dumps(measurements))

        # Limit the responses frequency
        utime.sleep(0.1)


if __name__ == "__main__":
    main()
