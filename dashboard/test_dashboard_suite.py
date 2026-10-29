"""
Comprehensive Debugging and Sanity Suite for CubeMind AI Dashboard
Tests all REST endpoints, data contracts, edge cases, and static asset delivery.
"""

import urllib.request
import urllib.error
import json
import time

BASE_URL = "http://127.0.0.1:8500"

def request(path, method="GET", data=None):
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    req_data = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
    
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read()
            elapsed = time.perf_counter() - t0
            ctype = resp.headers.get("Content-Type", "")
            if "application/json" in ctype:
                return resp.status, json.loads(content.decode("utf-8")), elapsed
            return resp.status, content, elapsed
    except urllib.error.HTTPError as e:
        elapsed = time.perf_counter() - t0
        err_body = e.read().decode("utf-8", errors="replace")
        return e.code, err_body, elapsed
    except Exception as e:
        elapsed = time.perf_counter() - t0
        return 0, str(e), elapsed

def run_all_checks():
    results = []
    
    def check(name, path, method="GET", data=None, expected_status=200, validator=None):
        status, body, elapsed = request(path, method, data)
        passed = (status == expected_status)
        v_msg = ""
        if passed and validator:
            try:
                v_res = validator(body)
                if v_res is not True:
                    passed = False
                    v_msg = str(v_res)
            except Exception as ex:
                passed = False
                v_msg = f"Validator error: {ex}"
                
        results.append({
            "name": name,
            "path": path,
            "method": method,
            "status": status,
            "expected": expected_status,
            "passed": passed,
            "elapsed_ms": round(elapsed * 1000, 1),
            "detail": v_msg if not passed else "OK"
        })
        status_sym = "PASS" if passed else "FAIL"
        print(f"[{status_sym}] {method:4} {path:35} -> HTTP {status} ({elapsed*1000:6.1f}ms) {v_msg}")

    print("=" * 75)
    print("CubeMind AI Dashboard Automated Diagnostic & Debugging Suite")
    print("=" * 75)

    # 1. Root & Static Assets
    check("Root HTML", "/", "GET", expected_status=200, validator=lambda b: len(b) > 500)
    check("Dashboard CSS", "/static/css/dashboard.css", "GET", expected_status=200, validator=lambda b: b"cube-net" in b)
    check("App JS", "/static/js/app.js", "GET", expected_status=200, validator=lambda b: b"OverviewView" in b)
    check("CubeNet JS", "/static/js/cube_net.js", "GET", expected_status=200, validator=lambda b: b"CubeNet" in b)

    # 2. Overview & System
    check("Overview API", "/api/overview", "GET", validator=lambda d: "overview" in d and "pipeline" in d and len(d["pipeline"]) == 12)
    check("Architecture API", "/api/architecture", "GET", validator=lambda d: d["total_nodes"] == 14 and len(d["edges"]) == 14)
    check("Settings GET", "/api/settings", "GET", validator=lambda d: "camera_index" in d and "scan_number" in d)
    check("Settings POST", "/api/settings", "POST", data={"camera_index": 0, "scan_number": 10}, validator=lambda d: d["scan_number"] == 10)

    # 3. Camera & Scans
    check("Camera Status", "/api/camera/status", "GET", validator=lambda d: "available" in d)
    check("Camera Scans List", "/api/camera/scans", "GET", validator=lambda d: isinstance(d, list) and len(d) >= 5)
    check("Camera Image Front", "/api/camera/image/10/front", "GET", expected_status=200, validator=lambda b: len(b) > 1000)
    check("Camera Image Invalid", "/api/camera/image/999/unknown", "GET", expected_status=404)

    # 4. Vision System
    check("Vision Analyze Front", "/api/vision/analyze/10/front", "GET", validator=lambda d: len(d["stickers"]) == 9 and "raw_image_b64" in d)
    check("Vision Analyze Up", "/api/vision/analyze/10/up", "GET", validator=lambda d: len(d["stickers"]) == 9 and d["center_color"] in ["W", "Y", "R", "O", "B", "G", "?"])
    check("Vision Missing Face", "/api/vision/analyze/999/front", "GET", expected_status=404)

    # 5. Cube State & Validation
    check("Cube State Scan 10", "/api/state/10", "GET", validator=lambda d: len(d["faces"]) == 6 and d["total_stickers"] == 54)
    check("Validation Scan 10", "/api/validation/10", "GET", validator=lambda d: "is_valid" in d and d["total_stickers"] == 54)
    check("Validation Scan 01", "/api/validation/1", "GET", validator=lambda d: "is_valid" in d and "face_checks" in d)

    # 6. Cube Simulator
    check("Simulator Reset", "/api/simulator/reset", "POST", validator=lambda d: d["is_solved"] is True)
    check("Simulator State", "/api/simulator/state", "GET", validator=lambda d: d["is_solved"] is True)
    check("Simulator Single Move R", "/api/simulator/move", "POST", data={"notation": "R"}, validator=lambda d: d["is_solved"] is False)
    check("Simulator Single Move R'", "/api/simulator/move", "POST", data={"notation": "R'"}, validator=lambda d: d["is_solved"] is True)
    check("Simulator Sequence Sexy", "/api/simulator/sequence", "POST", data={"sequence": "R U R' U'"}, validator=lambda d: d["is_solved"] is False)
    check("Simulator Undo Move", "/api/simulator/undo", "POST", validator=lambda d: "state" in d)
    check("Simulator Scramble (5)", "/api/simulator/scramble", "POST", data={"length": 5}, validator=lambda d: len(d["scramble_sequence"].split()) == 5)
    check("Simulator Reset After Scramble", "/api/simulator/reset", "POST", validator=lambda d: d["is_solved"] is True)
    check("Simulator Load Scan 01 (Valid)", "/api/simulator/load_scan", "POST", data={"scan_number": 1}, validator=lambda d: "state" in d and len(d["state"]) == 6)
    check("Simulator Load Scan 07 (Valid)", "/api/simulator/load_scan", "POST", data={"scan_number": 7}, validator=lambda d: "state" in d)
    check("Simulator Load Scan 10 (Invalid Rejection)", "/api/simulator/load_scan", "POST", data={"scan_number": 10}, expected_status=400, validator=lambda b: "not valid" in b or "unique center" in b)
    check("Simulator Reset Again", "/api/simulator/reset", "POST", validator=lambda d: d["is_solved"] is True)

    # 7. Solver Lab
    check("Heuristics Clean Cube", "/api/solver/heuristics", "GET", validator=lambda d: d["combined_lower_bound"] == 0)
    check("Solve Clean Cube (IDA*)", "/api/solver/solve", "POST", data={"algorithm": "IDA*", "max_depth": 5, "use_session_cube": True}, validator=lambda d: d["solved"] is True and d["move_count"] == 0)
    check("Solve 3-Move Scramble (IDA*)", "/api/solver/solve", "POST", data={"algorithm": "IDA*", "max_depth": 6, "scramble": "R U F", "use_session_cube": False}, validator=lambda d: d["solved"] is True and d["verified"] is True)
    check("Solve 2-Move Scramble (BFS)", "/api/solver/solve", "POST", data={"algorithm": "BFS", "max_depth": 4, "scramble": "R U", "use_session_cube": False}, validator=lambda d: d["solved"] is True and d["verified"] is True)

    # 8. Test Runner
    check("List Test Suites", "/api/tests/list", "GET", validator=lambda d: len(d) >= 5)
    check("Run Simulator Moves Test", "/api/tests/run", "POST", data={"module": "solver.test_moves", "timeout_sec": 15}, validator=lambda d: d["passed"] is True and d["returncode"] == 0)

    # 9. Benchmarks & CSV
    check("Historical Benchmarks", "/api/benchmark/historical", "GET", validator=lambda d: d["stage_06_18"]["total_cases"] == 50 and d["stage_06_18"]["success_rate_pct"] == 60.0)
    check("Export 06.18 CSV", "/api/benchmark/export_csv?benchmark=stage_06_18", "GET", validator=lambda b: b"Depth,Tests,Solved" in b)
    check("Export 06.15-C CSV", "/api/benchmark/export_csv?benchmark=stage_06_15_c", "GET", validator=lambda b: b"Scramble,Moves,Nodes" in b)
    check("Live Mini-Benchmark", "/api/benchmark/run_live", "POST", data={"count": 2, "scramble_length": 2, "max_depth": 5}, validator=lambda d: len(d["results"]) == 2 and d["summary"]["solved"] == 2)

    print("=" * 75)
    total = len(results)
    passed_count = sum(1 for r in results if r["passed"])
    print(f"Summary: {passed_count}/{total} diagnostic checks PASSED.")
    if passed_count == total:
        print("ALL DIAGNOSTIC CHECKS PASSED NEATLY!")
    else:
        print("FAILURES DETECTED:")
        for r in results:
            if not r["passed"]:
                print(f"  - {r['name']} ({r['path']}): Status {r['status']}, Detail: {r['detail']}")

if __name__ == "__main__":
    run_all_checks()
