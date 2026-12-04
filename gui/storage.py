import os
import pyqtgraph as pg
import pyqtgraph.exporters
from PyQt6 import QtCore

def csv_filename():
    base_name = "recorded_data"
    i = 1
    while True:
        filename = f"{base_name}_{i:03d}.csv"
        if not os.path.exists(filename):
            return filename
        i += 1

def save_image(plot):
    filename = f"img_{QtCore.QDateTime.currentDateTime().toString('hhmmss')}.png"
    exporter = pg.exporters.ImageExporter(plot)
    exporter.parameters()['width'] = 1000
    exporter.export(filename)
    print(f"Saved: {filename}")