import streamlit as st
import numpy as np
import plotly.graph_objects as go
from steerableradar.model import LinearArray
from steerableradar.constants import (
    ACTIVE_COLOR,
    ANGLES,
    C,
    DB_MAX,
    DB_MIN,
    FIELD_MODES,
    FIELD_Y_MIN,
    FIELD_Y_SCALE,
    FREQ_DEFAULT,
    FREQ_MAX,
    FREQ_MIN,
    FREQ_STEP,
    GRATING_LOBE_THRESHOLD,
    INACTIVE_COLOR,
    LOG_EPSILON,
    MAX_DIM_SCALE,
    NUM_ELEMENTS_DEFAULT,
    NUM_ELEMENTS_MAX,
    NUM_ELEMENTS_MIN,
    PLOT_HEIGHT,
    RESOLUTION,
    SPACING_DEFAULT,
    SPACING_MAX,
    SPACING_MIN,
    SPACING_STEP,
    STEER_DEFAULT,
    STEER_MAX,
    STEER_MIN,
)

st.set_page_config(page_title="Phased Array Radar Simulator", layout="wide")

st.title("📡 Phased Array Radar: Component Analysis")

# --- Sidebar Controls ---
st.sidebar.header("Array Configuration")
freq_ghz = st.sidebar.slider("Frequency (GHz)", FREQ_MIN, FREQ_MAX, FREQ_DEFAULT, step=FREQ_STEP)
wavelength = C / (freq_ghz * 1e9)

num_elements = st.sidebar.slider("Number of Elements", NUM_ELEMENTS_MIN, NUM_ELEMENTS_MAX, NUM_ELEMENTS_DEFAULT)
spacing_factor = st.sidebar.slider("Spacing (relative to λ)", SPACING_MIN, SPACING_MAX, SPACING_DEFAULT, step=SPACING_STEP)
spacing = wavelength * spacing_factor

st.sidebar.header("Beam Steering")
steer_angle = st.sidebar.slider("Steering Angle (degrees)", STEER_MIN, STEER_MAX, STEER_DEFAULT)

st.sidebar.header("Analysis Mode")
viz_mode = st.sidebar.radio("2D Field Mode", FIELD_MODES)
show_n = st.sidebar.slider("Active Elements", 1, num_elements, num_elements)

# --- Simulation Logic ---
# We create an array with all elements, but we'll mask some for the field calculation
full_array = LinearArray(num_elements, spacing, wavelength)

# Calculate Beam Pattern for the active elements only
active_positions = full_array.positions[:show_n]


# Temporary array object for the active subset to use existing methods
class ActiveArray(LinearArray):
    def __init__(self, positions, wavelength):
        self.num_elements = len(positions)
        self.positions = positions
        self.wavelength = wavelength
        self.k = 2 * np.pi / wavelength


active_array = ActiveArray(active_positions, wavelength)

# 1. Beam Pattern Calculation
af = active_array.array_factor(ANGLES, steer_angle)
power_db = 20 * np.log10(np.abs(af) + LOG_EPSILON)

# 2. 2D Field Calculation
max_dim = num_elements * spacing * MAX_DIM_SCALE
x_vec = np.linspace(-max_dim, max_dim, RESOLUTION)
y_vec = np.linspace(FIELD_Y_MIN, max_dim * FIELD_Y_SCALE, RESOLUTION)
X, Y = np.meshgrid(x_vec, y_vec)
field = active_array.get_2d_field(X, Y, steer_angle)

if viz_mode == FIELD_MODES[0]:
    display_data = np.abs(field) ** 2
    colorscale = "Viridis"
else:
    # Real part shows the actual ripples/waves
    display_data = np.real(field)
    colorscale = "RdBu"  # Red-Blue is great for wave oscillations

# --- Visualization ---
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"Beam Pattern ({show_n} elements)")
    fig1 = go.Figure()
    fig1.add_trace(
        go.Scatter(x=ANGLES, y=power_db, mode="lines", name="Active Pattern")
    )
    fig1.add_vline(x=steer_angle, line_dash="dash", line_color="red")

    fig1.update_layout(
        xaxis_title="Angle (degrees)",
        yaxis_title="Normalized Gain (dB)",
        yaxis_range=[DB_MIN, DB_MAX],
        height=PLOT_HEIGHT,
        template="plotly_dark",
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader(f"Component View: {viz_mode}")
    fig2 = go.Figure(
        data=go.Heatmap(
            z=display_data, x=x_vec, y=y_vec, colorscale=colorscale, zsmooth="best"
        )
    )

    # Show active vs inactive elements
    fig2.add_trace(
        go.Scatter(
            x=full_array.positions[:show_n],
            y=np.zeros(show_n),
            mode="markers",
            marker=dict(color=ACTIVE_COLOR, size=6, symbol="circle"),
            name="Active",
        )
    )
    if show_n < num_elements:
        fig2.add_trace(
            go.Scatter(
                x=full_array.positions[show_n:],
                y=np.zeros(num_elements - show_n),
                mode="markers",
                marker=dict(color=INACTIVE_COLOR, size=4, symbol="x"),
                name="Inactive",
            )
        )

    fig2.update_layout(
        xaxis_title="X (meters)",
        yaxis_title="Y (meters)",
        height=PLOT_HEIGHT,
        template="plotly_dark",
    )
    st.plotly_chart(fig2, use_container_width=True)

st.sidebar.info(f"Visualizing {show_n} of {num_elements} elements")
if spacing_factor > GRATING_LOBE_THRESHOLD:
    st.sidebar.warning("Grating lobes present")
