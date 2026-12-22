# Energy Efficient CPU Scheduling Using Multi-Objective Optimization

**Course** · Design and Analysis of Algorithms (DAA)  
**Implementation** · Python 3.10+ · Streamlit · Discrete-event simulation · NSGA-II

How much energy can a multicore processor save by slowing down selected jobs, and what does that cost in completion time? This project compares five scheduling policies with an evolutionary algorithm that chooses both **which ready job runs next** and **how fast it runs**.

In the 30-workload pilot reported in our conference paper, the selected NSGA-II schedules used **13.98% less modeled energy** than First Come, First Served. The deadline miss rate fell from **28.33% to 20.69%**, while mean turnaround time increased by **12.50%**.

[Quick start](#quick-start) · [Algorithm analysis](#algorithm-analysis) · [Pilot results](#pilot-results) · [Reproduce the experiments](#reproduce-the-experiments) · [Conference paper](#conference-paper)

## Problem formulation

Each job has an arrival time, a CPU burst measured at full speed, and an absolute deadline. The simulator assigns ready jobs to identical cores. Each core runs at most one job at a time. Deadlines are soft, so a late job still completes and counts as a miss.

The optimizer minimizes three objectives simultaneously.

| Objective | Calculation |
| --- | --- |
| Total energy (J) | Sum of power × duration over all active and idle core intervals |
| Mean turnaround time (s) | Average of completion time minus arrival time across all jobs |
| Deadline miss rate (%) | Percentage of jobs that finish after their deadlines |

### Why slower can be better

Consider a single job arriving at time 0 with a 2-second burst and a deadline at 3 seconds. At normalized frequency `f`, execution takes `burst / f` seconds. The model assigns an active core `10 + 40f³` watts and an idle core 4 watts.

| Frequency | Execution time | Active power | Active energy | Meets deadline? |
| ---: | ---: | ---: | ---: | :---: |
| 1.0 | 2.00 s | 50.00 W | 100.00 J | Yes |
| 0.8 | 2.50 s | 30.48 W | 76.20 J | Yes |
| 0.6 | 3.33 s | 18.64 W | 62.13 J | No |

At 0.8 speed, the job saves 23.8 J and still finishes on time. At 0.6 speed, it saves more energy but misses the deadline. With multiple jobs, a slower job can also delay the next job waiting for that core.

## Algorithm analysis

### Scheduling strategies

| Policy | Decision rule | Design technique |
| --- | --- | --- |
| First Come, First Served (FCFS) | Run the earliest arrival first | FIFO queue |
| Shortest Job First (SJF) | Choose the ready job with the shortest burst | Greedy selection |
| Earliest Deadline First (EDF) | Choose the ready job with the earliest deadline | Greedy selection |
| Round Robin (RR) | Give each ready job up to 2 seconds per turn in the pilot | Preemption and a circular queue |
| Fixed-low-frequency EDF (DVFS-EDF) | Apply EDF at 0.6 speed for every job | Greedy selection with fixed speed |
| NSGA-II | Search over dispatch priorities and per-job frequencies | Multi-objective evolutionary search |

Only Round Robin preempts running jobs in this comparison.

### How NSGA-II selects a schedule

With three frequency choices per job, even a fixed dispatch order gives **3ⁿ** frequency assignments for **n** jobs. For 24 jobs, that is over 282 billion assignments before considering different job priorities.

The Non-dominated Sorting Genetic Algorithm II (NSGA-II) explores a subset of these possibilities.

1. **Encode** each candidate with a priority key and a frequency choice for every job.
2. **Simulate** the candidate on the workload and calculate all three objectives.
3. **Rank** candidates by dominance. Schedule A dominates B if A is at least as good on every objective and strictly better on at least one.
4. **Evolve** the population through selection, crossover, and mutation. Use non-dominated sorting and crowding distance to retain strong, diverse candidates.
5. **Select** a schedule from the final approximate Pareto front using the normalized objectives and the dashboard preference weights.

The Pareto front contains the trade-offs found by the search. Moving a preference slider selects another candidate from that set without repeating the search. The algorithm does not guarantee a global optimum.

### Time complexity

Let **n** be the number of jobs, **q** the total number of Round Robin time slices, **P** the population size, **G** the number of generations, **M** the number of objectives (3), and **S** the cost of simulating one candidate.

| Operation | Time bound | Assumption |
| --- | --- | --- |
| FCFS queue operations | O(n) | Jobs arrive in sorted order and each enters and leaves the queue once |
| SJF, EDF and fixed-speed EDF queue operations | O(n log n) | A binary heap stores ready jobs |
| Round Robin queue operations | O(q) | Each time slice requires constant-time queue operations |
| Standard NSGA-II non-dominated sorting | O(MP²) per generation | Pairwise objective comparisons |
| NSGA-II evaluation and sorting | O(PS + G(PS + MP²)) | Evaluate the initial population, then up to P new candidates per generation |

These are theoretical costs for the stated operations. The queue bounds exclude event handling and any initial arrival sorting, which can add O(n log n). The NSGA-II estimate covers evaluation and ranking. Actual runtime also depends on genetic operations, workload size and simulator implementation.

## Pilot results

The conference paper reports **180 runs** across six policies and 30 matched synthetic workloads. Each workload contained 24 jobs on four identical cores. The experiment combined short, mixed and long bursts with arrival rates of 0.5 and 1.5 jobs per second, using five seeds per combination.

| Policy | Mean energy (kJ) ↓ | Mean turnaround (s) ↓ | Deadline miss rate ↓ |
| --- | ---: | ---: | ---: |
| FCFS | 10.695 | 18.74 | 28.33% |
| SJF | 10.709 | **16.70** | **20.42%** |
| EDF | 10.703 | 17.05 | 23.19% |
| Round Robin | 10.658 | 24.29 | 38.75% |
| Fixed-low-frequency EDF | **6.761** | 33.17 | 65.69% |
| NSGA-II selected schedule | 9.200 | 21.09 | 20.69% |

*Source — Table II of the conference paper. Lower values are better. Bold indicates the lowest mean in each column.*

Fixed-low-frequency EDF used the least energy but missed nearly two-thirds of deadlines. SJF achieved the shortest mean turnaround and the lowest miss rate. The selected NSGA-II schedule used less energy than SJF while keeping the miss rate within 0.27 percentage points of it.

**Scope.** This offline simulator assumes known job demands, identical cores and speed proportional to frequency. Energy values come from the power model. Hardware measurements and real-time operating system performance remain outside the pilot.

## Quick start

Install Python 3.10 or newer. Extract the project ZIP or open your local repository in VS Code. In the terminal, start from the folder containing `app.py` and `requirements.txt`.

### 1. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies and launch the dashboard

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) or the local URL printed by Streamlit.

### 3. Run your first experiment

1. Use the sidebar to generate a workload or load [data/sample.csv](data/sample.csv).
2. Run the experiment and compare the selected schedule with the baseline policies.
3. Increase the energy preference, then the deadline preference. Compare the selected schedules on the same Pareto front.
4. Open **Time-series analytics** to inspect cumulative energy, power, utilization, active-core frequency and completed jobs. Export the event-boundary data as CSV for further analysis.
5. Open **Research benchmarks** to compare means and confidence intervals across the tested arrival rates.

### CSV input

Use one row per job with this header. All times are in seconds.

```csv
pid,arrival,burst,deadline
1,0,2,3
2,0.5,4,7
3,1,1.5,4
```

`pid` identifies the job. The first job arrives at time 0, needs 2 seconds at full speed and must finish by time 3. The second job’s deadline is time 7, which gives it 6.5 seconds from arrival.

## Reproduce the experiments

With the virtual environment active, run the tests, execute the pilot configuration and generate the figures.

```bash
python -m unittest -v
python benchmark.py --repeats 5 --jobs 24 --population 24 --generations 15
python plots.py
```

The benchmark uses matched seeds so each policy faces the same workloads. The script computes Student’s t confidence intervals. See [RESEARCH.md](RESEARCH.md) for the methodology and [results/](results/) for raw data, summaries, metadata and figures.

For a larger study, write to a separate output directory.

```bash
python benchmark.py --out extended --repeats 30 --jobs 60 --population 80 --generations 100
```

This configuration can take substantially longer. The plotting script reads `results/` by default, so running it unchanged will still plot the original results.

## Project files

| File | Purpose |
| --- | --- |
| [scheduler.py](scheduler.py) | Generates workloads and simulates scheduling events |
| [optimize.py](optimize.py) | Implements the NSGA-II search |
| [app.py](app.py) | Runs the interactive Streamlit dashboard |
| [benchmark.py](benchmark.py) | Runs paired experiments and summarizes results |
| [plots.py](plots.py) | Generates figures from benchmark results |
| [test_scheduler.py](test_scheduler.py) | Tests scheduler behavior |

## Conference Paper

**Energy Efficient CPU Scheduling Using Multi-Objective Optimization**  
Nagabharani Battini, Hitesh Gollapudi and Dinesh Surya Teja Jakkula  
CSE Cybersecurity, SRM University AP, Guntur, India

The conference paper describes the scheduling model, the pilot comparison, and sensitivity analyses for core count, preference weights and search budget.
