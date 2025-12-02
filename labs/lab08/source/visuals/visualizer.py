import os
import sys
import time
import cv2
import numpy as np
import pyqtgraph as pg
from scipy import stats
from PyQt5.QtCore import QTimer
from pyqtgraph.Qt import QtCore
from pyqtgraph.Qt import QtGui
from ..helper.current_state import CurrentState


# plot measured distances at fixed interval
class Visualizer:
    UPDATE_INTERVAL = 200  # ms, time between graph points, map is updated slower
    MAX_DISTANCE = 1800 # Used as a default starting distance from wall
    MAP_UPDATE_EVERY = 5

    # Spacing the different tracks on the map image.
    US_Y = 150
    ENCODERS_Y = 120
    ENCODERS_ENHANCED_Y = 90
    CAMERA_Y = 90
    COMPL_Y = 90
    US_AVG_Y = 60
    KALMAN_Y = 150

    # Colors used for lines, points and Kalman curves
    BACKGROUND_COLOR="#303030"
    US_COLOR = "#ff0000"
    ENC_COLOR = "#00ff00"
    CAMERA_COLOR="#bb83fc"
    ENC_ENHANCED_COLOR = "#0000ff"
    US_AVG_COLOR = "#ffff00"
    COMPLEMENTARY_COLOR = "#99dd00"
    KALMAN_COLOR = "#ffff00"

    def enable_plots_based_on_task(self, task):
        # Enabling plots. Distance plot is always shown
        self.show_velocities = task in [1, 3, 4]
        self.show_time_distance = task in [2, 3, 4]
        self.show_kalman = task in [4]

        # Enabling lines (curves) on plots
        self.show_ultrasonic = task in [-1, 0, 1, 3]
        self.show_encoders = task in [-1, 0, 1, 2, 3, 4]
        self.show_camera = task in [-1, 0, 1, 4]

        self.show_ultrasonic_avg = task in [-1]
        self.show_encoders_enhanced = task in [2]
        self.show_complementary = task in [3]

        # Used in extra task
        self.show_generated_map = task in [-1]


    def __init__(self, app, task_number=-1):
        self.app = app
        self.win_distance = pg.GraphicsLayoutWidget()
        self.win_distance.setBackground(self.BACKGROUND_COLOR)
        self.start_time = time.time()
        self.draw_counter = 0

        self.draw_update_timer = QTimer()
        self.draw_update_timer.timeout.connect(self.draw)
        self.current_state = CurrentState()

        self.enable_plots_based_on_task(task_number)

        self.win_generated_map = None # Window created only when map image found.

        # Create a window for plotting
        self.win_distance.setWindowTitle('Distance Plotter')
        if self.show_kalman:
            self.win_distance.resize(1024, 640)
        else:
            self.win_distance.resize(1024, 320)
        distance_plot = self.win_distance.addPlot()
        distance_plot.setLabel('top', "Distance (mm)")
        distance_plot.setXRange(0, self.MAX_DISTANCE)
        distance_plot.hideAxis('left')
        distance_plot.hideAxis('top')
        distance_plot.setAspectLocked()
        distance_plot.addLegend(offset=(800, 20), labelTextColor=[0,0,0,255], verSpacing=-10, labelTextSize='10pt')
        self.distance_plot = distance_plot

        # Initialize curves for each sensor
        if self.show_ultrasonic:
            self.curve_us = distance_plot.plot([self.MAX_DISTANCE], [self.US_Y],
                                    pen=pg.mkPen(width=3, color=self.US_COLOR),
                                    symbol='o', symbolBrush=self.US_COLOR, symbolSize=10,
                                    name='Ultrasonic')
        if self.show_encoders:
            self.curve_enc = distance_plot.plot([self.MAX_DISTANCE], [self.ENCODERS_Y],
                                    pen=pg.mkPen(width=3, color=self.ENC_COLOR),
                                    symbol='o', symbolBrush=self.ENC_COLOR, symbolSize=10,
                                    name='Encoders')
        if self.show_ultrasonic_avg:
            self.curve_us_avg = distance_plot.plot([self.MAX_DISTANCE], [self.US_AVG_Y],
                                    pen=pg.mkPen(width=3, color=self.US_AVG_COLOR),
                                    symbol='o', symbolBrush=self.US_AVG_COLOR, symbolSize=10,
                                    name='Averaged ultrasonic')
        if self.show_encoders_enhanced:
            self.curve_enc_enhanced = distance_plot.plot([self.MAX_DISTANCE], [self.ENCODERS_ENHANCED_Y],
                                    pen=pg.mkPen(width=3, color=self.ENC_ENHANCED_COLOR),
                                    symbol='o', symbolBrush=self.ENC_ENHANCED_COLOR,symbolSize=10,
                                    name='Enc. + markers')
        if self.show_camera:
            self.curve_cam = distance_plot.plot([self.MAX_DISTANCE], [self.CAMERA_Y],
                                    pen=pg.mkPen(width=3, color=self.CAMERA_COLOR),
                                    symbol='o', symbolBrush=self.CAMERA_COLOR,symbolSize=10,
                                    name='Camera')
        if self.show_complementary:
            self.curve_compl = distance_plot.plot([self.MAX_DISTANCE], [self.COMPL_Y],
                                    pen=pg.mkPen(width=3, color=self.COMPLEMENTARY_COLOR),
                                    symbol='o', symbolBrush=self.COMPLEMENTARY_COLOR,
                                    symbolSize=10, name='Complementary')
        if self.show_kalman:
            self.curve_kalman = distance_plot.plot([self.MAX_DISTANCE], [self.KALMAN_Y],
                                    pen=pg.mkPen(width=3, color=self.KALMAN_COLOR),
                                    symbol='o', symbolBrush=self.KALMAN_COLOR,
                                    symbolSize=10, name='Kalman')

        # Load a background image of a track
        map_filename = f"{os.path.dirname(__file__)}/map.png"
        img_arr = np.asarray(cv2.cvtColor(cv2.imread(map_filename), cv2.COLOR_BGR2RGB))
        img_item = pg.ImageItem(np.rot90(img_arr, -1))

        transform = QtGui.QTransform().scale(1.37, 1.37)
        img_item.setTransform(transform)
        img_item.setZValue(-100)
        distance_plot.addItem(img_item)

        # Create an extra window for velocities and time-distance plot.
        if self.show_velocities or self.show_time_distance:
            self.win_velocity = pg.GraphicsLayoutWidget(show = True)
            self.win_velocity.setBackground(self.BACKGROUND_COLOR)
            if self.show_velocities and self.show_time_distance:
                self.win_velocity.setWindowTitle('Velocity and Time-Distance Plotter')
                self.win_velocity.resize(640, 640)
            elif self.show_velocities:
                self.win_velocity.setWindowTitle('Velocity Plotter')
                self.win_velocity.resize(640, 320)
            else:
                self.win_velocity.setWindowTitle('Time-Distance Plotter')
                self.win_velocity.resize(640, 320)

        # Create a plot for visualizing velocities according to different sensors
        if self.show_velocities:
            # Create the plot background
            velocity_plot = self.win_velocity.addPlot()
            velocity_plot.setLabel('left', "Velocity (mm/s)")
            velocity_plot.setLabel('bottom', "Time (s)")
            velocity_plot.addLegend()
            velocity_plot.setYRange(-200, 200)
            self.velocity_plot = velocity_plot

            # Initialize velocity curves for each sensor
            VEL_INIT_X = []
            VEL_INIT_Y = []
            if self.show_ultrasonic:
                self.curve_us_vel = velocity_plot.plot(VEL_INIT_X[:], VEL_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.US_COLOR),
                                            name='Ultrasonic')
            if self.show_encoders:
                self.curve_enc_vel = velocity_plot.plot(VEL_INIT_X[:], VEL_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.ENC_COLOR),
                                            name='Encoders')
            if self.show_camera:
                self.curve_cam_vel = velocity_plot.plot(VEL_INIT_X[:], VEL_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.CAMERA_COLOR),
                                            name='Camera')
            if self.show_complementary:
                self.curve_compl_vel = velocity_plot.plot(VEL_INIT_X[:], VEL_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.COMPLEMENTARY_COLOR),
                                            name='Complementary')
            if self.show_kalman:
                self.curve_kalman_vel = velocity_plot.plot(VEL_INIT_X[:], VEL_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.KALMAN_COLOR),
                                            name='Kalman')

        # Create a plot for visualizing time-distance history according to different sensors
        if self.show_time_distance:
            # Create the plot background
            self.win_velocity.nextRow()
            time_distance_plot = self.win_velocity.addPlot()
            time_distance_plot.setLabel('left', "Distance from wall (mm)")
            time_distance_plot.setLabel('bottom', "Time (s)")
            time_distance_plot.addLegend()
            time_distance_plot.setYRange(0, 2000)
            self.time_distance_plot = time_distance_plot

            # Initialize velocity curves for each sensor
            TD_INIT_X = np.array([]) #list(reversed([ -x*0.1 for x in range(100) ]))
            TD_INIT_Y = np.array([]) #[0]*100
            if self.show_ultrasonic:
                self.curve_us_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.US_COLOR),
                                            name='Ultrasonic')
            if self.show_encoders:
                self.curve_enc_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.ENC_COLOR),
                                            name='Encoders')
            if self.show_encoders_enhanced:
                self.curve_enc_enhanced_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.ENC_ENHANCED_COLOR),
                                            name='Enc. + markers')
            if self.show_camera:
                self.curve_cam_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.CAMERA_COLOR),
                                            name='Camera')
            if self.show_complementary:
                self.curve_compl_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.COMPLEMENTARY_COLOR),
                                            name='Complementary')
            if self.show_kalman:
                self.curve_kalman_td = time_distance_plot.plot(TD_INIT_X[:], TD_INIT_Y[:],
                                            pen=pg.mkPen(width=1, color=self.KALMAN_COLOR),
                                            name='Kalman')

        # Create a plot for visualizing Kalman filter behaviour
        if self.show_kalman:
            # Create the plot background
            self.win_distance.nextRow()
            kalman_plot = self.win_distance.addPlot()
            kalman_plot.setXLink(self.distance_plot)
            kalman_plot.setYRange(0, 0.03)
            kalman_plot.hideAxis('left')
            kalman_plot.addLegend()

            # Initialize all Gaussian curves
            gaussian_names_and_colours = [
                    ("Camera", self.CAMERA_COLOR),
                    ("Encoders (delta)", self.ENC_COLOR),
                    ("Filtered result", self.KALMAN_COLOR)
                ]
            self.gaussian_curves = {}
            for name, color in gaussian_names_and_colours:
                pen = pg.mkPen(width=1, color=color,
                               style=QtCore.Qt.DashLine if "(delta)" in name else QtCore.Qt.SolidLine)
                self.gaussian_curves[name] = kalman_plot.plot([], [],
                                            pen=pen,
                                            name=name)


    def draw(self):
        # Update the graphs only when the values are valid
        if self.show_ultrasonic and self.current_state.get_ultrasonic_distance() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_us, self.current_state.get_ultrasonic_distance(), self.US_Y)
            if self.show_velocities:
                self._update_line_x_time(self.curve_us_vel, self.current_state.sensor_fusion['us_velocity'])
            if self.show_time_distance:
                self._update_line_x_time(self.curve_us_td, self.current_state.get_ultrasonic_distance())

        if self.show_encoders and self.current_state.get_encoders_distance() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_enc, self.current_state.get_encoders_distance(), self.ENCODERS_Y)
            if self.show_velocities:
                self._update_line_x_time(self.curve_enc_vel, self.current_state.sensor_fusion['enc_velocity'])
            if self.show_time_distance:
                self._update_line_x_time(self.curve_enc_td, self.current_state.get_encoders_distance())

        if self.show_ultrasonic_avg and self.current_state.get_ultrasonic_averaged_distance() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_us_avg, self.current_state.get_ultrasonic_averaged_distance(), self.US_AVG_Y)

        if self.show_encoders_enhanced and self.current_state.get_encoders_enhanced_distance() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_enc_enhanced, self.current_state.get_encoders_enhanced_distance(), self.ENCODERS_ENHANCED_Y)
            if self.show_time_distance:
                self._update_line_x_time(self.curve_enc_enhanced_td, self.current_state.get_encoders_enhanced_distance())

        if self.show_camera and self.current_state.get_camera_distance() is not None and self.current_state.get_camera_distance() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_cam, self.current_state.get_camera_distance(), self.CAMERA_Y)
            if self.show_velocities:
                self._update_line_x_time(self.curve_cam_vel, self.current_state.sensor_fusion['cam_velocity'])
            if self.show_time_distance:
                self._update_line_x_time(self.curve_cam_td, self.current_state.get_camera_distance())

        if self.show_complementary and self.current_state.get_complementary() >= 0:
            if not self.draw_counter:
                self._update_line_x_y(self.curve_compl ,self.current_state.get_complementary(), self.COMPL_Y)
            if self.show_velocities:
                self._update_line_x_time(self.curve_compl_vel, self.current_state.get_complementary_velocity())
            if self.show_time_distance:
                self._update_line_x_time(self.curve_compl_td, self.current_state.get_complementary())

        if self.show_kalman:
            kalman_estimate = self.current_state.get_kalman()
            if kalman_estimate is not None and kalman_estimate >= 0 and not self.draw_counter:
                self._update_line_x_y(self.curve_kalman, kalman_estimate, self.KALMAN_Y)
            if self.show_velocities:
                self._update_line_x_time(self.curve_kalman_vel, self.current_state.get_kalman_velocity())
            if self.show_time_distance:
                self._update_line_x_time(self.curve_kalman_td, self.current_state.get_kalman())

            self._plot_gaussian(self.current_state.get_cam_gaussian(), "Camera")
            self._plot_gaussian(self.current_state.get_enc_gaussian(), "Encoders (delta)")
            self._plot_gaussian(self.current_state.get_kalman_result_gaussian(), "Filtered result")

        if self.show_generated_map and self.current_state.get_generated_map_image() is not None:
            if self.win_generated_map is not None:
                self._update_generated_map(self.current_state.get_generated_map_image())
            else:
                self._create_generated_map_window(self.current_state.get_generated_map_image())

        # For updating the discrete map only on every N-th iteration.
        self.draw_counter += 1
        self.draw_counter = self.draw_counter % self.MAP_UPDATE_EVERY


    def _update_line_x_y(self, curve_item, new_x, new_y):
        x, y = curve_item.xData, curve_item.yData
        if x is None or y is None:
            x, y = np.array([]), np.array([])
        x = np.append(x, new_x)
        y = np.append(y, new_y)
        curve_item.setData(x, y)


    def _update_line_x_time(self, curve_item, new_value):
        x, y = curve_item.xData, curve_item.yData
        if x is None or y is None:
            x, y = np.array([]), np.array([])
        newest_time = time.time() - self.start_time
        x = np.append(x, newest_time)
        y = np.append(y, new_value)
        curve_item.setData(x, y)


    # Plots Gaussian with given mu, sigma and name
    def _plot_gaussian(self, gaussian, name):
        if gaussian:
            x = np.arange(-100,2000)
            y = stats.norm.pdf(x, gaussian.mu, gaussian.sigma)
            self.gaussian_curves[name].setData(x, y)


    # Create window for extra task
    def _create_generated_map_window(self, map_image):
        self.win_generated_map = pg.GraphicsLayoutWidget(show = True)
        self.win_generated_map.setBackground(self.BACKGROUND_COLOR)
        self.win_generated_map.setWindowTitle('Mapper')
        self.win_generated_map.resize(1024, 320)

        self.generated_map_plot = self.win_generated_map.addPlot()
        self.generated_map_plot.setLabel('top', "Distance (mm)")
        self.generated_map_plot.setXRange(0, self.MAX_DISTANCE)
        self.generated_map_plot.hideAxis('left')
        self.generated_map_plot.hideAxis('top')
        self.generated_map_plot.setAspectLocked()

        img_arr = np.asarray(cv2.cvtColor(map_image, cv2.COLOR_BGR2RGB))
        self.generated_map_img_item = pg.ImageItem(np.rot90(img_arr, -1))

        transform = QtGui.QTransform().scale(1.37, 1.37)
        self.generated_map_img_item.setTransform(transform)
        self.generated_map_img_item.setZValue(-100)
        self.generated_map_plot.addItem(self.generated_map_img_item)


    # Update map image for extra task
    def _update_generated_map(self, map_image):
        img_arr = np.asarray(cv2.cvtColor(map_image, cv2.COLOR_BGR2RGB))
        self.generated_map_img_item.setImage(img_arr)


    def start(self):
        if (sys.flags.interactive != 1) or not hasattr(QtCore, 'PYQT_VERSION'):
            self.draw_update_timer.start(self.UPDATE_INTERVAL)
            self.win_distance.show()
            self.app.exec_()
        else:
            raise Exception("Visualization application did not start!")
