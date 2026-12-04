import numpy as np

def apply_tvg(frame_data, gain_factor=1.0):
    log_scale = 5
    depth = np.arange(len(frame_data))

    gain_vector = (
        0.5
        + (np.log10(1 + depth / log_scale)
        / np.log10(len(depth) / log_scale))
        * (gain_factor - 1.0)
    )

    return frame_data * gain_vector


def update_marker_label(marker, label, sample_resolution, max_cols):
    y_idx = marker.value()
    y_meters = y_idx * sample_resolution

    label.setText(f"Y = {y_meters:.2f} m")
    label.setPos(max_cols, y_idx)
