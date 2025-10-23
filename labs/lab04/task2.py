#!/usr/bin/env python3

import easygopigo3 as go
import time


def main():
    # Creates an EasyGoPiGo3 object
    myRobot = go.EasyGoPiGo3() 

    # Sets the speed of the motor to 500 the range is 1-1000
    # , so it will be a medium velocity
    myRobot.set_speed(500) 
    
    # Moves the robot forward
    myRobot.forward()
    
    # Stops the execution of the code for 1 second
    time.sleep(1)
    
    # Moves the robot to the right
    myRobot.right()
    
    # Stops the execution of the code for 0.5 seconds
    time.sleep(0.5)
    
    # Moves the robot backwards
    myRobot.backward()
    
    # Stops the execution of the code for 1 second
    time.sleep(1)
    
    # Stops the robot, setting the speed of its motors to 0
    myRobot.stop()
    
    # Rotates 90 degrees on a 5 cm radius circle
    myRobot.orbit(90, 5)
    
    # Rotates 90 degrees on the other direction on a 5 cm radius circle
    myRobot.orbit(-90, 5)
    
    # Stops the robot, setting the speed of its motors to 0
    myRobot.stop()


if __name__ == "__main__":
    main()
