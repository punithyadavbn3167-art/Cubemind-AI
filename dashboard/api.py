"""
CubeMind AI - Dashboard FastAPI Router
Exposes clean, typed endpoints connecting the web interface to real Python modules.
"""

from typing import Dict, Any, Optional, List
from fastapi import APIRouter, HTTPException, Query, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import config.settings as settings
import dashboard.adapter as da

router = APIRouter(prefix="/api")


# ============================================================
# PYDANTIC MODELS
# ============================================================

class MoveRequest(BaseModel):
    notation: str = Field(..., description="Valid move notation, e.g. R, U', F2")

class SequenceRequest(BaseModel):
    sequence: str = Field(..., description="Space-separated move sequence, e.g. 'R U R\\' U\\''")

class ScrambleRequest(BaseModel):
    length: int = Field(default=10, ge=1, le=50, description="Length of random scramble")

class LoadScanRequest(BaseModel):
    scan_number: int = Field(default=10, ge=1, description="Scan number to load into simulator")

class SolveRequest(BaseModel):
    algorithm: str = Field(default="IDA*", description="Algorithm: IDA* or BFS")
    max_depth: int = Field(default=10, ge=1, le=20, description="Maximum search depth")
    scramble: Optional[str] = Field(default=None, description="Optional custom scramble to solve")
    use_session_cube: bool = Field(default=True, description="Whether to solve current simulator state")

class RunTestRequest(BaseModel):
    module: str = Field(..., description="Test module name, e.g. simulator.test_simulator")
    timeout_sec: int = Field(default=30, ge=5, le=120)

class LiveBenchmarkRequest(BaseModel):
    count: int = Field(default=5, ge=1, le=20, description="Number of scrambles")
    scramble_length: int = Field(default=3, ge=1, le=10, description="Scramble length")
    max_depth: int = Field(default=8, ge=1, le=12, description="Maximum IDA* search depth")

class CaptureRequest(BaseModel):
    face: str = Field(..., description="Face name: front, right, back, left, up, down")
    scan_number: Optional[int] = Field(default=None, description="Scan number, defaults to settings.SCAN_NUMBER")

class SettingsUpdateRequest(BaseModel):
    camera_index: Optional[int] = None
    scan_number: Optional[int] = None


# ============================================================
# OVERVIEW & SYSTEM ENDPOINTS
# ============================================================

@router.get("/overview")
def get_overview() -> Dict[str, Any]:
    overview = da.get_system_overview()
    stages = da.get_pipeline_stages()
    return {
        "overview": overview,
        "pipeline": stages
    }


# ============================================================
# CAMERA & CAPTURE ENDPOINTS
# ============================================================

@router.get("/camera/status")
def get_camera_status() -> Dict[str, Any]:
    status = da.check_webcam_status()
    status["current_scan_number"] = settings.SCAN_NUMBER
    status["save_directory"] = settings.SAVE_DIRECTORY
    return status


@router.get("/camera/scans")
def list_scans() -> List[Dict[str, Any]]:
    return da.list_available_scans()


@router.post("/camera/capture")
def capture_face(req: CaptureRequest) -> Dict[str, Any]:
    try:
        return da.capture_webcam_face(face_name=req.face, scan_number=req.scan_number)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/camera/image/{scan_number}/{face}")
def get_face_image(scan_number: int, face: str):
    face_path = da.get_scan_face_path(scan_number, face)
    if not face_path:
        raise HTTPException(status_code=404, detail=f"Image for scan {scan_number:02d} face {face} not found")
    return FileResponse(path=str(face_path), media_type="image/jpeg")


# ============================================================
# VISION ENDPOINTS
# ============================================================

@router.get("/vision/analyze/{scan_number}/{face}")
def analyze_face_endpoint(scan_number: int, face: str) -> Dict[str, Any]:
    try:
        return da.analyze_face(scan_number=scan_number, face_name=face)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# CUBE STATE ENDPOINTS
# ============================================================

@router.get("/state/{scan_number}")
def get_cube_state(scan_number: int) -> Dict[str, Any]:
    try:
        return da.get_cube_state_dict(scan_number=scan_number)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# VALIDATION ENDPOINTS
# ============================================================

@router.get("/validation/{scan_number}")
def validate_cube_state(scan_number: int) -> Dict[str, Any]:
    try:
        return da.validate_scan(scan_number=scan_number)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# SIMULATOR ENDPOINTS
# ============================================================

@router.get("/simulator/state")
def get_simulator_state() -> Dict[str, Any]:
    return da.simulator_session.get_current()


@router.post("/simulator/move")
def execute_simulator_move(req: MoveRequest) -> Dict[str, Any]:
    try:
        return da.simulator_session.move(req.notation)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/simulator/sequence")
def execute_simulator_sequence(req: SequenceRequest) -> Dict[str, Any]:
    try:
        return da.simulator_session.execute_sequence(req.sequence)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/simulator/scramble")
def scramble_simulator(req: ScrambleRequest) -> Dict[str, Any]:
    try:
        return da.simulator_session.scramble(length=req.length)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/simulator/reset")
def reset_simulator() -> Dict[str, Any]:
    return da.simulator_session.reset()


@router.post("/simulator/undo")
def undo_simulator() -> Dict[str, Any]:
    return da.simulator_session.undo()


@router.post("/simulator/load_scan")
def load_scan_into_simulator(req: LoadScanRequest) -> Dict[str, Any]:
    try:
        return da.simulator_session.load_scan(req.scan_number)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================
# SOLVER LAB ENDPOINTS
# ============================================================

@router.post("/solver/solve")
def solve_cube_endpoint(req: SolveRequest) -> Dict[str, Any]:
    try:
        return da.solve_cube(
            algorithm=req.algorithm,
            max_depth=req.max_depth,
            scramble=req.scramble,
            use_session_cube=req.use_session_cube
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/solver/heuristics")
def get_heuristics_endpoint() -> Dict[str, Any]:
    try:
        return da.get_current_heuristics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# TESTS & VERIFICATION ENDPOINTS
# ============================================================

@router.get("/tests/list")
def list_tests_endpoint() -> List[Dict[str, Any]]:
    return da.list_test_suites()


@router.post("/tests/run")
def run_test_endpoint(req: RunTestRequest) -> Dict[str, Any]:
    return da.run_single_test_suite(module_name=req.module, timeout_sec=req.timeout_sec)


# ============================================================
# BENCHMARK LAB ENDPOINTS
# ============================================================

@router.get("/benchmark/historical")
def get_historical_benchmarks_endpoint() -> Dict[str, Any]:
    return da.get_historical_benchmarks()


@router.post("/benchmark/run_live")
def run_live_benchmark_endpoint(req: LiveBenchmarkRequest) -> Dict[str, Any]:
    try:
        return da.run_live_benchmark_batch(
            count=req.count,
            scramble_length=req.scramble_length,
            max_depth=req.max_depth
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/benchmark/export_csv")
def export_benchmark_csv(benchmark: str = "stage_06_18"):
    benchmarks = da.get_historical_benchmarks()
    import io
    import csv

    output = io.StringIO()
    writer = csv.writer(output)

    if benchmark == "stage_06_18":
        writer.writerow(["Depth", "Tests", "Solved", "Timeouts", "Invalid", "Errors", "SuccessRatePct"])
        for row in benchmarks["stage_06_18"]["depth_breakdown"]:
            writer.writerow([
                row["depth"], row["tests"], row["solved"], row["timeouts"],
                row["invalid"], row["errors"], row["rate_pct"]
            ])
        filename = "cubemind_stage_06_18_benchmark.csv"
    else:
        writer.writerow(["ID", "Scramble", "Moves", "NodesExpanded", "TimeSeconds", "Status"])
        for row in benchmarks["stage_06_15_c"]["scrambles"]:
            writer.writerow([
                row["id"], row["scramble"], row["moves"], row["nodes"],
                row["time"], row["status"]
            ])
        filename = "cubemind_stage_06_15_c_optimization.csv"

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ============================================================
# ARCHITECTURE GRAPH ENDPOINT
# ============================================================

@router.get("/architecture")
def get_architecture() -> Dict[str, Any]:
    nodes = [
        {"id": "cam", "label": "01. Camera Capture", "status": "Complete", "file": "camera/capture.py", "inputs": "Physical Cube Video Stream", "outputs": "6 Cropped 360x360 Face Images"},
        {"id": "vis", "label": "02. Vision & HSV", "status": "Complete", "file": "vision/color_detector.py", "inputs": "360x360 Face Image", "outputs": "9 Sticker Colors + Confidences + HSV"},
        {"id": "state", "label": "03. Cube State", "status": "Complete", "file": "cube_state/state.py", "inputs": "6 Detected Faces", "outputs": "CubeState Object (54 Stickers)"},
        {"id": "val", "label": "04. Validation", "status": "Complete", "file": "validation/validator.py", "inputs": "CubeState Faces", "outputs": "Validity Flag, 54 Stickers, 6 Unique Centers"},
        {"id": "sim", "label": "05. Simulator", "status": "Complete", "file": "simulator/cube.py", "inputs": "Legal Move Notation (18 moves)", "outputs": "3D Vector Rotated Cube State"},
        {"id": "map", "label": "05.11 State Mapper", "status": "Complete", "file": "simulator/state_mapper.py", "inputs": "Physical CubeState", "outputs": "Symbolic Simulator State Dictionary"},
        {"id": "bfs", "label": "06.4 BFS Baseline", "status": "Complete", "file": "solver/solver.py", "inputs": "Cube, max_depth <= 6", "outputs": "Shortest Path Solution or Unsolved"},
        {"id": "ida", "label": "06.6 IDA* Search", "status": "Complete", "file": "solver/solver.py", "inputs": "Cube, Stronger Heuristic", "outputs": "SolverResult (moves, nodes, time)"},
        {"id": "pdb", "label": "06.15-B Corner PDB", "status": "Complete", "file": "solver/heuristic_components.py", "inputs": "Corner Permutation", "outputs": "Exact Distance (40,320 States, Max 7)"},
        {"id": "ver", "label": "06.8 Solution Verifier", "status": "Complete", "file": "solver/verifier.py", "inputs": "Cube + Solution Sequence", "outputs": "Independent Verification Flag (True/False)"},
        {"id": "bench", "label": "06.18 Benchmark Lab", "status": "Complete", "file": "solver/test_final_classical_benchmark.py", "inputs": "50 Depth 1-10 Scrambles", "outputs": "60% Solved, Nodes, Runtime, Depth Breakdown"},
        {"id": "ai", "label": "07. AI/ML Research", "status": "Planned", "file": "research/ (Planned)", "inputs": "Neural Representation", "outputs": "Learned Cost-to-Go Heuristic"},
        {"id": "rl", "label": "07.1 Reinforcement Learning", "status": "Planned", "file": "rl/ (Planned)", "inputs": "Autodidactic Iteration", "outputs": "Deep Policy Network"},
        {"id": "tutor", "label": "08. 3D Tutor & Robotics", "status": "Partial", "file": "dashboard/static/js/cube_net.js", "inputs": "Cube State & Solution", "outputs": "2D Net Active, 3D WebGL / CFOP Planned"}
    ]
    edges = [
        {"from": "cam", "to": "vis"},
        {"from": "vis", "to": "state"},
        {"from": "state", "to": "val"},
        {"from": "val", "to": "map"},
        {"from": "map", "to": "sim"},
        {"from": "sim", "to": "bfs"},
        {"from": "sim", "to": "ida"},
        {"from": "pdb", "to": "ida"},
        {"from": "ida", "to": "ver"},
        {"from": "bfs", "to": "ver"},
        {"from": "ver", "to": "bench"},
        {"from": "ida", "to": "ai"},
        {"from": "ai", "to": "rl"},
        {"from": "ver", "to": "tutor"}
    ]
    return {
        "nodes": nodes,
        "edges": edges,
        "total_nodes": len(nodes),
        "completed_nodes": sum(1 for n in nodes if n["status"] == "Complete"),
        "partial_nodes": sum(1 for n in nodes if n["status"] == "Partial"),
        "planned_nodes": sum(1 for n in nodes if n["status"] == "Planned")
    }


# ============================================================
# SETTINGS ENDPOINTS
# ============================================================

@router.get("/settings")
def get_settings() -> Dict[str, Any]:
    return {
        "camera_index": settings.CAMERA_INDEX,
        "frame_width": settings.FRAME_WIDTH,
        "frame_height": settings.FRAME_HEIGHT,
        "save_directory": settings.SAVE_DIRECTORY,
        "scan_number": settings.SCAN_NUMBER,
        "cube_size": settings.CUBE_SIZE,
        "total_faces": settings.TOTAL_FACES,
        "stickers_per_face": settings.STICKERS_PER_FACE,
        "face_names": da.FACE_NAMES,
        "valid_moves": da.VALID_MOVES
    }


@router.post("/settings")
def update_settings(req: SettingsUpdateRequest) -> Dict[str, Any]:
    if req.camera_index is not None:
        settings.CAMERA_INDEX = req.camera_index
    if req.scan_number is not None:
        settings.SCAN_NUMBER = req.scan_number
    return get_settings()
