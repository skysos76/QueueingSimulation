# Queueing Simulation

A runnable Python simulation of a single-server, first-come-first-served queue.
Arrivals follow an exponential interarrival-time distribution. Service times are
normally distributed and are clipped to a minimum of 0.1 minutes.

## Setup

Python 3.10 or later is recommended. Create a virtual environment and install
the dependencies:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On Windows PowerShell, use `.venv\Scripts\python.exe` instead of
`.venv/bin/python`.

## Run in a browser

Start the local web app:

```bash
.venv/bin/python web_app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The page runs the default
simulation on load and lets you change parameters, view charts and metrics, and
download the full results table as CSV. Stop the server with `Ctrl+C`.

## Run in the terminal

```bash
.venv/bin/python queue_simulation.py
```

By default, the simulation runs for 480 minutes with 18 arrivals per hour and
saves `results.csv`, `queue_length.png`, and `waiting_times.png` in `output/`.

### Terminal options

```bash
.venv/bin/python queue_simulation.py --sim-time 240 --arrival-rate 0.25 --seed 7
.venv/bin/python queue_simulation.py --output-dir run-2 --show
```

The terminal `--arrival-rate` value is per minute. Use
`.venv/bin/python queue_simulation.py --help` for all options. Average queue
length is the time-average number waiting during the simulation horizon;
waiting after the horizon is excluded.
