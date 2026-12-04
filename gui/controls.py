from PyQt6 import QtCore, QtWidgets


def set_status_connected(state, status_led, btn_connect):
    if state == "connected":
        status_led.setText("CONNECTED")
        status_led.setStyleSheet("""
            background-color: #2ecc71;
            color: white;
            font-weight: bold;
            border-radius: 5px;
            padding: 5px;
        """)
        btn_connect.setEnabled(False)

    elif state == "connecting":
        status_led.setText("WAITING FOR CONNECTION...")
        status_led.setStyleSheet("""
            background-color: #f39c12;
            color: white;
            font-weight: bold;
            border-radius: 5px;
            padding: 5px;
        """)
        btn_connect.setEnabled(False)

    else:
        status_led.setText("DISCONNECTED")
        status_led.setStyleSheet("""
            background-color: #7f8c8d;
            color: white;
            font-weight: bold;
            border-radius: 5px;
            padding: 5px;
        """)
        btn_connect.setEnabled(True)


def add_slider(name, min_v, max_v, init_v, callback):
    layout = QtWidgets.QVBoxLayout()

    lbl = QtWidgets.QLabel(name)
    lbl.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

    slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Vertical)
    slider.setMinimum(min_v)
    slider.setMaximum(max_v)
    slider.setValue(init_v)
    slider.valueChanged.connect(callback)

    layout.addWidget(lbl)
    layout.addWidget(slider)

    return layout, slider
