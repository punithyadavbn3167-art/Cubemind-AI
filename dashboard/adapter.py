"""
CubeMind AI - Dashboard Adapter Module
Provides a clean, non-invasive bridge between the existing Python research code
and the modern web dashboard interface.
"""

import os
import sys
import time
import base64
import threading
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional

_camera_lock = threading.Lock()

# Ensure project root and vision directory are in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
VISION_DIR = PROJECT_ROOT / "vision"

for p in [str(PROJECT_ROOT), str(VISION_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

import cv2
import numpy as np

# Core CubeMind AI imports
import config.settings as settings
from cube_state.state import CubeState
from cube_state.converter import detect_face, FACE_NAMES
import validation.validator as validator
from simulator.cube import Cube, VALID_FACE_MOVES
from simulator.state_mapper import cube_state_to_simulator_state
from solver.moves import VALID_MOVES, parse_sequence, inverse_move, inverse_sequence
from solver.solver import BFSSolver, IDAStarSolver
from solver.heuristic_components import heuristic_components, get_corner_pdb
from solver.verifier import verify_solution, verification_report
import solver.performance as performance_bench


class SimulatorSession:
    """Manages an interactive session of the simulator with history tracking."""

    def __init__(self):
        self.cube = Cube()
        self.history: List[Dict[str, Any]] = []
        self._record_state("Initial (Solved)")

    def _record_state(self, action: str):
        self.history.append({
            "action": action,
            "timestamp": time.time(),
            "state": self.cube.get_state(),
            "is_solved": self.cube.is_solved()
        })

    def get_current(self) -> Dict[str, Any]:
        return {
            "state": self.cube.get_state(),
            "is_solved": self.cube.is_solved(),
            "history_length": len(self.history),
            "history": [{"action": h["action"]} for h in self.history[-30:]]
        }

    def move(self, notation: str) -> Dict[str, Any]:
        self.cube.move(notation)
        self._record_state(notation)
        return self.get_current()

    def execute_sequence(self, sequence: str) -> Dict[str, Any]:
        moves = self.cube.execute_sequence(sequence)
        self._record_state(f"Sequence: {' '.join(moves)}")
        return self.get_current()

    def scramble(self, length: int = 10) -> Dict[str, Any]:
        seq = self.cube.scramble(length=length)
        self._record_state(f"Scramble ({length}): {seq}")
        res = self.get_current()
        res["scramble_sequence"] = seq
        return res

    def reset(self) -> Dict[str, Any]:
        self.cube.reset()
        self.history.clear()
        self._record_state("Reset to Solved")
        return self.get_current()

    def set_state(self, state_dict: Dict[str, List[str]]) -> Dict[str, Any]:
        self.cube.set_state(state_dict)
        self._record_state("Custom State Loaded")
        return self.get_current()

    def load_scan(self, scan_number: int) -> Dict[str, Any]:
        val = validate_scan(scan_number)
        if not val["is_valid"]:
            err_summary = "; ".join(val["errors"])
            raise ValueError(
                f"Scan {scan_number:02d} is not valid ({err_summary}). "
                f"State mapping requires 6 unique center stickers (e.g. Scan 01 or Scan 07)."
            )
        cube_state = get_scan_cube_state(scan_number)
        sim_state = cube_state_to_simulator_state(cube_state)
        self.cube.set_state(sim_state)
        self._record_state(f"Loaded Scan {scan_number:02d}")
        return self.get_current()

    def undo(self) -> Dict[str, Any]:
        if len(self.history) <= 1:
            return self.get_current()
        last_action = self.history[-1]["action"]
        if last_action in VALID_MOVES:
            inv = inverse_move(last_action)
            self.cube.move(inv)
            self.history.pop()  # remove undone move
            return self.get_current()
        elif len(self.history) > 1:
            # Revert to previous recorded state
            self.history.pop()
            prev_state = self.history[-1]["state"]
            self.cube.set_state(prev_state)
            return self.get_current()
        return self.get_current()


# Singleton simulator session
simulator_session = SimulatorSession()


# ============================================================
# SYSTEM OVERVIEW & METRICS
# ============================================================

def get_system_overview() -> Dict[str, Any]:
    scans = list_available_scans()
    test_files = list_test_suites()

    # Verified historical metrics from Stage 06.18
    return {
        "project_name": "CubeMind AI",
        "tagline": "Research-Oriented AI Platform for Understanding, Solving, Analyzing, and Teaching Rubik's Cube Strategies",
        "current_stage": "Stage 06.18 - Final Classical Solver Baseline",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "modules": {
            "total": 12,
            "implemented": 8,
            "partial": 2,
            "planned": 2
        },
        "tests": {
            "total_suites": len(test_files),
            "implemented_suites": len(test_files),
            "verified_passing_categories": ["Simulator", "State", "Validation", "Moves", "PDB", "IDA*", "BFS", "Verifier"]
        },
        "classical_solver_benchmark_06_18": {
            "experiment": "Stage 06.18 Final Classical Solver Benchmark",
            "date": "Verified Baseline",
            "seed": 618,
            "total_cases": 50,
            "solved": 30,
            "timed_out": 20,
            "invalid_cases": 0,
            "error_cases": 0,
            "success_rate_pct": 60.0,
            "average_nodes": 722.2,
            "max_nodes": 7649,
            "average_solve_time_sec": 6.0646,
            "max_solve_time_sec": 10.9511,
            "average_solution_moves": 3.23
        },
        "heuristic_optimization_benchmark_06_15": {
            "experiment": "Stage 06.15-C Before vs After Heuristic Optimization",
            "scrambles_count": 22,
            "baseline_avg_nodes": 14441.36,
            "optimized_avg_nodes": 30.05,
            "reduction_pct": 99.79,
            "success_rate_pct": 100.0
        },
        "active_scan": settings.SCAN_NUMBER,
        "available_scans_count": len(scans),
        "corner_pdb_states": 40320
    }


def get_pipeline_stages() -> List[Dict[str, Any]]:
    return [
        {
            "id": "camera",
            "name": "Camera Capture",
            "status": "Complete",
            "badge": "complete",
            "description": "Six-face guided capture with 360x360 center square cropping.",
            "file": "camera/capture.py",
            "page": "camera"
        },
        {
            "id": "vision",
            "name": "Computer Vision",
            "status": "Complete",
            "badge": "complete",
            "description": "3x3 grid extraction, noise filtering, HSV color detector, confidence estimation.",
            "file": "vision/color_detector.py",
            "page": "vision"
        },
        {
            "id": "state",
            "name": "Cube State",
            "status": "Complete",
            "badge": "complete",
            "description": "CubeState data structure holding 54 stickers across 6 faces.",
            "file": "cube_state/state.py",
            "page": "state"
        },
        {
            "id": "validation",
            "name": "Validation",
            "status": "Complete",
            "badge": "complete",
            "description": "54-sticker verification, 9/face, 9/color, 6 unique center stickers.",
            "file": "validation/validator.py",
            "page": "validation"
        },
        {
            "id": "simulator",
            "name": "Cube Simulator",
            "status": "Complete",
            "badge": "complete",
            "description": "Physically correct 3D vector rotation simulation for all 18 standard moves.",
            "file": "simulator/cube.py",
            "page": "simulator"
        },
        {
            "id": "solver",
            "name": "Classical Solver",
            "status": "Complete",
            "badge": "complete",
            "description": "BFS baseline & IDA* search with 40,320-state Corner Pattern Database.",
            "file": "solver/solver.py",
            "page": "solver"
        },
        {
            "id": "aiml",
            "name": "AI/ML Heuristics",
            "status": "Planned",
            "badge": "planned",
            "description": "Deep learning cost-to-go estimators and neural heuristics (DeepCubeA).",
            "file": "solver/ (future)",
            "page": "aiml"
        },
        {
            "id": "rl",
            "name": "Reinforcement Learning",
            "status": "Planned",
            "badge": "planned",
            "description": "Autodidactic iteration and policy/value reinforcement learning models.",
            "file": "rl/ (future)",
            "page": "aiml"
        },
        {
            "id": "verification",
            "name": "Verification",
            "status": "Complete",
            "badge": "complete",
            "description": "Independent solution execution on clean virtual cube and state protection.",
            "file": "solver/verifier.py",
            "page": "tests"
        },
        {
            "id": "visualization",
            "name": "Visualization & Tutor",
            "status": "Partial",
            "badge": "partial",
            "description": "2D Net visualization complete; 3D WebGL renderer and CFOP tutor planned.",
            "file": "dashboard/static/js/cube_net.js",
            "page": "visualization"
        },
        {
            "id": "benchmark",
            "name": "Benchmark Lab",
            "status": "Complete",
            "badge": "complete",
            "description": "Stage 06.18 50-case benchmark and Stage 06.15-C optimization test harness.",
            "file": "solver/test_final_classical_benchmark.py",
            "page": "benchmark"
        },
        {
            "id": "deployment",
            "name": "Web Dashboard",
            "status": "In Progress",
            "badge": "inprogress",
            "description": "Research-grade FastAPI and interactive modern frontend dashboard.",
            "file": "dashboard/server.py",
            "page": "overview"
        }
    ]


# ============================================================
# CAMERA & CAPTURE ADAPTER
# ============================================================

def list_available_scans() -> List[Dict[str, Any]]:
    save_dir = PROJECT_ROOT / settings.SAVE_DIRECTORY
    if not save_dir.exists():
        return []

    scans: Dict[int, List[str]] = {}
    for f in save_dir.glob("*.jpg"):
        parts = f.stem.split("_")
        if len(parts) >= 2:
            try:
                num = int(parts[0])
                face = parts[1]
                if num not in scans:
                    scans[num] = []
                scans[num].append(face)
            except ValueError:
                continue

    result = []
    for num in sorted(scans.keys()):
        faces = scans[num]
        complete = len(set(faces) & set(FACE_NAMES)) == 6
        result.append({
            "scan_number": num,
            "prefix": f"{num:02d}",
            "faces_count": len(faces),
            "complete": complete,
            "faces": sorted(faces)
        })
    return result


def get_scan_face_path(scan_number: int, face_name: str) -> Optional[Path]:
    p = PROJECT_ROOT / settings.SAVE_DIRECTORY / f"{scan_number:02d}_{face_name.lower()}.jpg"
    return p if p.exists() else None


def capture_webcam_face(face_name: str, scan_number: Optional[int] = None) -> Dict[str, Any]:
    """Capture one face from the webcam with 360x360 center cropping."""
    if face_name.lower() not in FACE_NAMES:
        raise ValueError(f"Invalid face name: {face_name}")

    if scan_number is None:
        scan_number = settings.SCAN_NUMBER

    save_dir = PROJECT_ROOT / settings.SAVE_DIRECTORY
    save_dir.mkdir(parents=True, exist_ok=True)

    with _camera_lock:
        cap = cv2.VideoCapture(settings.CAMERA_INDEX, cv2.CAP_DSHOW)
        if not cap.isOpened():
            raise RuntimeError(f"Could not open camera at index {settings.CAMERA_INDEX}")

        try:
            # Let DirectShow stabilize and flush any stale buffer
            for _ in range(3):
                ret, frame = cap.read()
            if not ret or frame is None:
                raise RuntimeError("Failed to read frame from camera")

            height, width = frame.shape[:2]
            box_size = 360
            center_x = width // 2
            center_y = height // 2

            x1 = max(0, center_x - box_size // 2)
            y1 = max(0, center_y - box_size // 2)
            x2 = min(width, center_x + box_size // 2)
            y2 = min(height, center_y + box_size // 2)

            cropped = frame[y1:y2, x1:x2]
            filename = save_dir / f"{scan_number:02d}_{face_name.lower()}.jpg"
            cv2.imwrite(str(filename), cropped)

            return {
                "success": True,
                "scan_number": scan_number,
                "face": face_name.lower(),
                "file": str(filename.relative_to(PROJECT_ROOT)),
                "shape": list(cropped.shape)
            }
        finally:
            cap.release()
            time.sleep(0.05)


def check_webcam_status() -> Dict[str, Any]:
    with _camera_lock:
        try:
            cap = cv2.VideoCapture(settings.CAMERA_INDEX, cv2.CAP_DSHOW)
            opened = cap.isOpened()
            if opened:
                ret, frame = cap.read()
                cap.release()
                time.sleep(0.05)
                return {
                    "available": True,
                    "index": settings.CAMERA_INDEX,
                    "read_success": bool(ret),
                    "resolution": [int(frame.shape[1]), int(frame.shape[0])] if (ret and frame is not None) else None
                }
            return {"available": False, "index": settings.CAMERA_INDEX, "error": "Camera could not be opened"}
        except Exception as e:
            return {"available": False, "index": settings.CAMERA_INDEX, "error": str(e)}


# ============================================================
# VISION ADAPTER
# ============================================================

def image_to_base64(img: np.ndarray) -> str:
    _, buffer = cv2.imencode(".jpg", img)
    return f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"


def analyze_face(scan_number: int, face_name: str) -> Dict[str, Any]:
    from vision.grid import extract_grid
    from vision.color_detector import detect_color, get_debug_views

    face_path = get_scan_face_path(scan_number, face_name)
    if not face_path:
        raise FileNotFoundError(f"Image for scan {scan_number:02d} face {face_name} not found")

    image = cv2.imread(str(face_path))
    if image is None:
        raise RuntimeError(f"Could not read image: {face_path}")

    start_time = time.perf_counter()
    stickers = extract_grid(image)

    sticker_results = []
    colors_grid = []

    # Overlay grid on image for visualization
    annotated = image.copy()
    h, w = image.shape[:2]
    cw, ch = w // 3, h // 3

    for idx, sticker in enumerate(stickers):
        color, conf, hsv = detect_color(sticker)
        colors_grid.append(color)

        filtered, center_roi, edges = get_debug_views(sticker)

        row = idx // 3
        col = idx % 3
        x1, y1 = col * cw, row * ch
        x2, y2 = (col + 1) * cw, (row + 1) * ch

        # Draw green bounding box & label on annotated image
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            annotated,
            f"{color} {int(conf * 100)}%",
            (x1 + 8, y1 + 26),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        sticker_results.append({
            "index": idx,
            "row": row,
            "col": col,
            "color": color,
            "confidence": round(conf, 3),
            "confidence_pct": round(conf * 100, 1),
            "hsv": [round(float(v), 1) for v in hsv] if hsv else None,
            "is_center": (idx == 4),
            "patch_b64": image_to_base64(sticker),
            "center_roi_b64": image_to_base64(center_roi),
            "edges_b64": image_to_base64(edges)
        })

    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

    return {
        "scan_number": scan_number,
        "face": face_name.lower(),
        "processing_time_ms": elapsed_ms,
        "detected_colors": colors_grid,
        "center_color": colors_grid[4] if len(colors_grid) > 4 else "?",
        "stickers": sticker_results,
        "raw_image_b64": image_to_base64(image),
        "annotated_image_b64": image_to_base64(annotated)
    }


# ============================================================
# CUBE STATE ADAPTER
# ============================================================

def get_scan_cube_state(scan_number: int) -> CubeState:
    folder = PROJECT_ROOT / settings.SAVE_DIRECTORY
    prefix = f"{scan_number:02d}"
    faces = {}

    for face_name in FACE_NAMES:
        image_path = folder / f"{prefix}_{face_name}.jpg"
        if not image_path.exists():
            raise FileNotFoundError(f"Missing face file: {image_path.name}")
        faces[face_name] = detect_face(image_path)

    return CubeState(
        front=faces["front"],
        right=faces["right"],
        back=faces["back"],
        left=faces["left"],
        up=faces["up"],
        down=faces["down"]
    )


def get_cube_state_dict(scan_number: int) -> Dict[str, Any]:
    cube_state = get_scan_cube_state(scan_number)

    faces_data = {}
    for name in FACE_NAMES:
        faces_data[name] = getattr(cube_state, name)

    centers = {name: faces_data[name][4] for name in FACE_NAMES}
    all_stickers = cube_state.all_stickers()

    from collections import Counter
    counts = dict(Counter(all_stickers))

    return {
        "scan_number": scan_number,
        "faces": faces_data,
        "centers": centers,
        "total_stickers": len(all_stickers),
        "color_counts": counts,
        "face_names": FACE_NAMES
    }


# ============================================================
# VALIDATION ADAPTER
# ============================================================

def validate_scan(scan_number: int) -> Dict[str, Any]:
    cube_state = get_scan_cube_state(scan_number)
    faces = {name: getattr(cube_state, name).copy() for name in FACE_NAMES}

    all_colors = []
    face_checks = {}
    face_valid = True

    for face_name, colors in faces.items():
        count = len(colors)
        valid = (count == 9)
        if not valid:
            face_valid = False
        face_checks[face_name] = {
            "count": count,
            "valid": valid,
            "center": colors[4] if count > 4 else None
        }
        all_colors.extend(colors)

    total_stickers = len(all_colors)
    total_valid = (total_stickers == 54)

    from collections import Counter
    counts = Counter(all_colors)

    color_checks = {}
    color_valid = True
    for c, exp in validator.EXPECTED_COLORS.items():
        actual = counts.get(c, 0)
        c_valid = (actual == exp)
        if not c_valid:
            color_valid = False
        color_checks[c] = {
            "color": c,
            "name": {"W": "White", "Y": "Yellow", "R": "Red", "O": "Orange", "B": "Blue", "G": "Green"}.get(c, c),
            "actual": actual,
            "expected": exp,
            "valid": c_valid
        }

    unknown_count = counts.get("?", 0)
    has_unknown = (unknown_count > 0)
    if has_unknown:
        color_valid = False

    centers = {name: colors[4] for name, colors in faces.items() if len(colors) > 4}
    unique_centers = len(set(centers.values()))
    center_valid = (unique_centers == 6 and "?" not in centers.values())

    is_overall_valid = face_valid and color_valid and center_valid and total_valid

    errors = []
    if not face_valid:
        errors.append("One or more faces do not have exactly 9 stickers.")
    if not total_valid:
        errors.append(f"Total sticker count is {total_stickers}, expected 54.")
    if has_unknown:
        errors.append(f"Contains {unknown_count} unclassified (?) sticker(s).")
    if not color_valid:
        errors.append("Color distribution does not match exactly 9 of each color (W, Y, R, O, B, G).")
    if not center_valid:
        errors.append(f"Found {unique_centers} unique center colors, expected 6 unique centers without unknowns.")

    return {
        "scan_number": scan_number,
        "is_valid": is_overall_valid,
        "face_checks": face_checks,
        "total_stickers": total_stickers,
        "color_counts": color_checks,
        "centers": centers,
        "unique_centers_count": unique_centers,
        "errors": errors
    }


# ============================================================
# SOLVER ADAPTER
# ============================================================

def get_current_heuristics(cube: Optional[Cube] = None) -> Dict[str, Any]:
    if cube is None:
        cube = simulator_session.cube

    info = heuristic_components(cube)
    return {
        "misplaced_stickers": info["misplaced_stickers"],
        "misplaced_corners": info["misplaced_corners"],
        "misplaced_edges": info["misplaced_edges"],
        "sticker_lower_bound": info["sticker_lower_bound"],
        "corner_lower_bound": info["corner_lower_bound"],
        "edge_lower_bound": info["edge_lower_bound"],
        "corner_pdb_bound": info["corner_pdb_bound"],
        "combined_lower_bound": info["combined_lower_bound"],
        "corner_pdb_states": 40320
    }


def solve_cube(
    algorithm: str = "IDA*",
    max_depth: int = 10,
    scramble: Optional[str] = None,
    use_session_cube: bool = True
) -> Dict[str, Any]:
    """
    Solves a cube with the chosen algorithm and produces step-by-step
    trace states for playback in the UI.
    """
    if scramble:
        cube = Cube()
        cube.execute_sequence(scramble)
    elif use_session_cube:
        cube = Cube()
        cube.set_state(simulator_session.cube.get_state())
    else:
        cube = Cube()

    if algorithm.upper() == "BFS":
        solver = BFSSolver(max_depth=min(max_depth, 6))
    else:
        solver = IDAStarSolver(max_depth=max_depth)

    heuristics_before = get_current_heuristics(cube)

    start_time = time.perf_counter()
    result = solver.solve(cube)
    elapsed = time.perf_counter() - start_time

    # Verification
    verified = False
    if result.solved:
        verified = verify_solution(cube, result.moves)

    # Generate step-by-step playback states
    playback_steps = []
    tracer_cube = Cube()
    tracer_cube.set_state(cube.get_state())

    playback_steps.append({
        "step": 0,
        "move": "Initial",
        "state": tracer_cube.get_state(),
        "is_solved": tracer_cube.is_solved()
    })

    if result.solved and result.moves:
        for idx, m in enumerate(result.moves, start=1):
            tracer_cube.move(m)
            playback_steps.append({
                "step": idx,
                "move": m,
                "state": tracer_cube.get_state(),
                "is_solved": tracer_cube.is_solved()
            })

    return {
        "algorithm": result.algorithm,
        "solved": result.solved,
        "moves": result.moves,
        "move_count": result.move_count,
        "solution_string": result.solution,
        "nodes_expanded": result.nodes_expanded,
        "time_seconds": round(elapsed, 4),
        "verified": verified,
        "heuristics": heuristics_before,
        "playback_steps": playback_steps
    }


# ============================================================
# TEST SUITE RUNNER
# ============================================================

def list_test_suites() -> List[Dict[str, Any]]:
    test_files = sorted((PROJECT_ROOT).glob("**/test_*.py"))
    suites = []

    for f in test_files:
        rel = f.relative_to(PROJECT_ROOT)
        module_name = str(rel).replace("\\", ".").replace("/", ".").replace(".py", "")
        parts = rel.parts
        category = parts[0] if len(parts) > 1 else "root"

        suites.append({
            "id": module_name,
            "filename": str(rel),
            "category": category,
            "name": f.stem.replace("test_", "").replace("_", " ").title(),
            "path": str(f)
        })
    return suites


def run_single_test_suite(module_name: str, timeout_sec: int = 30) -> Dict[str, Any]:
    start_time = time.perf_counter()
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    cmd = [sys.executable, "-m", module_name]

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(PROJECT_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_sec
        )
        elapsed = time.perf_counter() - start_time
        passed = (proc.returncode == 0)

        # Count check marks in stdout
        checks_count = proc.stdout.count("✓")

        return {
            "module": module_name,
            "passed": passed,
            "returncode": proc.returncode,
            "elapsed_sec": round(elapsed, 3),
            "checks_passed": checks_count,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timed_out": False
        }
    except subprocess.TimeoutExpired:
        elapsed = time.perf_counter() - start_time
        return {
            "module": module_name,
            "passed": False,
            "returncode": -1,
            "elapsed_sec": round(elapsed, 3),
            "checks_passed": 0,
            "stdout": "",
            "stderr": f"Test timed out after {timeout_sec} seconds",
            "timed_out": True
        }
    except Exception as e:
        elapsed = time.perf_counter() - start_time
        return {
            "module": module_name,
            "passed": False,
            "returncode": -1,
            "elapsed_sec": round(elapsed, 3),
            "checks_passed": 0,
            "stdout": "",
            "stderr": str(e),
            "timed_out": False
        }


# ============================================================
# BENCHMARK LAB ADAPTER
# ============================================================

def get_historical_benchmarks() -> Dict[str, Any]:
    # Stage 06.18 Final Classical Solver Benchmark
    depth_breakdown_06_18 = [
        {"depth": 1, "tests": 5, "solved": 5, "timeouts": 0, "invalid": 0, "errors": 0, "rate_pct": 100.0},
        {"depth": 2, "tests": 5, "solved": 5, "timeouts": 0, "invalid": 0, "errors": 0, "rate_pct": 100.0},
        {"depth": 3, "tests": 5, "solved": 5, "timeouts": 0, "invalid": 0, "errors": 0, "rate_pct": 100.0},
        {"depth": 4, "tests": 5, "solved": 5, "timeouts": 0, "invalid": 0, "errors": 0, "rate_pct": 100.0},
        {"depth": 5, "tests": 5, "solved": 5, "timeouts": 0, "invalid": 0, "errors": 0, "rate_pct": 100.0},
        {"depth": 6, "tests": 5, "solved": 4, "timeouts": 1, "invalid": 0, "errors": 0, "rate_pct": 80.0},
        {"depth": 7, "tests": 5, "solved": 1, "timeouts": 4, "invalid": 0, "errors": 0, "rate_pct": 20.0},
        {"depth": 8, "tests": 5, "solved": 0, "timeouts": 5, "invalid": 0, "errors": 0, "rate_pct": 0.0},
        {"depth": 9, "tests": 5, "solved": 0, "timeouts": 5, "invalid": 0, "errors": 0, "rate_pct": 0.0},
        {"depth": 10, "tests": 5, "solved": 0, "timeouts": 5, "invalid": 0, "errors": 0, "rate_pct": 0.0},
    ]

    # Stage 06.15-C 22 Before vs After Scrambles
    scrambles_06_15 = [
        {"id": 1, "scramble": "R", "moves": 1, "nodes": 9, "time": 5.718767, "status": "SOLVED"},
        {"id": 2, "scramble": "U", "moves": 1, "nodes": 3, "time": 0.000712, "status": "SOLVED"},
        {"id": 3, "scramble": "F", "moves": 1, "nodes": 15, "time": 0.003721, "status": "SOLVED"},
        {"id": 4, "scramble": "L", "moves": 1, "nodes": 12, "time": 0.002856, "status": "SOLVED"},
        {"id": 5, "scramble": "D", "moves": 1, "nodes": 6, "time": 0.001269, "status": "SOLVED"},
        {"id": 6, "scramble": "B", "moves": 1, "nodes": 18, "time": 0.004366, "status": "SOLVED"},
        {"id": 7, "scramble": "R U", "moves": 2, "nodes": 11, "time": 0.003075, "status": "SOLVED"},
        {"id": 8, "scramble": "F R", "moves": 2, "nodes": 23, "time": 0.005506, "status": "SOLVED"},
        {"id": 9, "scramble": "U L", "moves": 2, "nodes": 14, "time": 0.003209, "status": "SOLVED"},
        {"id": 10, "scramble": "D B", "moves": 2, "nodes": 23, "time": 0.006768, "status": "SOLVED"},
        {"id": 11, "scramble": "R U F", "moves": 3, "nodes": 25, "time": 0.006429, "status": "SOLVED"},
        {"id": 12, "scramble": "L D B", "moves": 3, "nodes": 34, "time": 0.010527, "status": "SOLVED"},
        {"id": 13, "scramble": "R F U", "moves": 3, "nodes": 25, "time": 0.006067, "status": "SOLVED"},
        {"id": 14, "scramble": "B L D", "moves": 3, "nodes": 34, "time": 0.008957, "status": "SOLVED"},
        {"id": 15, "scramble": "R U R'", "moves": 3, "nodes": 18, "time": 0.004240, "status": "SOLVED"},
        {"id": 16, "scramble": "F R U'", "moves": 3, "nodes": 24, "time": 0.007222, "status": "SOLVED"},
        {"id": 17, "scramble": "L D F'", "moves": 3, "nodes": 30, "time": 0.007331, "status": "SOLVED"},
        {"id": 18, "scramble": "R U F L", "moves": 4, "nodes": 90, "time": 0.024780, "status": "SOLVED"},
        {"id": 19, "scramble": "D B R U", "moves": 4, "nodes": 33, "time": 0.008056, "status": "SOLVED"},
        {"id": 20, "scramble": "F L D B", "moves": 4, "nodes": 102, "time": 0.028201, "status": "SOLVED"},
        {"id": 21, "scramble": "R U F R'", "moves": 4, "nodes": 32, "time": 0.008269, "status": "SOLVED"},
        {"id": 22, "scramble": "L D B L'", "moves": 4, "nodes": 80, "time": 0.021458, "status": "SOLVED"},
    ]

    return {
        "stage_06_18": {
            "name": "Stage 06.18 — Final Classical Solver Benchmark",
            "seed": 618,
            "max_depth": 10,
            "timeout_seconds": 15,
            "tests_per_depth": 5,
            "total_cases": 50,
            "solved": 30,
            "timeouts": 20,
            "invalid": 0,
            "errors": 0,
            "success_rate_pct": 60.0,
            "average_nodes": 722.2,
            "max_nodes": 7649,
            "average_time_sec": 6.0646,
            "max_time_sec": 10.9511,
            "average_solution_moves": 3.23,
            "depth_breakdown": depth_breakdown_06_18
        },
        "stage_06_15_c": {
            "name": "Stage 06.15-C — Heuristic Optimization Benchmark",
            "baseline_nodes": 14441.36,
            "baseline_max_nodes": 317710,
            "optimized_nodes": 30.05,
            "optimized_max_nodes": 102,
            "node_reduction_pct": 99.79,
            "total_tests": 22,
            "solved": 22,
            "success_rate_pct": 100.0,
            "total_time_sec": 5.891785,
            "scrambles": scrambles_06_15
        }
    }


def run_live_benchmark_batch(count: int = 5, scramble_length: int = 3, max_depth: int = 8) -> Dict[str, Any]:
    raw_results = performance_bench.benchmark_random(
        count=count,
        scramble_length=scramble_length,
        max_depth=max_depth
    )
    summary = performance_bench.summarize_results(raw_results)

    clean_results = []
    for idx, r in enumerate(raw_results, start=1):
        clean_results.append({
            "test_number": idx,
            "scramble": r["scramble"],
            "solved": r["solved"],
            "time_seconds": round(r["time_seconds"], 4),
            "nodes_expanded": r["nodes_expanded"],
            "move_count": r["move_count"],
            "solution": r["solution"],
            "solution_valid": r["solution_valid"]
        })

    return {
        "summary": summary,
        "results": clean_results,
        "config": {
            "count": count,
            "scramble_length": scramble_length,
            "max_depth": max_depth
        }
    }
