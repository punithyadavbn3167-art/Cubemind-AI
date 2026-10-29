# CubeMind AI — Research Dashboard & Platform Guide

**CubeMind AI** is a research-oriented 3×3 Rubik's Cube system spanning computer vision, physically correct simulation, classical heuristic search (IDA* + BFS), corner pattern database (PDB), solution verification, empirical benchmarking, and an interactive research dashboard.

---

## 1. Quick Start

### Prerequisites
- Python 3.10+ (Tested on Python 3.14.2)
- Dependencies: `fastapi`, `uvicorn`, `opencv-python`, `numpy`, `pydantic`

### Launch the Research Dashboard
Run the top-level launcher from the project root:

```bash
# Windows PowerShell
$env:PYTHONUTF8=1
python run_dashboard.py --port 8500
```

Open your browser to:
```
http://127.0.0.1:8500
```

---

## 2. Dashboard Architecture

The dashboard provides a decoupled, non-invasive frontend architecture that communicates with the existing Python modules via FastAPI:

```
cubemindai/
├── config/
│   └── settings.py              # Camera, face size, and storage configuration
├── camera/
│   ├── camera.py                # DirectShow webcam acquisition
│   └── capture.py               # 6-face sequence & 360x360 cropping
├── vision/
│   ├── grid.py                  # 3x3 grid extraction (9 stickers)
│   ├── color_detector.py        # Median HSV classification, confidence, ROI, Canny
│   └── scanner.py               # Face inspection runner
├── cube_state/
│   ├── state.py                 # CubeState class (54 stickers across 6 faces)
│   └── converter.py             # Image set -> CubeState converter
├── validation/
│   └── validator.py             # 4-point physical validity checks
├── simulator/
│   ├── cube.py                  # Physically correct 3D vector rotation model
│   └── state_mapper.py          # CubeState <-> simulator state conversion
├── solver/
│   ├── moves.py                 # 18 legal moves, inverses, sequence normalization
│   ├── node.py                  # SearchNode with path recovery
│   ├── result.py                # Standardized SolverResult dataclass
│   ├── search.py                # State hashing, children generation, visited set
│   ├── heuristic_components.py  # Misplaced lower bounds & 40,320-state Corner PDB
│   ├── heuristic.py             # Stronger heuristic API
│   ├── verifier.py              # Independent solution verifier
│   ├── solver.py                # IDA* and BFS search engines
│   └── performance.py           # Benchmark measurement harness
├── data/
│   └── captured_faces/          # Persistent 360x360 cropped face images (Scans 01..10)
├── dashboard/
│   ├── adapter.py               # Non-invasive bridge between Python code and API
│   ├── api.py                   # FastAPI REST router with typed endpoints
│   ├── server.py                # FastAPI web server mounting static UI
│   └── static/
│       ├── index.html           # Single-page shell with 13-item navigation
│       ├── css/dashboard.css    # Clean research dark/light stylesheet
│       └── js/
│           ├── app.js           # Core client controller & router
│           ├── cube_net.js      # Reusable 2D Rubik's cube net renderer
│           └── views/           # Modular views for all 13 sidebar pages
└── run_dashboard.py             # Dashboard launcher script
```

---

## 3. Sidebar Navigation & Module Status

| # | Page | Implementation Status | Description |
|---|---|---|---|
| 1 | **Overview** | **Complete** | Identity, confirmed metrics, pipeline progress stepper, verified activity log |
| 2 | **Camera & Capture** | **Complete** | Real webcam feed, face sequence guide, persistent 360px cropped image cards |
| 3 | **Vision System** | **Complete** | OpenCV 3x3 grid overlay, HSV distance classifier, confidence %, Canny edges |
| 4 | **Cube State** | **Complete** | 54-sticker state inspection, 2D net visualization, center references |
| 5 | **Validation** | **Complete** | 4-point audit (54 total, 9/face, 9/color, 6 unique centers), error reporting |
| 6 | **Cube Simulator** | **Complete** | 18 legal turns, sequence runner, random scrambler, undo, live 2D net |
| 7 | **Solver Lab** | **Complete** | IDA* & BFS, real-time heuristic decomposition, step-by-step playback, verifier |
| 8 | **Verification & Tests** | **Complete** | 30 test suites runner with real console output stream and checkmark tracking |
| 9 | **Benchmark Lab** | **Complete** | Stage 06.18 (50 cases) & 06.15-C (22 cases) data, live benchmark, CSV export |
| 10 | **AI/ML Research** | **Planned** | Honest roadmap (DeepCubeA, value networks, Bellman targets), no fake data |
| 11 | **Visualization & Tutor** | **Partial** | 2D net active; Three.js 3D cube and human CFOP/Fridrich tutor planned |
| 12 | **System Architecture** | **Complete** | Interactive pipeline flowchart, module responsibilities, inputs/outputs |
| 13 | **Settings** | **Complete** | Configuration parameters viewer and environment diagnostics |

---

## 4. Confirmed Classical Solver Benchmarks

### Stage 06.18 — Final Classical Solver Baseline
- **Test Configuration:** 50 randomized test cases across depths 1 to 10 (5 tests per depth), fixed seed 618, 15-second process-level timeout.
- **Results:**
  - Solved: **30 / 50 (60.0%)**
  - Timeouts: **20 / 50 (40.0%)**
  - Invalid / Errors: **0** (100% solution validity on all solved states)
  - Average solve time (solved): **6.0646 seconds**
  - Maximum solve time (solved): **10.9511 seconds**
  - Average expanded nodes (solved): **722.2 nodes**
  - Maximum expanded nodes (solved): **7,649 nodes**
  - Average solution length: **3.23 moves**
- **Depth-Wise Breakdown:**
  - Depths 1–5: **100% solved (5/5 each)**
  - Depth 6: **80% solved (4/5)**
  - Depth 7: **20% solved (1/5)**
  - Depths 8–10: **0% solved (0/5 each — timed out at 15s)**

### Stage 06.15-C — Heuristic Optimization Benchmark
- **Scramble Set:** 22 standard test scrambles from depths 1 to 4.
- **Baseline (Stage 06.14 - Misplaced Stickers Only):**
  - Average expanded nodes: **14,441.36 nodes**
  - Maximum expanded nodes: **317,710 nodes**
- **Optimized (Stage 06.15-B - Corner PDB + Combined Lower Bound):**
  - Average expanded nodes: **30.05 nodes** (**99.79% reduction**)
  - Maximum expanded nodes: **102 nodes** (**99.97% reduction**)
  - Success rate: **100.0% (22/22 solved)**

---

## 5. Verification Commands

Run test suites directly from the terminal with UTF-8 encoding enabled:

```bash
# Set UTF-8 encoding on Windows
$env:PYTHONUTF8=1

# 1. Test Simulator & 1,000 Random Scrambles (Stage 05.10)
python -m simulator.test_simulator

# 2. Test Physical Round-Trip Invariant (Stage 05.12)
python -m simulator.test_round_trip

# 3. Test Move Utilities & Inverses (Stage 06.2)
python -m solver.test_moves

# 4. Test Corner Permutation Pattern Database (40,320 states)
python -m solver.test_corner_pdb

# 5. Test BFS Baseline (Stage 06.4)
python -m solver.test_solver

# 6. Test IDA* Heuristic Search (Stage 06.6)
python -m solver.test_idastar

# 7. Test Independent Solution Verification (Stage 06.8)
python -m solver.test_verifier

# 8. Test Before vs After Heuristic Optimization (Stage 06.15-C)
python -m solver.test_heuristic_benchmark

# 9. Test Real Scanned Cube Pipeline (Stage 06.11)
python -m solver.test_real_cube_solver

# 10. Test Validation Engine
python -m validation.test_validation
```

---

## 6. How to Extend CubeMind AI

1. **Adding Neural Heuristics (Phase 07):**
   - Create a model in `research/model.py`.
   - Implement an evaluation method returning an admissible or bounded heuristic score.
   - Plug into `solver/heuristic.py` under a new function `neural_heuristic(cube)` and register it in `compare_heuristics(cube)`.
   - Update `dashboard/adapter.py` solver options to expose the new algorithm.

2. **Adding 3D WebGL Visualization (Phase 08):**
   - Include `three.min.js` and `orbit-controls.js` in `dashboard/static/index.html`.
   - Replace the 2D SVG canvas in `dashboard/static/js/views/visualization.js` with a Three.js scene subscribed to `simulator_session.get_current()`.

---

## 7. Integrity & Non-Fabrication Rules

- **Zero Synthetic Metrics:** No fake loss curves, accuracy ratings, or synthetic training epochs are displayed.
- **Process-Level Timeouts:** All solver timeouts are verified at the operating-system process level.
- **Independent Verification:** Every solver solution must independently execute on a fresh simulator instance and return `is_solved() == True` before being marked verified.
