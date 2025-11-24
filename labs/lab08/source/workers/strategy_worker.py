import threading
from threading import Thread
from typing import List

from ..strategy.strategy import DistanceMeasuring, SensorStrategy


class MeasuringWorker(Thread):
    __strategies: List[SensorStrategy] = []

    def __init__(self, name, strategies, app, interval=0):
        super().__init__(name=name)
        self.__strategies = strategies
        self.should_close = threading.Event()
        self.interval = interval
        self.app = app

    def run(self):
        while not self.should_close.isSet():
            self.should_close.wait(self.interval)
            for strategy in self.__strategies:
                if isinstance(strategy, DistanceMeasuring):
                    try:
                        strategy.measure_distance()
                    except:
                        self.app.quit()
                        raise
        print("closing " + self.name)
