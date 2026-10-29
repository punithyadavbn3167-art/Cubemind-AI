/**
 * Solver Lab View
 * Research-grade classical solver interface with IDA*, BFS, live heuristic decomposition,
 * and step-by-step solution trace playback.
 */

const SolverView = {
  playbackSteps: [],
  currentPlaybackIndex: 0,
  autoPlayTimer: null,

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Classical Solver Lab</h1>
        <p class="section-desc">Iterative Deepening A* (IDA*) search with admissible heuristic bounds, 40,320-state Corner Pattern Database, BFS baseline, and independent solution verification.</p>
      </div>

      <!-- Configuration Card -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div class="grid-3" style="gap: 16px; align-items: end;">
          <div>
            <label style="font-size: 12px; font-weight: 600; color: var(--text-secondary); display: block; margin-bottom: 6px;">Algorithm Selection:</label>
            <select id="solver-algo-select" class="select-input" style="width: 100%;" onchange="SolverView.onAlgoChange(this.value)">
              <option value="IDA*">IDA* (Iterative Deepening A* with Corner PDB)</option>
              <option value="BFS">BFS (Shortest-Path Baseline, max depth ≤ 6)</option>
              <option value="KOCIEMBA" disabled>Kociemba Two-Phase (Planned / Unimplemented)</option>
            </select>
          </div>

          <div>
            <label style="font-size: 12px; font-weight: 600; color: var(--text-secondary); display: block; margin-bottom: 6px;">
              Max Search Depth: <span id="solver-depth-val" style="font-family: var(--font-mono); font-weight: 700; color: var(--accent-cyan);">10</span>
            </label>
            <input type="range" id="solver-depth-slider" min="1" max="16" value="10" style="width: 100%;" oninput="document.getElementById('solver-depth-val').innerText = this.value">
          </div>

          <div>
            <button class="btn btn-emerald" style="width: 100%; height: 38px; font-size: 14px;" onclick="SolverView.solveCube()">
              ⚡ Solve Current Cube
            </button>
          </div>
        </div>

        <!-- Custom Scramble or State Switcher -->
        <div style="display: flex; align-items: center; gap: 10px; margin-top: 14px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.05);">
          <span style="font-size: 12px; color: var(--text-muted); font-weight: 600;">Input Source:</span>
          <button class="btn btn-secondary btn-sm" onclick="SolverView.loadFromSimulator()">🔄 Use Simulator State</button>
          <button class="btn btn-secondary btn-sm" onclick="SolverView.applyQuickScramble('R U R\\' U\\'')">Preset: Sexy (4)</button>
          <button class="btn btn-secondary btn-sm" onclick="SolverView.applyQuickScramble('R U F R\\'')">Preset: 4-Move</button>
          <button class="btn btn-secondary btn-sm" onclick="SolverView.loadScannedCube(1)">Load Scan 01 (Valid)</button>
          <button class="btn btn-secondary btn-sm" onclick="SolverView.loadScannedCube(7)">Load Scan 07 (Valid)</button>
        </div>
      </div>

      <!-- Real-Time Heuristic Decomposition Panel -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <span class="card-title">📐 Admissible Heuristic Decomposition (Stage 06.17B)</span>
          <span class="badge-complete nav-badge">40,320 Corner PDB Active</span>
        </div>
        <div class="grid-4" style="margin-bottom: 12px;">
          <div style="background: var(--bg-secondary); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--border-card);">
            <div style="font-size: 11px; color: var(--text-muted);">Misplaced Stickers</div>
            <div style="font-size: 20px; font-weight: 700; font-family: var(--font-mono);" id="h-stickers">--</div>
            <div style="font-size: 11px; color: var(--text-secondary);">Bound: ⌈n/20⌉ = <strong id="h-sticker-bound">--</strong></div>
          </div>

          <div style="background: var(--bg-secondary); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--border-card);">
            <div style="font-size: 11px; color: var(--text-muted);">Misplaced Corners</div>
            <div style="font-size: 20px; font-weight: 700; font-family: var(--font-mono);" id="h-corners">--</div>
            <div style="font-size: 11px; color: var(--text-secondary);">Bound: ⌈n/4⌉ = <strong id="h-corner-bound">--</strong></div>
          </div>

          <div style="background: var(--bg-secondary); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--border-card);">
            <div style="font-size: 11px; color: var(--text-muted);">Misplaced Edges</div>
            <div style="font-size: 20px; font-weight: 700; font-family: var(--font-mono);" id="h-edges">--</div>
            <div style="font-size: 11px; color: var(--text-secondary);">Bound: ⌈n/4⌉ = <strong id="h-edge-bound">--</strong></div>
          </div>

          <div style="background: rgba(56, 189, 248, 0.1); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--accent-cyan);">
            <div style="font-size: 11px; color: var(--accent-cyan); font-weight: 600;">Corner PDB (8! States)</div>
            <div style="font-size: 20px; font-weight: 700; font-family: var(--font-mono); color: var(--accent-cyan);" id="h-pdb">--</div>
            <div style="font-size: 11px; color: var(--text-secondary);">Exact BFS distance (0–7)</div>
          </div>
        </div>

        <div style="background: rgba(16, 185, 129, 0.12); padding: 10px 14px; border-radius: var(--radius-md); border: 1px solid rgba(16, 185, 129, 0.3); display: flex; align-items: center; justify-content: space-between;">
          <span style="font-size: 13px; font-weight: 600; color: var(--text-primary);">
            Final Admissible Lower Bound: <code>MAX(Sticker, Corner, Edge, Corner_PDB)</code>
          </span>
          <span style="font-size: 18px; font-weight: 700; font-family: var(--font-mono); color: var(--accent-emerald);" id="h-combined">
            h(n) = --
          </span>
        </div>
      </div>

      <!-- Solution Output & Step-by-Step Viewer -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <!-- Left: Search Statistics -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">📊 Search Execution Statistics</span>
            <span id="solver-status-pill" class="stage-pill">Ready</span>
          </div>

          <div class="grid-2" style="gap: 12px; margin-bottom: 16px;">
            <div style="background: var(--bg-secondary); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--border-card);">
              <div style="font-size: 11px; color: var(--text-muted);">Nodes Expanded</div>
              <div style="font-size: 22px; font-weight: 700; font-family: var(--font-mono);" id="res-nodes">0</div>
            </div>
            <div style="background: var(--bg-secondary); padding: 12px; border-radius: var(--radius-md); border: 1px solid var(--border-card);">
              <div style="font-size: 11px; color: var(--text-muted);">Elapsed Runtime</div>
              <div style="font-size: 22px; font-weight: 700; font-family: var(--font-mono); color: var(--accent-cyan);" id="res-time">0.0000s</div>
            </div>
          </div>

          <div style="margin-bottom: 14px;">
            <div style="font-size: 12px; font-weight: 600; color: var(--text-secondary); margin-bottom: 4px;">
              Solution Sequence (<span id="res-moves-count">0</span> moves):
            </div>
            <div id="res-solution-str" style="background: var(--bg-input); border: 1px solid var(--border-card); padding: 10px 14px; border-radius: var(--radius-md); font-family: var(--font-mono); font-size: 13px; font-weight: 600; color: var(--accent-emerald); min-height: 44px; word-break: break-all;">
              Awaiting search...
            </div>
          </div>

          <div style="display: flex; align-items: center; justify-content: space-between; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.05);">
            <div style="font-size: 12px;">Independent Verification:</div>
            <div id="res-verification-badge" style="font-weight: 700; font-size: 12px; color: var(--text-muted);">
              --
            </div>
          </div>
        </div>

        <!-- Right: Interactive Step-by-Step Playback -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🎬 Solution Move-by-Move Playback</span>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 11px; font-family: var(--font-mono);" id="playback-step-label">Step 0 / 0</span>
              <div style="display: flex; gap: 4px;">
                <button class="btn btn-secondary btn-sm" id="btn-solver-mode-2d" onclick="SolverView.setPlaybackMode('2d')">2D</button>
                <button class="btn btn-primary btn-sm" id="btn-solver-mode-3d" onclick="SolverView.setPlaybackMode('3d')">3D</button>
              </div>
            </div>
          </div>

          <!-- Mini 2D Net for playback -->
          <div id="playback-cube-net-container" style="min-height: 250px; display: flex; align-items: center; justify-content: center;">
            <div class="text-muted">No solution to playback</div>
          </div>

          <!-- Playback Controls -->
          <div style="margin-top: 12px; display: flex; align-items: center; justify-content: space-between; gap: 8px;">
            <button class="btn btn-secondary btn-sm" onclick="SolverView.prevStep()">⏮ Prev</button>
            <input type="range" id="playback-slider" min="0" max="0" value="0" style="flex: 1;" oninput="SolverView.goToStep(parseInt(this.value, 10))">
            <button class="btn btn-secondary btn-sm" onclick="SolverView.nextStep()">Next ⏭</button>
            <button class="btn btn-primary btn-sm" id="btn-autoplay" onclick="SolverView.toggleAutoPlay()">▶ Play</button>
          </div>
        </div>
      </div>
    `;
  },

  async init() {
    await this.refreshHeuristics();
  },

  onAlgoChange(val) {
    const depthSlider = document.getElementById('solver-depth-slider');
    const depthVal = document.getElementById('solver-depth-val');
    if (val === "BFS") {
      depthSlider.max = 6;
      if (parseInt(depthSlider.value, 10) > 6) {
        depthSlider.value = 4;
        depthVal.innerText = 4;
      }
    } else {
      depthSlider.max = 16;
    }
  },

  async refreshHeuristics() {
    try {
      const data = await App.fetchAPI('/solver/heuristics');
      if (!data) return;

      document.getElementById('h-stickers').innerText = data.misplaced_stickers;
      document.getElementById('h-sticker-bound').innerText = data.sticker_lower_bound;
      document.getElementById('h-corners').innerText = data.misplaced_corners;
      document.getElementById('h-corner-bound').innerText = data.corner_lower_bound;
      document.getElementById('h-edges').innerText = data.misplaced_edges;
      document.getElementById('h-edge-bound').innerText = data.edge_lower_bound;
      document.getElementById('h-pdb').innerText = data.corner_pdb_bound;
      document.getElementById('h-combined').innerText = `h(n) = ${data.combined_lower_bound}`;
    } catch (e) {
      console.error(e);
    }
  },

  async loadFromSimulator() {
    await this.refreshHeuristics();
    App.showToast('Current simulator cube loaded into solver', 'info');
  },

  async applyQuickScramble(seq) {
    App.showToast(`Applying scramble: ${seq}`, 'info');
    await App.fetchAPI('/simulator/reset', 'POST');
    await App.fetchAPI('/simulator/sequence', 'POST', { sequence: seq });
    await this.refreshHeuristics();
  },

  async loadScannedCube(scanNum) {
    App.showToast(`Loading physical Scan ${scanNum} into simulator...`, 'info');
    try {
      await App.fetchAPI('/simulator/load_scan', 'POST', { scan_number: scanNum });
      await this.refreshHeuristics();
      App.showToast(`Scan ${scanNum} loaded into simulator`, 'success');
    } catch (e) {
      App.showToast(`Failed to load scan: ${e.message}`, 'error');
    }
  },

  async solveCube() {
    const algo = document.getElementById('solver-algo-select').value;
    const maxDepth = parseInt(document.getElementById('solver-depth-slider').value, 10);
    const statusPill = document.getElementById('solver-status-pill');

    statusPill.innerHTML = `<span class="stage-dot" style="background:#f59e0b;"></span> Searching (${algo})...`;
    App.showToast(`Searching for solution with ${algo}...`, 'info');

    try {
      const data = await App.fetchAPI('/solver/solve', 'POST', {
        algorithm: algo,
        max_depth: maxDepth,
        use_session_cube: true
      });

      if (!data) return;

      document.getElementById('res-nodes').innerText = data.nodes_expanded.toLocaleString();
      document.getElementById('res-time').innerText = `${data.time_seconds}s`;
      document.getElementById('res-moves-count').innerText = data.move_count;

      if (data.solved) {
        statusPill.innerHTML = `<span class="stage-dot" style="background:#10b981;"></span> Solved!`;
        document.getElementById('res-solution-str').innerText = data.solution_string || "Solved in 0 moves (Already solved)";

        const verBadge = document.getElementById('res-verification-badge');
        if (data.verified) {
          verBadge.innerHTML = `<span style="color:var(--accent-emerald);">✓ Independent Verification PASSED</span>`;
        } else {
          verBadge.innerHTML = `<span style="color:var(--accent-rose);">✗ Verification FAILED</span>`;
        }

        // Setup playback
        this.playbackSteps = data.playback_steps || [];
        this.currentPlaybackIndex = 0;

        const slider = document.getElementById('playback-slider');
        slider.max = Math.max(0, this.playbackSteps.length - 1);
        slider.value = 0;

        this.renderPlaybackStep(0);
        App.showToast(`Solved in ${data.move_count} moves (${data.time_seconds}s)`, 'success');
      } else {
        statusPill.innerHTML = `<span class="stage-dot" style="background:#f43f5e;"></span> Not Solved (Depth ${maxDepth} Exceeded)`;
        document.getElementById('res-solution-str').innerText = "No solution found within search depth limit.";
        document.getElementById('res-verification-badge').innerText = "N/A";
        App.showToast('Search limit reached without solution', 'error');
      }

      await this.refreshHeuristics();
    } catch (e) {
      statusPill.innerHTML = `<span class="stage-dot" style="background:#f43f5e;"></span> Error`;
      App.showToast(`Solver error: ${e.message}`, 'error');
    }
  },

  playbackMode: '3d',

  setPlaybackMode(mode) {
    this.playbackMode = mode;
    const btn2d = document.getElementById('btn-solver-mode-2d');
    const btn3d = document.getElementById('btn-solver-mode-3d');
    if (btn2d && btn3d) {
      btn2d.className = (mode === '2d') ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
      btn3d.className = (mode === '3d') ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
    }
    this.renderPlaybackStep(this.currentPlaybackIndex);
  },

  renderPlaybackStep(idx) {
    if (!this.playbackSteps || this.playbackSteps.length === 0) return;
    const step = this.playbackSteps[idx];
    if (!step) return;

    document.getElementById('playback-step-label').innerText = `Step ${idx} / ${this.playbackSteps.length - 1} (${step.move})`;
    document.getElementById('playback-slider').value = idx;

    const container = document.getElementById('playback-cube-net-container');
    if (this.playbackMode === '3d' && window.Cube3D) {
      container.innerHTML = Cube3D.renderSVG(step.state, 230);
    } else {
      container.innerHTML = CubeNet.renderHTML(step.state, 'sm');
    }
  },

  goToStep(idx) {
    this.currentPlaybackIndex = Math.max(0, Math.min(idx, this.playbackSteps.length - 1));
    this.renderPlaybackStep(this.currentPlaybackIndex);
  },

  nextStep() {
    if (this.currentPlaybackIndex < this.playbackSteps.length - 1) {
      this.currentPlaybackIndex++;
      this.renderPlaybackStep(this.currentPlaybackIndex);
    }
  },

  prevStep() {
    if (this.currentPlaybackIndex > 0) {
      this.currentPlaybackIndex--;
      this.renderPlaybackStep(this.currentPlaybackIndex);
    }
  },

  toggleAutoPlay() {
    const btn = document.getElementById('btn-autoplay');
    if (this.autoPlayTimer) {
      clearInterval(this.autoPlayTimer);
      this.autoPlayTimer = null;
      btn.innerText = "▶ Play";
    } else {
      btn.innerText = "⏸ Pause";
      this.autoPlayTimer = setInterval(() => {
        if (this.currentPlaybackIndex < this.playbackSteps.length - 1) {
          this.nextStep();
        } else {
          this.toggleAutoPlay();
        }
      }, 700);
    }
  }
};

window.SolverView = SolverView;
