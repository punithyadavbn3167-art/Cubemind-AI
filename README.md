# CubeMind AI

### Research-Oriented AI Platform for Understanding, Solving, Analyzing, and Teaching Rubik's Cube Strategies

CubeMind AI is an AI research platform designed to understand Rubik's Cube states, solve them using search algorithms, learn from solving data, and investigate how machine learning can improve search efficiency.

The project combines computer vision, cube simulation, classical search, machine learning, hybrid search algorithms, benchmarking and interactive visualization.

---

## 1. Project Objectives

- Capture and recognize Rubik's Cube faces using computer vision.
- Convert visual observations into a structured cube representation.
- Validate cube states before solving.
- Develop a custom Rubik's Cube simulator and solver.
- Apply machine learning to estimate cube-solving difficulty.
- Integrate ML predictions with classical search.
- Develop an adaptive mechanism for selecting solving strategies.
- Evaluate algorithms through reproducible experiments.

## 2. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Numerical Computing | NumPy, Pandas |
| Computer Vision | OpenCV |
| Machine Learning | Scikit-learn, PyTorch |
| Interface | Streamlit, HTML, CSS, JavaScript |
| Visualization | 3D Cube Visualization, Charts |
| Development | Git, GitHub |
| Experimentation | CSV, JSON, Statistical Analysis |

## 3. System Architecture

```text
Camera Input
     |
     v
Computer Vision
     |
     v
Cube Face Recognition
     |
     v
Cube State Representation
     |
     v
Cube State Validation
     |
     v
Cube Simulator
     |
     v
Classical IDA* Solver
     |
     v
ML Distance Prediction
     |
     v
Batch Hybrid IDA* Solver
     |
     v
Adaptive Solver Selection
     |
     v
Solution Verification
     |
     v
Visualization and Analysis
```

## 4. Development Progress

### Phase 1: Computer Vision and Cube Recognition

- Implemented cube-face image capture.
- Organized captured face images.
- Developed image-processing and color-recognition logic.
- Applied CLAHE to improve image contrast.
- Used ROI-based color sampling to improve recognition.
- Implemented cube-state construction.
- Added cube-state validation.

**Validation result:** 54 out of 54 stickers were recognized and validated in the tested scan.

### Phase 2: Cube Simulator

Developed a custom Rubik's Cube simulator.

Implemented:
- Cube state representation.
- Face rotation operations.
- Move and inverse-move operations.
- Cube scrambling.
- State transformations.
- Simulation testing.

**Testing:** 1,000 scramble tests.

### Phase 3: Classical Search Solver

Implemented a custom IDA* search solver.

Key components:
- Iterative Deepening A*.
- Depth-first search.
- Heuristic-based search.
- Search threshold management.
- Move exploration and pruning.
- Corner permutation Pattern Database (PDB).

The corner permutation PDB contains 40,320 possible corner permutations.

**Initial benchmark:** 50 tests, 30 solved, 20 timeouts, giving a 60% solving success rate.

### Phase 4: Machine Learning Distance Prediction

Created a dataset of 3,502 cube states.

Dataset distribution:

| Distance | States |
|---|---:|
| 0 | 1 |
| 1 | 18 |
| 2 | 243 |
| 3 | 3,240 |
| **Total** | **3,502** |

Developed a 335-dimensional feature representation:

- 324 one-hot sticker features.
- 11 engineered cube features.

Models evaluated:
- Random Forest Regressor.
- Gradient Boosting Regressor.
- PyTorch-based CubeDistanceMLP.

Training evaluation:

| Model | Test R² |
|---|---:|
| Random Forest | 0.9669 |
| Gradient Boosting | 0.9857 |
| MLP | 0.5578 |

The MLP achieved a rounded-distance accuracy of approximately 98.29% on its baseline test evaluation.

An independent evaluation also tested states at distances 4–7.

**Important:** Strong performance on the short-distance training distribution does not establish generalization to longer scramble distances.

### Phase 5: ML-Guided Hybrid IDA*

Integrated ML predictions into the classical IDA* search.

The ML model ranks candidate successor states, while the classical heuristic continues to control search thresholds and pruning.

Developed:
- Single-inference hybrid search.
- Batch-inference hybrid search.
- Prediction caching.
- Search statistics.
- Independent solution verification.

Example:

```text
Input: R U F

Solution: F' U' R'

Nodes expanded: 4
ML predictions: 49
Inference batches: 3
Verified: True
```

### Phase 6: Adaptive Solver Selector

Developed an adaptive selector to predict whether Classical IDA* or Batch Hybrid IDA* is likely to perform better.

Feature development:

| Version | Features | Dataset |
|---|---:|---:|
| V1 | 11 | 60 states |
| V2 | 16 | 60 states |
| Expanded dataset | 16 | 400 states |

V2 added five additional cubie-based features to the original feature set.

Initial selector evaluation:

| Metric | V1 | V2 |
|---|---:|---:|
| Correct predictions | 35/60 | 39/60 |
| Accuracy | 58.33% | 65.00% |

The improvement was 6.67 percentage points on this small evaluation dataset. Statistical testing did not establish a significant improvement.

An expanded dataset of 400 unique cube states was subsequently constructed for further experimentation.

### Phase 7: Large-Scale Solver Benchmark

Conducted a paired benchmark comparing Classical IDA* and Batch Hybrid IDA*.

**Experimental configuration**

| Parameter | Value |
|---|---:|
| Unique cube states | 400 |
| Difficulty groups | 4 |
| States per group | 100 |
| Repetitions per state | 3 |
| Solvers | 2 |
| Total runs | 2,400 |
| Maximum search depth | 10 |
| Timeout per run | 10 seconds |

Difficulty groups:

| Group | Scramble Length | States |
|---|---|---:|
| A | 3–4 moves | 100 |
| B | 5–6 moves | 100 |
| C | 7–8 moves | 100 |
| D | 9–10 moves | 100 |

Each cube state was evaluated three times by both solvers.

#### Benchmark Results

| Metric | Classical IDA* | Batch Hybrid IDA* |
|---|---:|---:|
| Total runs | 1,200 | 1,200 |
| Verified solved | 614 | 652 |
| Timeouts | 586 | 548 |
| Success rate | 51.17% | 54.33% |
| Mean nodes expanded | 1,991.67 | 1,493.64 |
| Median nodes expanded | 186 | 61 |
| Mean successful runtime | 0.9332 s | 0.9396 s |
| Mean solution length | 4.26 | 4.38 |

#### Key Observations

1. Batch Hybrid IDA* solved 38 more benchmark runs.
2. Success rate increased by 3.17 percentage points.
3. Mean node expansion decreased by approximately 25.02%.
4. Median node expansion decreased by approximately 67.20%.
5. Mean successful runtime was approximately 0.68% slower for the hybrid solver.
6. Hybrid solutions were slightly longer on average.

These findings suggest that ML-guided move ordering can reduce search effort and improve solving success under the tested configuration. However, an overall runtime advantage was not established.

#### Paired Statistical Analysis

The 1,200 matched solver pairs produced:

| Outcome | Pairs |
|---|---:|
| Both solved | 603 |
| Hybrid only solved | 49 |
| Classical only solved | 11 |
| Neither solved | 537 |
| **Total** | **1,200** |

State-level analysis:

- 400 unique states.
- Hybrid performed better on 18 states.
- Classical performed better on 5 states.
- 377 states had equal success counts across repetitions.
- Mean state-level success improvement: +3.17 percentage points.
- Bootstrap 95% confidence interval: +1.17 to +5.33 percentage points.

Runtime analysis of jointly successful states did not establish a consistent overall runtime advantage.

#### Dataset Integrity

The benchmark dataset was checked for:

- 2,400 total records.
- 1,200 unique state-repetition pairs.
- Exactly two solver records per pair.
- 400 unique cube states.
- Three repetitions per state.
- No duplicate run keys.
- No input mismatches between paired runs.
- Zero verification failures.
- Zero solver errors.

One anomalous parent-observed timeout duration was retained in the raw data and identified for transparency. Timeout records are excluded from successful solver-runtime averages.

## 5. Research Findings So Far

The experiments provide evidence that:

- Classical IDA* can be enhanced with ML-guided move ordering.
- Batch inference is a practical way to evaluate multiple candidate states.
- ML guidance can reduce node expansion in the tested benchmark.
- Improved search efficiency does not automatically translate into lower wall-clock runtime.
- Solver performance varies with scramble difficulty.
- Adaptive solver selection is a promising direction, but needs further validation.

## 6. Repository Structure

```text
CubeMind-AI/
|
+-- ai/
|   +-- models/
|   |   +-- distance prediction models
|   |   +-- hybrid IDA* implementation
|   |   +-- adaptive selector
|   |   +-- benchmark scripts
|   |   +-- statistical analysis
|
+-- data/
|   +-- ml/
|   |   +-- datasets
|   |   +-- benchmark_results/
|   |   +-- model evaluation data
|
+-- dashboard/
|   +-- server.py
|   +-- static/
|       +-- index.html
|
+-- vision/
|
+-- solver/
|
+-- simulator/
|
+-- README.md
+-- .gitignore
```

*Note: This is a high-level structure; update directory names to match the current repository.*

## 7. Current Research Status

**Completed work**
- Cube recognition and validation pipeline.
- Cube simulator and move operations.
- Classical IDA* solver.
- Corner permutation PDB.
- ML distance prediction experiments.
- Single and batch hybrid IDA*.
- Adaptive selector V1 and V2 experiments.
- Expanded 400-state dataset.
- 2,400-run paired benchmark.
- Benchmark integrity and statistical analysis.

**Research report in progress**
- Experimental methodology.
- Solver architecture.
- Dataset construction and reproducibility.
- Detailed benchmark results.
- Statistical interpretation.
- Limitations and future work.

## 8. Future Work

- Improve solving performance on difficult cube states.
- Improve adaptive selector generalization.
- Evaluate additional ML architectures.
- Investigate reinforcement learning approaches.
- Explore alternative search methods such as A*, Dijkstra, DQN and MCTS.
- Improve 3D cube visualization.
- Integrate the complete pipeline into an interactive dashboard.
- Extend testing to larger and more diverse cube-state datasets.
- Investigate deployment and real-time camera-to-solution workflows.

## 9. Project Vision

CubeMind AI aims to become a research-oriented AI platform that combines computer vision, machine learning, search algorithms and interactive learning to understand and solve Rubik's Cube problems.

The long-term objective is to develop a custom AI solving ecosystem that can extend beyond traditional algorithm-based cube solvers into intelligent search, adaptive decision-making and robotics applications.

---

**Project:** CubeMind AI  
**Category:** Artificial Intelligence / Machine Learning / Computer Vision  
**Primary Language:** Python  
**Research Focus:** ML-Guided Search and Adaptive Rubik's Cube Solving
