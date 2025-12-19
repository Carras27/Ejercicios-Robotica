import numpy as np
TASK_NUMBER = 4 # Update this value in the beginning of each task!


####################################################
# Task 1: Calculate velocity for different sensors #
####################################################
def calculate_velocity(position1, time1, position2, time2):
    """
    Calculate the velocity based on two positions and
    the times at which these positions were measured.
    :param position1: A floating point number representing the position of the robot at time1
    :param time1: A floating point number representing the time at which position1 was measured
    :param position2: A floating point number representing the position of the robot at time2
    :param time2: A floating point number representing the time at which position2 was measured
    :return: The velocity calculated from the two positions
    """
    if time2 == time1:
        return 0.0  

    velocity = (position2 - position1) / (time2 - time1)
    return velocity


#####################################
# Task 2: Live encoder adjustment   #
#####################################
MARKER_DISTANCES = [1800, 1600, 1300, 900, 680, 440, 220, 2000]
last_marker_index = None
encoder_offset = 0.0
def measure_with_encoders_enhanced(robot, current_marker_index):
    """
    Calculate the distance to the end of the track using encoders and when the
    robot moves to the next marker remove any drift accumulated by the encoders.
    :param robot: The same gopigo robot object that you have used in previous labs
    :param current_marker_index: The index of the marker that the robot is currently
                                 on, it is the same value as the one returned by
                                 check_markers(marker_sensor_value, current_marker_index)
                                 function that you implemented in lab08
    :return: The distance from the wall, measured with the combination of encoders and markers
    """
    
    global last_marker_index, encoder_offset

    encoder_value = robot.read_encoders_average()

    if last_marker_index is None:
        last_marker_index = current_marker_index
        encoder_offset = encoder_value
        return MARKER_DISTANCES[current_marker_index]

    if current_marker_index != last_marker_index:
        encoder_offset = encoder_value
        last_marker_index = current_marker_index
        return MARKER_DISTANCES[current_marker_index]

    delta = encoder_value - encoder_offset
    distance = MARKER_DISTANCES[current_marker_index] - delta*10

    last_encoder_value = encoder_value
    return distance


############################################
# Task 3: Implement complementary filter   #
############################################
ALPHA = 0.1   # ultrasonic
BETA = 0.9  # encoder

prev_pos = None
prev_enc = 0
def complementary_filter(us_pos, enc_pos):
    """
    Implement the complementary filter.
    :param us_pos: The latest position measurement from the ultrasonic sensor,
                   this is the value from measure_with_ultrasonic(raspberry_pico)
                   function implemented in lab08
    :param enc_pos: The latest position measurement from the encoders,
                    this is the value from measure_with_encoders(robot)
                    function implemented in lab08
    :return: The updated position estimate from the complementary filter
    """
    
    global prev_pos, prev_enc

    if prev_pos is None:
        prev_pos = us_pos
        return prev_pos

    new_pos = ALPHA * us_pos + BETA * (prev_pos + (enc_pos - prev_enc))
    prev_pos = new_pos
    prev_enc = enc_pos
    return new_pos


##############################################
#           Task 4: Kalman Filter            #
# The following code blocks should be edited #
#    while solving the Kalman filter task.   #
##############################################

# A class for performing operations with Gaussians
class Gaussian:
    def __init__(self, mu, sigma):
        # Initializes a Gaussian with given mu and sigma values
        self.mu = mu
        self.sigma = sigma

    def __repr__(self):
        # Allows the gaussian to be displayed as a string
        return f"Gaussian(mu={self.mu}, sigma={self.sigma})"

    #################################################
    # Task 4.2: Implement addition of two Gaussians #
    #################################################
    def __add__(self, other: 'Gaussian'):
        """
        Add two gaussians.
        :param self: The previous location estimate gaussian
        :param other: The gaussian to add
        :return: The sum of the two gaussians (which is also a gaussian)
        """
        res_sigma = ((self.sigma*self.sigma) + (other.sigma*other.sigma))**0.5
        res_mu = self.mu + other.mu
        return Gaussian(res_mu, res_sigma)
    

    #######################################################
    # Task 4.3: Implement multiplication of two Gaussians #
    #######################################################
    def __mul__(self, other: 'Gaussian'):
        """
        Multiply two gaussians.
        :param self: The previous location estimate gaussian
        :param other: The gaussian to multiply
        :return: The product of the two gaussians (which is also a gaussian)
        """
        
        result_mu = (self.mu* (other.sigma**2) + other.mu*(self.sigma**2)) / (self.sigma**2 + other.sigma**2)
        result_sigma = (1/((1/(self.sigma**2)) + (1/(other.sigma**2))))**0.5
        return Gaussian(result_mu, result_sigma)


# A Kalman filter class
class Kalman:
    def __init__(self, initial_gaussian: Gaussian):
        # Initializes a Kalman filter with the initial state given as an input
        self.filtered_result = initial_gaussian

    def __repr__(self):
        # Allows the Kalman filter to be displayed as a string
        return f"Kalman({self.filtered_result})"

    
    ########################################
    # Task 4.2: Implement the predict step #
    ########################################
    def predict(self, measurement: Gaussian):
        """
        Kalman filter predict step.
        :param self: The kalman filter instance
        :param measurement: The measurement to predict upon
        :return: The new position estimate
        """
        self.filtered_result = self.filtered_result + measurement
        return self.filtered_result.mu

    #######################################
    # Task 4.3: Implement the update step #
    #######################################
    def update(self, measurement: Gaussian):
        """
        Kalman filter update step.
        :param self: The kalman filter instance
        :param measurement: The measurement to update upon
        :return: The new position estimate
        """
        self.filtered_result = self.filtered_result * measurement
        return self.filtered_result.mu

# Global variables for holding the encoder difference and camera Gaussians
# and the Kalman class object for use in other files
# DO NOT CHANGE THE NAMES OF THESE VARIABLES!
camera_gaussian = Gaussian(0, 70)
encoder_diff_gaussian = Gaussian(0, 5)
kalman_filter = Kalman(None)
previous_enc = 0
def on_encoder_measurement(enc_pos):
    """
    This function is called every time the robot's encoders
    receive a new reading. Do Kalman prediction here.
    :param enc_pos: The latest position measurement from the encoders
    :return: The updated position estimate from the Kalman filter or None if the estimate should not change
    """
    global previous_enc
    delta = enc_pos - previous_enc
    previous_enc = enc_pos
    encoder_diff_gaussian.mu = delta
    if (kalman_filter.filtered_result != None):
        result = kalman_filter.predict(encoder_diff_gaussian)
    else:
        result = None
    
    return result
# N = 200
# data = []
initial_value = 0
def on_camera_measurement(cam_pos):
    """
    This function is called every time the robot calculates a new
    position estimate from the camera image. Do Kalman update here.
    :param cam_pos: The latest position estimate based on the image from the camera
    :return: The updated position estimate from the Kalman filter or None if the estimate should not change
    """
#     data.append(cam_pos)
# 
#     if len(data) > N:
#         data.pop(0)
#     
#     sigma = np.std(data) # around 70
#     print("std: ", sigma)
   # print("pos: ", cam_pos)
    global initial_value
   
    if (cam_pos != None and cam_pos > 100 and cam_pos < 1900 ):
        if initial_value == 0:
            initial_value = cam_pos
            camera_gaussian.mu = initial_value
            kalman_filter.filtered_result = camera_gaussian
        else:
            camera_gaussian.mu = cam_pos
            return kalman_filter.update(camera_gaussian)
    return 
