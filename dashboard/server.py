"""
CubeMind AI - Dashboard Server Application
FastAPI server serving the research API and static frontend assets.
"""

import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
VISION_DIR = PROJECT_ROOT / "vision"

for p in [str(PROJECT_ROOT), str(VISION_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from dashboard.api import router as api_router

app = FastAPI(
    title="CubeMind AI Dashboard",
    description="Research-Oriented AI Platform for Understanding, Solving, Analyzing, and Teaching Rubik's Cube Strategies",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Router
app.include_router(api_router)

# Mount static directory
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def serve_index():
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        return {"error": "Dashboard frontend index.html not found"}
    return FileResponse(str(index_file))

@app.get("/api/health")
def health_check():
    return {"status": "online", "project": "CubeMind AI", "version": "2.0.0"}
