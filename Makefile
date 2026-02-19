.PHONY: app bokeh install help

# Default target
help:
	@echo "Available commands:"
	@echo "  make app      - Start the Streamlit dashboard (Python-based)"
	@echo "  make bokeh    - Start the Bokeh dashboard (JS-based, ultra-fast)"
	@echo "  make install  - Install project dependencies using PDM"

app:
	PYTHONPATH=src pdm run streamlit run src/steerableradar/app.py

bokeh:
	PYTHONPATH=src pdm run bokeh serve --show src/steerableradar/bokeh.py

install:
	pdm install
