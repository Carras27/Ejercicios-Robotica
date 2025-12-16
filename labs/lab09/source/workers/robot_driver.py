import threading
from threading import Thread

from ..solutions.drive_logic import follow_line


class Driver(Thread):
    def __init__(self, app):
        super().__init__(name="driver")
        self.should_close = threading.Event()
        self.app = app

    def run(self):
        try:
            follow_line(self.should_close)
        except Exception as e:
            print(f'\nError occurred in the driving logic with the message: {e}\n')
            self.app.quit()
            raise
        print("closing " + self.name)
