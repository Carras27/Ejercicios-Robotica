#!/usr/bin/env python3

import sys
import numpy as np
import scipy.optimize as opt
from PyQt5.QtWidgets import QApplication, QMainWindow
import pyqtgraph as pg

# Fill the lists with the data you measured
X = [56, 65, 79, 114, 151, 233, 466]  # Size [px]
Y = [1800, 1600, 1300, 900, 680, 440, 220]  # Distance [mm]


def blob_size_to_distance(blob_size, a, b):
    """
    TASK: The cost function which parameters we are looking for, replace with correct function
    """

    dist = a / blob_size - b

    return dist


def main():
    # The curve fitting happens here
    optimized_parameters, pcov = opt.curve_fit(
        blob_size_to_distance,
        X,
        Y,
        bounds=([0, 0], [1_000_000, 1_000_000])
    )

    print(optimized_parameters)
    a = optimized_parameters[0]
    b = optimized_parameters[1]

    print("Optimized parameters:")
    print("  a = " + str(a))
    print("  b = " + str(b))

    # Calculate points with the optimized parameters
    x_data_fit = np.linspace(min(X), max(X), 100)
    y_data_fit = blob_size_to_distance(x_data_fit, *optimized_parameters)

    # Create plot
    app = QApplication(sys.argv)
    plot_widget = pg.plot(title="Blob Size to Distance Fit")
    plot_widget.setLabel('left', "Distance (mm)")
    plot_widget.setLabel('bottom', "Blob Size (px)")
    legend = plot_widget.addLegend()
    legend.setOffset([400, 20])

    # Plot measured data
    plot_widget.plot(X, Y, pen=None, symbol='o', symbolBrush='b', name="Measured Data")
    plot_widget.plot(x_data_fit, y_data_fit, pen=pg.mkPen(color='r', width=2), name="Fitted Data")

    # Show the graph
    plot_widget.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
