from ..solutions import distance_measuring
from .strategy import DistanceMeasuring, SensorStrategy


class EncoderStrategy(SensorStrategy, DistanceMeasuring):
    def __init__(self):
        super().__init__("encoders")
        self.__gopigo = self.currentState.get_gopigo()

    def measure_distance(self):
        try:
            self.currentState.update_encoders_distance(distance_measuring.measure_with_encoders(self.__gopigo))
        except Exception as e:
            print(f'\nError occurred in the encoders logic with the message: {e}\n')
            raise Exception(f'Error in the encoders logic') from e
