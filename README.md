# EdgeLiquid-Net

CPU research code for **EdgeLiquid-Net: Multi-Objective Optimization of Lightweight Liquid Neural Networks for Energy-Efficient Multimodal Wearable Patient Monitoring**.

Arunadevi Thirumalraj, Nalina Keerthana G, Reetha Jeyarani M A and Sumathi A.

The task is classification of completed 30-second protocol windows. This repository accompanies the 12-table chapter. It supports aggregate checks without data downloads and separate experiments with locally obtained data. No clinical deployment or physical energy benefit has been established.

## Quick check

From the repository root run the following with Python 3.12. No additional packages are needed for this check. Keep assertions enabled.

```bash
python verify_results.py
```

This checks stored results against selected columns of Tables 2–12, including all pooled model F1 means and sample SDs in Tables 5 and 6. Table 1 describes the search grid in models/search.py. The check does not train models. The same check runs on GitHub Actions.

| Macro-F1 (%) | WESAD | Wrist | QoL |
|---|---:|---:|---:|
| Local hybrid | 86.78 | 75.08 | 51.32 |
| Source-only liquid from WESAD | — | 66.43 | 44.77 |

Only the local hybrid uses the calibrated tree and additional physiological features. It did not lead every comparison. The ECG waveform extension remains experimental. On EEGMAT workload data the combined model reached 58.79% versus 66.63% for liquid alone. Arithmetic labels are a workload proxy. CPU timings depend on the machine. Energy columns assume constant active power and are not meter observations.

## Full experiments

Use a fresh checkout on Linux x86-64 with Python 3.12, Bash and curl. Install the CPU build used for training or a compatible build if unavailable. Changed versions may affect results. Training uses multiprocessing with fork. Some validation stages start up to seven processes. Allow several GB of free space for archives and generated data.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install torch==2.16.0+cpu --index-url https://download.pytorch.org/whl/cpu
bash reproduce.sh benchmarks
FETCH=1 bash reproduce.sh models
FETCH=1 bash reproduce.sh validation
```

The optimizer benchmark is independent. Run models before validation. FETCH=1 downloads the respective source archives after you review their terms. For manual downloads omit FETCH and use the paths below. Repeated jobs may skip existing outputs. Start in a new directory when changing the design. Local generated results never replace the reference snapshot. Do not publish the working directory after training without checking data permissions.

| Folder | Purpose |
|---|---|
| benchmarks | Adaptive Edge-III, original control and seven baselines. 21 primary problems plus three dimension checks, 30 matched starts, 3,200 calls. Tables 2–3. |
| models | Preprocessing, inner-fold search, liquid core, 12 baselines, local hybrid, transfer, waveform experiments and participant tests. Tables 1 and 4–7. |
| validation | External ECG, missing signals, ablations, profiling and optional Linux package meter. Tables 8–12. |
| reference | Benchmark traces in CSV form and aggregate model summaries. No physiological recordings or participant-level outputs. |
| tables | UTF-8 CSV transcriptions of all 12 chapter tables, including reported rounding. |

The chapter reused preselected fold configurations. The public pipeline regenerates them using the original search seeds instead of distributing subject-index files. Repeated model seeds are 11, 23, 42, 67 and 89. The local analysis uses 15 WESAD folds and five grouped folds per remaining cohort. In CSV files Exercise denotes wrist stress sessions only. For the new run, validation/link_results.py derives calibration and replay inputs from models/results. Timing and seed results are written to validation/results. Run python meter.py inside validation only after retraining on a machine with readable package counters. Package energy excludes sensors and radio.

## Data and attribution

Use original sources and observe their terms. WESAD includes serialized input files. Use only the trusted original release. The models command checks archive digests before preparation. EEGMAT checks EDF files against the included manifest.

- [WESAD](https://doi.org/10.24432/C57K5T), Schmidt and colleagues, [paper](https://doi.org/10.1145/3242969.3242985) — models/data/WESAD.zip
- [Wearable Device Dataset v1.0.1](https://doi.org/10.13026/he0v-tf17), Hongn and colleagues — models/data/stress.zip
- [QoL_Stress v1.1.0](https://doi.org/10.13026/77d1-qx05), Calvo and colleagues — models/data/qol.zip
- [EEGMAT v1.0.0](https://doi.org/10.13026/C2JQ1P), Zyma and colleagues — validation/raw/eegmat.zip

The code uses [pymoo](https://doi.org/10.1109/ACCESS.2020.2990567), NSGA-III, PyTorch and ncps. Third-party software and datasets retain their own terms. No publication DOI or software reuse license has been assigned in this package. Cite the chapter title, authors and the repository commit used for your experiments.
