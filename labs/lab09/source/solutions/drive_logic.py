from ..helper.current_state import CurrentState
import cv2

# Feel free to add variables and helper functions to this file.
# Do NOT rename or remove the given functions!
previous_state = 0

raspberry_pico = CurrentState().get_raspberry_pico()  # Use this object to access sensor values from the raspberry pico, see example in drive loop
robot = CurrentState().get_gopigo()  # This is the same gopigo robot object that you have used in previous labs

# Fill this list with marker distances and use it to check them. The furthest marker has index 0.
marker_distances = [1800, 1600, 1300, 900, 680, 440, 220]


def follow_line(should_close):
    # Do NOT rename or remove this function!
    robot.reset_encoders()
    robot.set_speed(100)  # feel free to change this

    while not should_close.isSet():
        line_sensor_values = raspberry_pico.get_line_sensor_dict()  # This returns you the current values of line sensors as python dict
        current_marker_index = CurrentState().get_current_marker_index()  # Use this to get the current marker index
        #print(line_sensor_values)  # So you can see the whole dict to find the keys
        #print(line_sensor_values["IR_RIGHT"])  # This is how to access one line sensor value
        #print(current_marker_index)  # Prints -1 since no marker detection has been implemented

        # Add your line following logic here
        middle = line_sensor_values["IR_MID"]
        left = line_sensor_values["IR_MID_LEFT"]
        leftmost = line_sensor_values["IR_LEFT"]
        right = line_sensor_values["IR_MID_RIGHT"]
        rightmost = line_sensor_values["IR_RIGHT"]
        if current_marker_index==6 :
            robot.stop()
        else:
            if not middle :
                robot.forward()
            elif not right:
                robot.right()
            elif not left:
                robot.left()
            else:
                robot.forward()

        should_close.wait(0.02)


def check_markers(marker_sensor_value, current_marker_index):
    """
    Do NOT rename or remove this function!
    Use the line sensor connected to the Raspberry Pi Pico to detect markers next to the line.
    If a new marker is detected then print the distance from it to the wall.
    :param marker_sensor_value: line sensors right most sensor value that you use for marker detection
    :param current_marker_index: index of current marker
    :return: current_marker_index if no new marker detected or index of new marker
    """
    rightmost = marker_sensor_value
    global previous_state
    if previous_state == 1 and rightmost == 0:
        current_marker_index += 1
        CurrentState.set_current_marker_index(CurrentState, current_marker_index)
        distance = marker_distances[current_marker_index]
        print(f"{current_marker_index + 1} markers detected")
        print(f"Distance to wall: {distance} mm")
        
        
    previous_state = rightmost
    
    
    
    
        
    
    
    return current_marker_index

