# Setting up the `temtwin` simulator

The agent drives the organiser's `temtwin` electron-microscope simulator. It is
a Rust-backed Python extension and must be **built from source** on your
platform (the archived macOS binary under `solution/.runtime/` does not load on
other machines). These steps were used to produce the live results in
[`output/results_data/`](output/results_data/) (`digital_twin_mixture_summary.json`, `multiseed_eval.json`).

## 1. Prerequisites

```sh
# Rust toolchain (temtwin has a compiled Rust extension)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source "$HOME/.cargo/env"
rustup default stable

# Python environment with the build tool and runtime deps
python3 -m venv ~/temenv
~/temenv/bin/pip install --upgrade pip
~/temenv/bin/pip install "maturin>=1.7,<2" numpy scipy matplotlib pytest
```

## 2. Clone the simulator and datasets

```sh
mkdir -p ~/repositories/cab-ucf && cd ~/repositories/cab-ucf
git clone https://github.com/cab-ucf/tem_sim.git
git clone https://github.com/cab-ucf/tem_cnt_data.git   # 33 train + 25 eval S*.toml
```

## 3. Build and install `temtwin`

```sh
~/temenv/bin/pip install ~/repositories/cab-ucf/tem_sim/py
~/temenv/bin/python -c "import temtwin; print('temtwin OK')"
```

A quick smoke test (acquires one synthetic frame):

```sh
~/temenv/bin/python - <<'PY'
import temtwin
scope, _ = temtwin.open("cnt-mix", seed=1)
scope.set({"mag": 4e4, "obj.focus": -6e-7})
frame = scope.acquire(0.5)
print("frame", frame.data.shape, "pixel (m)", frame.dx, "t", scope.t)
PY
```

## 4. Run the agent against the real data

```sh
cd /path/to/3.6_ML4M_TEM_CNT_Final
~/temenv/bin/python solution/agent.py \
  --data ~/repositories/cab-ucf/tem_cnt_data \
  --split eval --policies active prior \
  --prior mixture --frames 12 --pixels 384 --seed 19 \
  --out solution/results/digital_twin_mixture
```

`--data` is passed explicitly because the agent's default `DATA` path is
derived relative to the repository layout and may not match yours.

## Notes

- Only the 25 public eval specimens (and 33 train) are available; the encrypted
  test set is not included.
- The build produces a platform-specific wheel (e.g.
  `temtwin-0.1.0-cp39-abi3-macosx_11_0_arm64.whl`); rebuild it per platform.
- Tests that do **not** need the simulator run anywhere with just
  `numpy scipy pytest`: `python3 -m pytest tests/ -q`.
