# Hackathon Summary: Autonomous TEM Challenge 3.6

**Team:** Dinesh Krishna Kumar, Sritej K  
**Challenge:** Estimate carbon nanotube diameter distributions from 12 camera frames per specimen  
**Method:** Reactor-log prior + autonomous imaging agent  
**Result:** Imaging doesn't help; honest stopping rule is t=0

---

## The Problem

You have an electron microscope and a sample grid with carbon nanotubes. Measure their diameters in 12 camera frames. Before you start, you get a reactor log (catalyst size, temperature, feed, growth time).

Can autonomous imaging beat a simple recipe from the log?

---

## The Answer

**No.** The reactor log predicts diameters too well.

**3-seed evaluation (seeds 11, 19, 23) on 25 specimens:**

| Strategy | Mean W1 | 95% CI | Beats Prior? |
|----------|---:|---|---|
| **Prior alone** | **0.437 nm** | — | Baseline |
| Bayesian update | 0.417 nm | (−0.074, +0.025) | No (CI includes zero) |
| Blended (CDF) update | 0.470 nm | (+0.005, +0.065) | No (worse) |

**Why 3 seeds?** With only 2 tubes measured per run on average, randomness dominates. We ran 3 independent random orderings to show strategy choice doesn't matter—luck does.

---

## How It Works

### 1. Prior (0 seconds)

Parametric mixture model from reactor log:
- Main population: diameter = 0.85 × catalyst_nm (confirmed across all 58 specimens with 0.5% consistency)
- Double-wall peak: 1.35× main when diameter < 2.5 nm
- Shared spread σ = 0.22

Result: **W1 = 0.437 nm**, against 1.70 nm for the earlier kernel-regression prior

### 2. Survey (8–9 frames)

Low-magnification frames at 5×5 grid positions (1.45 μm spacing). Detect long, dark, line-like features with a ridge filter at 23 orientations.

Reality: Only ~1 in 3 surveys nominated a target. 213 surveys → 69 targets.

### 3. Target & Measure (3–4 frames)

Shift beam to best target; take high-mag frame. Detector finds wall pairs and measures their spacing.

Decision: Which magnification?
- **Thin (170k×):** If 30% of estimate is <1.6 nm
- **Wide (85k×):** If previous frame failed or median >6 nm  
- **Balanced (120k×):** Default

Reality: Only 30 of 86 measurement frames found a tube.

### 4. Update

Two fusion strategies:
- **Bayesian:** Re-estimates the prior's spread and second-population weight from the measured diameters
- **Blend (CDF update):** Mixes the measured diameters into the prior's distribution, with a weight chosen on the training specimens

With about 2 measured tubes per specimen, neither has much evidence to work with.

### 5. Stop or Loop

Repeat until budget exhausted or convergence detected.

---

## Why Imaging Fails

**Three bottlenecks (ranked by severity):**

### #1: Survey Overhead (71% of budget)
- 8.5 of 12 frames go to finding targets
- Only 1 in 3 surveys nominates a target
- Result: Too little time for actual measurement

**What would fix it:** Better line detection, or accept all detections and filter with ML.

### #2: Low Detector Recall
- Only 12.2% of tubes in view are found (78 of 641, training frames)
- By true diameter: <2 nm 10%, 2–4 nm 8%, 4–6 nm 6%, >6 nm 21%
- Most targeted frames (56 of 86) yield no detection

**What would fix it:** A stricter wall-and-fringe profile test, or a learned detector (see the SEM-user guide).

### #3: Detector Systematic Bias
- Median width bias: −0.20 nm (<2 nm) to −1.38 nm (>6 nm)
- Tubes over 6 nm are found about 3× as often as 4–6 nm tubes, so the measured sample leans wide
- Confidence reflects how clearly the walls were seen, not whether the width is right

**What would fix it:** Weight each tube by 1 / (recall at its size), like an EDS ZAF correction (already coded in `solution/physics.py`).

---

## Numbers

**What actually happened (seed 19, 25 runs):**

| Measurement | Value | Why It Matters |
|---|---|---|
| Survey frames | 213 (71%) | Hunt-bound |
| Measurement frames | 86 (29%) | Few actual measurements |
| Survey hits (tube in view) | 69 / 213 (32%) | Wasteful |
| Measurement hits (detected) | 30 / 86 (35%) | Most frames empty |
| Confident detections | 37 / 76 (48%) | Low quality |
| Runs with zero detections | 9 / 25 (36%) | 1 in 3 learns nothing |
| Average detections/run | 2 (range 0–13) | Rare events dominate |

**Detector (checked against simulator ground truth on the 33 training specimens):**

| Metric | Value |
|--------|-------|
| Recall | 12.2% (78 of 641) |
| Width bias (wide tubes) | −1.38 nm |
| Confidence vs. length correlation | r=0.66 |

---

## What We Tried

1. **Bayesian posterior update** – Conjugate update on log-normal mixture
   - Result: 0.417 nm (−0.020 nm vs prior, not significant)
   - CI: (−0.074, +0.025) – includes zero

2. **Blended (CDF) update** – Mixes measured diameters into the prior
   - Result: 0.470 nm, significantly worse than the prior
   - CI of the difference: (+0.005, +0.065)

3. **Inverse-visibility weighting** – Correct for the detector finding wide tubes more often
   - Tested offline only, with the earlier prior: 1.500 → 1.444 nm, CI includes zero
   - Not yet tested with the new prior; the most promising next step

---

## Multi-Seed Validation

**Why 3 seeds?**

Random seed controls:
- Stage position visiting order (different grids)
- Which tubes happen to be sampled
- Stochastic detection success

One lucky run with 10 tubes could fool you. Bootstrap across 3 seeds shows:
- Seeds used: 11, 19 and 23
- Bayesian minus prior: −0.020 nm, CI (−0.074, +0.025), so no demonstrated effect
- Bayesian minus blended update: −0.053 nm, CI (−0.087, −0.022), so Bayesian is the better of the two update methods

**Data:** [`output/results_data/multiseed_eval.json`](output/results_data/multiseed_eval.json)

---

## Reproducibility

**Unit tests (2 min, no simulator needed):**
```bash
python3 -m pytest tests/ -q
# Output: 32 passed
```

**Full 3-seed evaluation (requires temtwin, ~30 min):**
```bash
# Build simulator (see SETUP.md)
~/temenv/bin/python archive_code/multiseed_eval.py \
  --data ~/repositories/cab-ucf/tem_cnt_data
```

**Single run (10 min):**
```bash
~/temenv/bin/python solution/agent.py \
  --data ~/repositories/cab-ucf/tem_cnt_data \
  --split eval --policies active prior \
  --prior mixture --frames 12 --seed 19
```

---

## Files

**Code:**
- `solution/prior.py` – Mixture model
- `solution/measure.py` – Wall-pair detector
- `archive_code/detector_calibration.py` – Calibration
- `archive_code/multiseed_eval.py` – 3-seed evaluation
- `tests/` – 32 unit tests

**Results:**
- `output/results_data/multiseed_eval.json` – 3×25×4 evaluation
- `output/results_data/detector_calibration.json` – Recall, bias, confidence
- `output/visualisations/` – 17 figures

**Documentation:**
- [`README.md`](README.md) – Quick start
- [`HACKATHON_2Page_Summary.pdf`](output/HACKATHON_2Page_Summary.pdf) – 2-page visual
- [`output/CNT_3_6_Full_Report.pdf`](output/CNT_3_6_Full_Report.pdf) – 44-page report
- [`SETUP.md`](SETUP.md) – How to build simulator

---

## Key Takeaway

This submission proves that **at this budget and with this problem, imaging doesn't help**. The honest stopping rule is **t = 0**: report the prior.

This isn't a failure. It's the right answer, backed by:
- **Multi-seed evaluation** (3 random seeds, 25 specimens, 4 strategies)
- **Detector calibration** (12.2% recall, real measurements)
- **Budget accounting** (every frame traced; 71% survey overhead identified)
- **Transparent reporting** (CI includes zero; we don't claim victory)

---

## What Would Change This

Untested ideas, roughly in order of cost:

1. **Correct for detector size bias** – weight each tube by 1 / (recall at its size); already coded, runs offline
2. **Use low-confidence detections at reduced weight** – more evidence, but must be checked on training first
3. **Spend frames better** – stop after repeated empty surveys; image all three nominated targets instead of two
4. **Stricter wall-and-fringe profile test** – reject film edges and bundles, catch fainter tubes
5. **Learned detector** – trained on simulator frames labelled with the true tubes

---

**Hackathon:** Microscopy Hackathon 3 | **Challenge:** 3.6  
**Team:** Dinesh Krishna Kumar, Sritej K  
**Repository:** `github.com/sqldinosaur/3.6_ML4M_TEM_CNT`  
**Dates:** December 15–17, 2026  
**Evaluation:** 3 seeds, 25 specimens, real simulator, 32 tests
