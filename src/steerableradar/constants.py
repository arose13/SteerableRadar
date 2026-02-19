import numpy as np

# Physical constants
C = 3e8  # Speed of light (m/s)

# Beam pattern calculation
ANGLE_MIN = -90.0
ANGLE_MAX = 90.0
ANGLE_SAMPLES = 500
ANGLES = np.linspace(ANGLE_MIN, ANGLE_MAX, ANGLE_SAMPLES)

# 2D field calculation
RESOLUTION = 150
MAX_DIM_SCALE = 1.5
FIELD_Y_MIN = 0.01
FIELD_Y_SCALE = 2.5

# Power (dB) conversion
LOG_EPSILON = 1e-10
DB_MIN = -40
DB_MAX = 5

# Visualization modes
FIELD_MODES = ["Intensity (Energy)", "Wavefronts (Phase)"]

# Slider defaults
FREQ_MIN = 1.0
FREQ_MAX = 30.0
FREQ_DEFAULT = 10.0
FREQ_STEP = 0.1

NUM_ELEMENTS_MIN = 2
NUM_ELEMENTS_MAX = 64
NUM_ELEMENTS_DEFAULT = 16

SPACING_MIN = 0.1
SPACING_MAX = 2.0
SPACING_DEFAULT = 0.5
SPACING_STEP = 0.01

STEER_MIN = -90
STEER_MAX = 90
STEER_DEFAULT = 0

# Grating lobe warning threshold (spacing factor)
GRATING_LOBE_THRESHOLD = 0.5

# Element marker colors
ACTIVE_COLOR = "cyan"
INACTIVE_COLOR = "gray"

# Plot dimensions
PLOT_HEIGHT = 500
