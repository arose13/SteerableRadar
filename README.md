# SteerableRadar

Interactive phased-array radar simulator with two dashboards:

- `Streamlit` app for quick exploration
- `Bokeh` app for a responsive server-driven UI

The simulator models a 1D linear antenna array and visualizes:

- Beam pattern (array factor in dB vs angle)
- 2D field response (intensity or wavefront view)
- Effect of activating only a subset of elements

## Features

- Configurable frequency (`1-30 GHz`)
- Configurable number of elements (`2-64`)
- Element spacing as a wavelength multiple (`0.1λ-2.0λ`)
- Beam steering angle (`-90° to 90°`)
- Active element count control (`1-N`)
- Grating-lobe warning when spacing exceeds `0.5λ`

## Project Structure

```text
.
├── Makefile
├── pyproject.toml
└── src/steerableradar
    ├── app.py         # Streamlit dashboard
    ├── bokeh.py       # Bokeh dashboard
    ├── constants.py   # Simulation/UI constants
    └── model.py       # LinearArray simulation model
```

## Setup

1. Install `pdm` (if needed):

```bash
pip install pdm
```

2. Install dependencies:

```bash
make install
```

## Run

### Streamlit Version (low FPS)

```bash
make app
```

### Bokeh Version (high FPS)

```bash
make bokeh
```
