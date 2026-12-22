# Energy Efficient CPU Scheduling
Python 3.10+ multicore scheduling simulation and NSGA-II research prototype.

## Start (Windows, macOS, Linux)
Extract the ZIP, open its folder in VS Code, then run:
```
python -m venv .venv
```
Windows: `.venv\Scripts\activate` ; macOS/Linux: `source .venv/bin/activate`.
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501. Use the sidebar to configure and run an experiment. Adjust preference sliders to choose a point on the computed Pareto front without rerunning optimization. CSV input columns: pid,arrival,burst,deadline (seconds, burst at full speed). Example in data/sample.csv.

## Reproduce the bundled experiments
```
python -m unittest -v
python benchmark.py --repeats 5 --jobs 24 --population 24 --generations 15
python plots.py
```
For a larger study: `python benchmark.py --out extended --repeats 30 --jobs 60 --population 80 --generations 100`. This may take substantial time. Runtime varies by machine. plots.py reads results/ by default.

## Files
scheduler.py: event simulator and workload generator; optimize.py: NSGA-II; app.py: dashboard; benchmark.py: paired-seed experiments and Student t confidence intervals; plots.py: figures; test_scheduler.py: unit tests; results/: executed experiments, raw data, summaries, metadata and figures; RESEARCH.md: methodology and interpretation.

## Verification
Five core tests passed and Python files compiled. Dashboard source was syntax checked; interactive browser execution was not tested in the build environment. Install dependencies locally to run it.

## Time-series dashboard update
The Time-series analytics tab includes overlapping area graphs and line graphs for cumulative energy, power, utilization, active-core frequency and completed jobs. The Research benchmarks tab plots means and confidence intervals against tested arrival rates. Export exact event-boundary telemetry as CSV.
