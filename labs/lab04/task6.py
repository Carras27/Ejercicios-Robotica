#!/usr/bin/env python3

import easygopigo3 as go
import time

myRobot = go.EasyGoPiGo3()

def main():
    time.sleep(10)
    myRobot.set_speed(400) # 40% of the maximum speed (1000)
    
    myRobot.forward()
    myRobot.blinker_on(0) # left 
    myRobot.blinker_on(1) # right     
    time.sleep(4)
    
    
    myRobot.blinker_off(0) # left 
    myRobot.orbit(270, 30)
    myRobot.stop()
    
    
    myRobot.blinker_on(0) # left
    myRobot.blinker_off(1) # right     
    myRobot.orbit(-120, 0)
    
    
    myRobot.blinker_on(0) # left 
    myRobot.blinker_on(1) # right 
    myRobot.forward()    
    time.sleep(5)
    
    
#     myRobot.stop()
#     myRobot.blinker_off(1) # left     
#     myRobot.orbit(120, 0)
    
#     myRobot.blinker_on(0) # left 
#     myRobot.blinker_on(1) # right    
#     myRobot.forward() 
#     time.sleep(2)       
    myRobot.stop()
    myRobot.blinker_off(0) # left 
    myRobot.blinker_off(1) # right
    
if __name__ == "__main__":
    main() 
