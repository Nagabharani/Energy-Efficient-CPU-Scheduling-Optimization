# Conference  methodology and preliminary findings

## Conference 
Can offline joint optimization of dispatch priority and per-job CPU frequency reduce modeled multicore energy while maintaining acceptable turnaround and deadline compliance?

## Model
Identical cores, independent CPU-bound jobs, known arrivals, burst demands and soft deadlines. Work-conserving dispatch; no intentional idle periods. Nonpreemptive FCFS/SJF/EDF/NSGA-II; RR is preemptive at quantum boundaries. DVFS-EDF uses the lowest frequency throughout as an energy-oriented baseline. Each job has normalized frequency f in {0.6,0.8,1}. Service duration is burst/f. Active power = 10 + 40 f^3 watts per core; idle power = 4 W per core. Total energy integrates active and idle power from time zero to last completion. No context switch, migration, transition or memory costs. Waiting excludes actual scaled service. Deadline misses use completion > deadline. EDP = energy × makespan.

## Optimization
Chromosome contains one dispatch priority and one frequency index per job. NSGA-II minimizes total energy, mean turnaround and deadline miss fraction. Non-dominated sorting, crowding distance, binary tournament, uniform crossover, per-gene mutation probability 1/n and elitist survival. Initial population includes EDF priority with each fixed frequency. The final compromise minimizes equally weighted normalized distance in L1 to the componentwise best values of the final front; ranges are computed within that front. The front is approximate, not proof of global optimality. The algorithm has advance knowledge of the workload; baseline policies only use ready jobs, so comparisons are offline planning comparisons, not evidence of online superiority.

## Experiment design
Three burst distributions × two Poisson arrival rates (0.5 and 1.5 jobs/s) × five seeds × six algorithms = 180 runs. Each workload has 24 jobs, four cores, RR quantum 2 s. NSGA-II population 24, 15 generations. Identical workload per seed and scenario across algorithms. Report per-scenario means, sample standard deviations and two-sided Student t 95% confidence intervals. These are descriptive marginal intervals, not paired significance tests. Five seeds are a pilot, not sufficient for broad generalization. Raw data and metadata included.

## Executed pilot results
Across all 30 workloads, mean energy (J), mean turnaround (s), and deadline miss fraction respectively: FCFS 10694.807, 18.744, .283; SJF 10708.567, 16.704, .204; EDF 10702.934, 17.051, .232; RR 10658.327, 24.290, .388; DVFS-EDF 6761.293, 33.170, .657; NSGA-II 9199.929, 21.088, .207. NSGA-II reduces average energy relative to FCFS by about 14%, but increases mean turnaround by about 12.5%. It is not the lowest-energy method and does not beat SJF on latency. This supports a trade-off, not universal superiority. No physical energy savings are established.

## Limitations and future research
Use real workload traces, calibrate power against RAPL or external meters, add heterogeneous cores, frequency transition overhead and online arrivals, compare with stronger energy-aware heuristics, use larger seed counts, paired bootstrap intervals and hypervolume with a common reference point. Study sensitivity to power parameters and optimizer budget. No claim of novelty or publication acceptance is made.

## Foundational references (bibliographic pointers, not a systematic review)
- Deb, Pratap, Agarwal, Meyarivan (2002). A fast and elitist multiobjective genetic algorithm: NSGA-II. IEEE Transactions on Evolutionary Computation 6(2), 182–197. DOI: 10.1109/4235.996017.
- Yao, Demers, Shenker (1995). A scheduling model for reduced CPU energy. Proceedings of FOCS.
- Pillai and Shin (2001). Real-time dynamic voltage scaling for low-power embedded operating systems. Proceedings of SOSP.
