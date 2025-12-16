from ..solutions import distance_measuring
from .strategy import DistanceMeasuring, SensorStrategy


class CameraStrategy(SensorStrategy, DistanceMeasuring):
    def __init__(self):
        super().__init__("camera")
        self.__camera = distance_measuring.init_camera(self.currentState.get_camera())

    def measure_distance(self):
        try:
            self.currentState.update_camera_distance(distance_measuring.measure_with_camera(self.__camera))
        except Exception as e:
            print(f'\nError occurred in the camera logic with the message: {e}\n')
            raise Exception(f'Error in the camera logic') from e

