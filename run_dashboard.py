"""
CubeMind AI - Dashboard Launcher
Usage:
    python run_dashboard.py [--port 8000] [--host 127.0.0.1]
"""

import sys
import argparse
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn

def main():
    parser = argparse.ArgumentParser(description="Run CubeMind AI Research Dashboard")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8500, help="Port (default: 8500)")
    args = parser.parse_args()

    print("=" * 64)
    print("  CubeMind AI — Research-Grade Analysis & Solving Dashboard")
    print(f"  Serving at: http://{args.host}:{args.port}")
    print("  Press Ctrl+C to terminate.")
    print("=" * 64)

    uvicorn.run(
        "dashboard.server:app",
        host=args.host,
        port=args.port,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
