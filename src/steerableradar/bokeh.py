import numpy as np
from bokeh.io import curdoc
from bokeh.layouts import column, row
from bokeh.models import (
    ColorBar,
    ColumnDataSource,
    Div,
    LinearColorMapper,
    Select,
    Slider,
    Span,
)
from bokeh.palettes import RdBu11, Viridis256
from bokeh.plotting import figure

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


class ActiveArray(LinearArray):
    def __init__(self, positions: np.ndarray, wavelength: float):
        self.num_elements = len(positions)
        self.positions = positions
        self.wavelength = wavelength
        self.k = 2 * np.pi / wavelength


def compute_state(
    freq_ghz: float,
    num_elements: int,
    spacing_factor: float,
    steer_angle: float,
    viz_mode: str,
    show_n: int,
) -> dict:
    wavelength = C / (freq_ghz * 1e9)
    spacing = wavelength * spacing_factor
    full_array = LinearArray(num_elements, spacing, wavelength)

    active_positions = full_array.positions[:show_n]
    active_array = ActiveArray(active_positions, wavelength)

    af = active_array.array_factor(ANGLES, steer_angle)
    power_db = 20 * np.log10(np.abs(af) + LOG_EPSILON)

    max_dim = num_elements * spacing * MAX_DIM_SCALE
    x_vec = np.linspace(-max_dim, max_dim, RESOLUTION)
    y_vec = np.linspace(FIELD_Y_MIN, max_dim * FIELD_Y_SCALE, RESOLUTION)
    x_grid, y_grid = np.meshgrid(x_vec, y_vec)
    field = active_array.get_2d_field(x_grid, y_grid, steer_angle)

    if viz_mode == FIELD_MODES[0]:
        display_data = np.abs(field) ** 2
        palette = Viridis256
        low = float(np.min(display_data))
        high = float(np.max(display_data))
        if np.isclose(low, high):
            high = low + 1e-9
    else:
        display_data = np.real(field)
        amplitude = float(np.max(np.abs(display_data)))
        if amplitude <= 0:
            amplitude = 1.0
        low = -amplitude
        high = amplitude
        palette = list(RdBu11)[::-1]

    inactive_positions = full_array.positions[show_n:]
    return {
        "power_db": power_db,
        "x_vec": x_vec,
        "y_vec": y_vec,
        "display_data": display_data,
        "active_positions": active_positions,
        "inactive_positions": inactive_positions,
        "palette": palette,
        "low": low,
        "high": high,
    }


doc = curdoc()
doc.title = "Phased Array Radar Simulator"
doc.theme = "dark_minimal"

freq_slider = Slider(title="Frequency (GHz)", start=FREQ_MIN, end=FREQ_MAX, value=FREQ_DEFAULT, step=FREQ_STEP)
num_elements_slider = Slider(
    title="Number of Elements", start=NUM_ELEMENTS_MIN, end=NUM_ELEMENTS_MAX, value=NUM_ELEMENTS_DEFAULT, step=1
)
spacing_slider = Slider(
    title="Spacing (relative to lambda)", start=SPACING_MIN, end=SPACING_MAX, value=SPACING_DEFAULT, step=SPACING_STEP
)
steer_slider = Slider(
    title="Steering Angle (degrees)", start=STEER_MIN, end=STEER_MAX, value=STEER_DEFAULT, step=1
)
mode_select = Select(title="2D Field Mode", value=FIELD_MODES[0], options=FIELD_MODES)
active_slider = Slider(
    title="Active Elements",
    start=1,
    end=num_elements_slider.value,
    value=num_elements_slider.value,
    step=1,
)

beam_source = ColumnDataSource(
    data={"angle": ANGLES, "power_db": np.zeros_like(ANGLES)}
)
field_source = ColumnDataSource(
    data={
        "image": [np.zeros((RESOLUTION, RESOLUTION))],
        "x": [0.0],
        "y": [0.0],
        "dw": [1.0],
        "dh": [1.0],
    }
)
active_source = ColumnDataSource(data={"x": [], "y": []})
inactive_source = ColumnDataSource(data={"x": [], "y": []})

beam_fig = figure(
    title="Beam Pattern",
    width=620,
    height=PLOT_HEIGHT,
    x_axis_label="Angle (degrees)",
    y_axis_label="Normalized Gain (dB)",
    y_range=(DB_MIN, DB_MAX),
)
beam_fig.line("angle", "power_db", source=beam_source, line_width=2)
steer_line = Span(
    location=0, dimension="height", line_dash="dashed", line_color="red", line_width=2
)
beam_fig.add_layout(steer_line)

color_mapper = LinearColorMapper(palette=Viridis256, low=0.0, high=1.0)

field_fig = figure(
    title="Component View",
    width=620,
    height=PLOT_HEIGHT,
    x_axis_label="X (meters)",
    y_axis_label="Y (meters)",
)
field_fig.image(
    image="image",
    x="x",
    y="y",
    dw="dw",
    dh="dh",
    source=field_source,
    color_mapper=color_mapper,
)
field_fig.circle(
    "x", "y", source=active_source, size=7, color=ACTIVE_COLOR, legend_label="Active"
)
field_fig.x(
    "x",
    "y",
    source=inactive_source,
    size=7,
    color=INACTIVE_COLOR,
    line_width=2,
    legend_label="Inactive",
)
field_fig.legend.location = "top_right"
field_fig.add_layout(ColorBar(color_mapper=color_mapper), "right")

info_div = Div(text="")
warning_div = Div(text="", styles={"color": "#f4a259"})


def update_plot(attr, old, new) -> None:
    if active_slider.end != num_elements_slider.value:
        active_slider.end = num_elements_slider.value
    if active_slider.value > num_elements_slider.value:
        active_slider.value = num_elements_slider.value
        return

    state = compute_state(
        freq_ghz=freq_slider.value,
        num_elements=num_elements_slider.value,
        spacing_factor=spacing_slider.value,
        steer_angle=steer_slider.value,
        viz_mode=mode_select.value,
        show_n=active_slider.value,
    )

    beam_source.data = {"angle": ANGLES, "power_db": state["power_db"]}
    steer_line.location = steer_slider.value
    beam_fig.title.text = f"Beam Pattern ({active_slider.value} elements)"

    x_min = float(state["x_vec"][0])
    x_max = float(state["x_vec"][-1])
    y_min = float(state["y_vec"][0])
    y_max = float(state["y_vec"][-1])
    field_source.data = {
        "image": [state["display_data"]],
        "x": [x_min],
        "y": [y_min],
        "dw": [x_max - x_min],
        "dh": [y_max - y_min],
    }

    color_mapper.palette = state["palette"]
    color_mapper.low = state["low"]
    color_mapper.high = state["high"]

    active_source.data = {
        "x": state["active_positions"],
        "y": np.zeros_like(state["active_positions"]),
    }
    inactive_source.data = {
        "x": state["inactive_positions"],
        "y": np.zeros_like(state["inactive_positions"]),
    }

    field_fig.x_range.start = x_min
    field_fig.x_range.end = x_max
    field_fig.y_range.start = y_min
    field_fig.y_range.end = y_max
    field_fig.title.text = f"Component View: {mode_select.value}"

    info_div.text = (
        f"Visualizing {active_slider.value} of {num_elements_slider.value} elements"
    )
    if spacing_slider.value > GRATING_LOBE_THRESHOLD:
        warning_div.text = "Warning: Grating lobes present"
    else:
        warning_div.text = ""


for widget in (
    freq_slider,
    num_elements_slider,
    spacing_slider,
    steer_slider,
    mode_select,
    active_slider,
):
    widget.on_change("value", update_plot)

controls = column(
    Div(text="<h2>Phased Array Radar: Component Analysis</h2>"),
    Div(text="<h3>Array Configuration</h3>"),
    freq_slider,
    num_elements_slider,
    spacing_slider,
    Div(text="<h3>Beam Steering</h3>"),
    steer_slider,
    Div(text="<h3>Analysis Mode</h3>"),
    mode_select,
    active_slider,
    info_div,
    warning_div,
    width=330,
)

plots = row(beam_fig, field_fig)
doc.add_root(row(controls, plots))
update_plot(None, None, None)
