# Autonomous TEM Carbon Nanotube Characterization

**Hackathon:** Microscopy Hackathon 3 | **Challenge:** 3.6  
**Team:** Dinesh Krishna Kumar, Sritej K  
**Goal:** Estimate tube diameter distributions from 12 camera frames

---

## The Take-Home

The reactor log predicts tube sizes too well. Adding imaging doesn't help.

| Strategy | W1 (nm) | 95% CI | Verdict |
|----------|---:|---|---|
| **Prior (log only)** | **0.437** | — | ✓ Wins |
| Bayesian update | 0.417 | (−0.074, +0.025) | ✗ Not significant |
| Blended (CDF) update | 0.470 | (+0.005, +0.065) | ✗ Worse |

**Honest stopping rule:** Report the prior at t=0.

---

## Why?

Three reasons imaging fails:

1. **Survey overhead (71% of budget)** – Finding targets takes most frames
2. **Low detector recall** – Only 12.2% of tubes in view are found; mid-sized tubes (2–6 nm) are found least often (6–8%)
3. **Measurement bias** – Tubes over 6 nm are found about 3× as often as 4–6 nm tubes, and read about 1.4 nm too small

With only ~2 tubes measured per run, randomness dominates the signal.

---

## The Agent (5 Steps)

1. **Prior** – Recipe from reactor log (catalyst, temperature, feed, time) → diameter distribution
2. **Survey** – Low-mag frame at 5×5 grid; find tube-like lines
3. **Target** – Shift beam to best line; take high-mag frame
4. **Measure** – Find wall pairs; convert spacing to diameter + confidence
5. **Update** – Fold measurements into distribution; repeat or stop

---

## Results

**3 random seeds (11, 19, 23) × 25 specimens × 4 strategies** (bootstrap 95% CI)

| Metric | Value | Significance |
|--------|---:|---|
| Prior W1 | 0.437 nm | Baseline |
| Bayesian W1 | 0.417 nm | Δ = −0.020 nm; CI includes zero |
| Detector recall | 12.2% | 78 of 641 simulator-labelled tubes in training frames |
| Width bias (wide) | −1.38 nm | Severe under-read |
| Targeted frames with a tube | 30 of 86 (35%) | Most zoomed-in frames find nothing |
| Zero-tube runs | 9 of 25 (36%) | 1 in 3 runs learns nothing |

**Key insight:** We used 3 seeds because randomness matters. With few tube detections, one lucky run with 10 tubes could fool you. Bootstrap CIs show whether a difference is larger than that luck.

---

## Detector Calibration

Tested on training set (independent from fitting):

- **Recall:** 12.2% (78 of 641 tubes in view); by size: <2 nm 10%, 2–4 nm 8%, 4–6 nm 6%, >6 nm 21%
- **Width bias:** −0.20 nm (thin), −1.38 nm (wide)
- **Confidence vs. length:** r=0.66 (long segments more reliable)
- **Detection bias:** 2–3× more wide tubes (skews sample)

**Synthetic check (separate, simpler measurement routine):** on 100 synthetic tubes it missed most of the 2.8 nm group, and its error stopped improving after about 24 tubes. Measuring more tubes does not fix a biased measurement.

Data: [`output/results_data/detector_calibration.json`](output/results_data/detector_calibration.json)

---

## Budget Accounting

What actually happened in 25 runs (seed 19):

| Item | Live Result | Implication |
|------|---:|---|
| Survey frames | 213 (71%) | Hunt-bound |
| Measurement frames | 86 (29%) | Few actual measurements |
| Survey hits | 69 / 213 (32%) | Wasteful |
| Measurement hits | 30 / 86 (35%) | Most frames empty |
| Confident detections | 37 / 76 (48%) | Noisy |
| Runs with zero tubes | 9 / 25 (36%) | 1 in 3 fails completely |
| Avg tubes per run | 2 (range 0–13) | Rare events |

**Bottleneck:** Spending 8.5 of 12 frames finding targets leaves only 3.4 for measurement. With 1 in 3 success rate and low detector recall, you get almost no signal.

---

## Code

**Main files:**
- `solution/prior.py` – Mixture model from reactor log (0.85× catalyst rule + double-wall)
- `solution/measure.py` – Wall-pair detector (difference-of-Gaussians filter, sub-pixel peak fitting)
- `archive_code/detector_calibration.py` – Calibration on training set
- `archive_code/multiseed_eval.py` – 3-seed evaluation with bootstrap CIs

**Tests:** 32 unit tests (all passing)
```bash
python3 -m pytest tests/ -q
```

---

## To Reproduce

**Unit tests (2 min, no simulator):**
```bash
python3 -m pytest tests/ -q
# Output: 32 passed
```

**Full 3-seed evaluation (requires temtwin, ~30 min):**
```bash
# See SETUP.md for simulator build
~/temenv/bin/python archive_code/multiseed_eval.py \
  --data ~/repositories/cab-ucf/tem_cnt_data
```

**Single quick run (10 min):**
```bash
~/temenv/bin/python solution/agent.py \
  --data ~/repositories/cab-ucf/tem_cnt_data \
  --split eval --policies active prior \
  --prior mixture --frames 12 --seed 19
```

---

## Read More

- **Video (2 min):** [`output/CNT_3_6_video.mp4`](output/CNT_3_6_video.mp4) – the approach and results, one figure at a time
- **Quick (5 min):** [`HACKATHON_2Page_Summary.pdf`](output/HACKATHON_2Page_Summary.pdf)
- **Thorough (1 hour):** [`output/CNT_3_6_Full_Report.pdf`](output/CNT_3_6_Full_Report.pdf) (44 pages, 17 figures)
- **Technical depth:** [`HACKATHON_SUMMARY.md`](HACKATHON_SUMMARY.md)
- **How to run:** [`SETUP.md`](SETUP.md)

---

## Why This Matters

This isn't a "failed agent" story. It's a rigorous analysis of:

1. **Data insight** – Recognizing that diameter ∝ catalyst size (0.85×, 0.5% consistent)
2. **Statistical modeling** – Building a prior that beats the old approach by 74%
3. **Autonomous systems** – Survey targeting and beam control working correctly
4. **Measurement limitations** – Quantifying detector recall, bias, and confidence dependence
5. **Honest stopping rules** – Knowing when imaging won't help

The honest answer (imaging doesn't help at this budget) is more valuable than a false success claim.

---

## Links

- Simulator: <https://github.com/cab-ucf/tem_sim>
- Datasets: <https://github.com/cab-ucf/tem_cnt_data>
- Challenge: Microscopy Hackathon 3, Challenge 3.6

---

**Hackathon:** December 15–17, 2026  
**Repository:** `github.com/sqldinosaur/3.6_ML4M_TEM_CNT`  
**Evaluation:** 3 seeds, 25 specimens, real simulator, 32 unit tests

---

*Team: Dinesh Krishna Kumar, Sritej K*
