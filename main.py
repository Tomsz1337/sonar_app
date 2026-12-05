import socket
import struct
import numpy as np
import csv
import os
import pyqtgraph as pg
import pyqtgraph.exporters
from PyQt6 import QtCore, QtWidgets
from scipy.signal import medfilt

from gui import plot_func, storage, controls
from gui.transport import TransportUDP
import protocol

# =========================
# CONFIG PARAMS
# =========================
TX_IP = "192.168.4.1"
RX_IP = "0.0.0.0"
UDP_PORT = 5005

NUM_SAMPLES = 1000      
MAX_COLS = 300          
SPEED_OF_SOUND = 1480  
SAMPLE_TIME = 20e-6
SAMPLE_RESOLUTION = (SPEED_OF_SOUND * SAMPLE_TIME) / 2 

COLOR_LEVEL_MIN = 0
COLOR_LEVEL_MAX = 2000

# =========================
# DATA INIT
# =========================
data = np.zeros((NUM_SAMPLES, MAX_COLS), dtype=np.uint16)
seq = 0
transport = TransportUDP(TX_IP, RX_IP, UDP_PORT)
rx = protocol.Reassembler()
# =========================
# UPDATE LOOP
# =========================
def update():
    global data

    visible_samples = slider_y.value()
    colorLO = slider_rangeL.value()
    colorHI = slider_rangeH.value()
    gain = slider_tvg.value() / 10.0

    while True:
        raw_data = transport.receive()

        if raw_data is None:
            break

        payload = rx.add_fragment(raw_data)

        if payload is False:
            print("[RX] Invalid fragment")
            continue
        if payload is None:
            continue

        pname = protocol.PKT_NAMES.get(rx.ptype, f"UNKNOWN({rx.ptype})")
        print(f"[RX] {pname:<7} | Len: {len(payload)}")

        # if pname == PKT_ACK:
        #     if pid == CMD_RDY:
        #         controls.set_status_connected("connected", status_led, btn_connect)

        if rx.ptype == protocol.TELEMETRY:
            press, temp_air, hum, pH, temp_w = struct.unpack("<5H", payload)
            sensor_press.setText(f"Pressure: {press/10:.1f} hPa")
            sensor_temp_air.setText(f"Air Temperature: {temp_air/10:.1f} °C")
            sensor_hum.setText(f"Humidity: {hum/10:.1f} %")
            sensor_pH.setText(f"Water pH: {pH/10:.1f}")
            sensor_temp_w.setText(f"Water Temperature: {temp_w/10:.1f} °C")
        elif rx.ptype == protocol.GPS:
                lat, lon, alt = struct.unpack("<3H", payload)
                print(lat, lon, alt)
        elif rx.ptype == protocol.SONAR:
            num_samples_in = len(payload) // 2
            
            samples = struct.unpack(f"<{num_samples_in}H", payload)
            frame = np.array(samples, dtype=np.float32)

            frame = plot_func.apply_tvg(frame, gain)
            if med_flt_but.isChecked():
                frame = medfilt(frame, kernel_size=3)

            cut_th = slider_cut.value()
            frame[frame < cut_th] = 0

            data = np.roll(data, -1, axis=1)
            data[:, -1] = frame.astype(np.uint16)

            img.setLevels([colorLO, colorHI])

            view_data = data[:visible_samples, :]
            img.setImage(view_data, autoLevels=False)

            img.setRect(QtCore.QRectF(0, 0, MAX_COLS, visible_samples))
                
            plot_func.update_marker_label(marker, label, SAMPLE_RESOLUTION, MAX_COLS)

    


def close_event():
    #csvfile.close()
    pkt = protocol.build_packet(protocol.COMMAND, 0, 0, 1, 1, protocol.CMD_REINITIALIZE)
    transport.send(pkt)
    transport.close()
    print("Application closed.")


# =========================
# UI SETUP (PyQt6)
# =========================
app = QtWidgets.QApplication([])
main_win = QtWidgets.QMainWindow()
main_win.setWindowTitle("Echosounder GUI")

central_widget = QtWidgets.QWidget()
main_win.setCentralWidget(central_widget)
main_layout = QtWidgets.QHBoxLayout(central_widget)

# Plot Setup
graphics_layout = pg.GraphicsLayoutWidget()
plot = graphics_layout.addPlot()
plot.invertY(True)
plot.setLabel('left', 'Distance', units='m')
plot.setLabel('bottom', 'Time (relative)')

# ImageItem 
img = pg.ImageItem(axisOrder='row-major')
cmap = pg.colormap.get('viridis')
img.setLookupTable(cmap.getLookupTable(0.0, 1.0, 256))
plot.addItem(img)

# Marker
marker = pg.InfiniteLine(angle=0, movable=True, pen=pg.mkPen('r', width=1))
label = pg.TextItem(color='r', anchor=(1, 1))
plot.addItem(marker)
plot.addItem(label)
marker.sigPositionChanged.connect(plot_func.update_marker_label)

# Sidebar UI
sidebar = QtWidgets.QVBoxLayout()

lay_y, slider_y = controls.add_slider("Zoom", 10, NUM_SAMPLES, NUM_SAMPLES)
lay_hi, slider_rangeH = controls.add_slider("Level HI", 100, 4000, COLOR_LEVEL_MAX)
lay_lo, slider_rangeL = controls.add_slider("Level LO", 0, 1000, COLOR_LEVEL_MIN)
lay_tvg, slider_tvg = controls.add_slider("TVG", 10, 50, 10)
lay_cut, slider_cut = controls.add_slider("Cutoff", 0, 1000, 0)

sliders_h = QtWidgets.QHBoxLayout()
for lay in [lay_y, lay_hi, lay_lo, lay_tvg, lay_cut]: sliders_h.addLayout(lay)

status_led = QtWidgets.QLabel()
status_led.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

btn_connect = QtWidgets.QPushButton("CONNECT")
btn_connect.clicked.connect(lambda: transport.send(protocol.CMD_HELLO))

controls.set_status_connected("disconnected")

sensor_press = QtWidgets.QLabel("Pressure: ---")
sensor_temp_air  = QtWidgets.QLabel("Air Temperature: ---")
sensor_hum   = QtWidgets.QLabel("Humidity: ---")
sensor_pH  = QtWidgets.QLabel("Water pH: ---")
sensor_temp_w =  QtWidgets.QLabel("Water Temperature: ---")

btn_save = QtWidgets.QPushButton("Save PNG")
btn_save.clicked.connect(lambda: storage.save_image(plot_func))

med_flt_but = QtWidgets.QPushButton("Median Filter")
med_flt_but.setCheckable(True)

# Control Buttons
btn_grid = QtWidgets.QGridLayout()
cmds = [("TELEMETRY", protocol.CMD_REQUEST_TELEMETRY), ("START_SONAR", protocol.CMD_START_SONAR), ("STOP_SONAR", protocol.CMD_STOP_SONAR)]
for i, (name, cid) in enumerate(cmds):
    b = QtWidgets.QPushButton(name)
    b.clicked.connect(lambda ch, x=cid: transport.send(x))
    btn_grid.addWidget(b, i//3, i%3)

sidebar.addLayout(sliders_h)
sidebar.addWidget(sensor_press)
sidebar.addWidget(sensor_temp_air)
sidebar.addWidget(sensor_hum)
sidebar.addWidget(sensor_pH)
sidebar.addWidget(sensor_temp_w)
sidebar.addSpacing(10)
sidebar.addWidget(status_led)
sidebar.addWidget(btn_connect)
sidebar.addSpacing(10)
sidebar.addWidget(med_flt_but)
sidebar.addWidget(btn_save)
sidebar.addLayout(btn_grid)

main_layout.addWidget(graphics_layout, stretch=4)
main_layout.addLayout(sidebar, stretch=1)

# Timer
timer = QtCore.QTimer()
timer.timeout.connect(update)
timer.start(15)

app.aboutToQuit.connect(close_event)
marker.setValue(10)

main_win.show()
app.exec()