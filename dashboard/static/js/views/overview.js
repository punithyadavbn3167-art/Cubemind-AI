/**
 * Overview View
 * Main workspace with project identity, metric cards, pipeline progress, and activity.
 */

const OverviewView = {
  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Overview Dashboard</h1>
        <p class="section-desc">Research-oriented 3×3 Rubik's Cube system status, confirmed milestones, and pipeline health.</p>
      </div>

      <!-- Identity & Phase Banner -->
      <div class="card mb-4" style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.9)); border-color: rgba(56, 189, 248, 0.3);">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 16px;">
          <div>
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 6px;">
              <span style="font-size: 20px;">🧊</span>
              <span style="font-size: 18px; font-weight: 700; color: var(--text-primary);">CubeMind AI</span>
              <span class="brand-badge">Research Platform</span>
            </div>
            <p style="color: var(--text-secondary); max-width: 680px; font-size: 13px;">
              Research-oriented 3×3 Rubik's Cube system with OpenCV computer vision, physically correct 3D vector rotation simulator,
              BFS shortest-path baseline, IDA* search with 40,320-state corner pattern database, and independent solution verification.
            </p>
          </div>
          <div style="text-align: right;">
            <div style="font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 600;">Current Phase</div>
            <div class="stage-pill" style="margin-top: 4px; font-size: 12px; padding: 4px 12px;">
              <span class="stage-dot"></span> Stage 06.18 — Classical Solver Baseline
            </div>
            <div style="font-size: 11px; color: var(--text-muted); margin-top: 6px;" id="overview-timestamp">Last sync: Active</div>
          </div>
        </div>
      </div>

      <!-- Key Verified Metric Cards -->
      <div class="grid-4" style="margin-bottom: 24px;">
        <div class="stat-card">
          <div class="stat-label">Implemented Modules</div>
          <div class="stat-value" style="color: var(--accent-cyan);" id="stat-modules">8 / 12</div>
          <div class="stat-sub">Camera, Vision, State, Valid, Sim, Solver, Verif, Bench</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Solver Success Rate</div>
          <div class="stat-value" style="color: var(--accent-emerald);" id="stat-success-rate">60.0%</div>
          <div class="stat-sub">Stage 06.18 (30/50 solved, 0 invalid/errors)</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Avg Solve Time (Solved)</div>
          <div class="stat-value" style="color: var(--accent-amber);" id="stat-avg-time">6.06s</div>
          <div class="stat-sub">Stage 06.18 benchmark (15s process timeout)</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Corner Pattern DB</div>
          <div class="stat-value" style="color: var(--accent-indigo);" id="stat-pdb">40,320</div>
          <div class="stat-sub">Precomputed 8! corner states (max distance 7)</div>
        </div>
      </div>

      <!-- Secondary Metrics -->
      <div class="grid-3" style="margin-bottom: 24px;">
        <div class="card">
          <div class="card-header">
            <span class="card-title">🔍 Heuristic Optimization Gain</span>
            <span class="badge-complete nav-badge">Stage 06.15-C</span>
          </div>
          <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px;">
            <div>
              <div style="font-size: 11px; color: var(--text-muted);">Baseline (06.14)</div>
              <div style="font-size: 16px; font-weight: 700; font-family: var(--font-mono);">14,441.4 <span style="font-size: 11px; font-weight: 400;">nodes</span></div>
            </div>
            <div style="font-size: 20px; color: var(--accent-cyan);">➔</div>
            <div>
              <div style="font-size: 11px; color: var(--text-muted);">Corner PDB (06.15-B)</div>
              <div style="font-size: 16px; font-weight: 700; color: var(--accent-emerald); font-family: var(--font-mono);">30.05 <span style="font-size: 11px; font-weight: 400;">nodes</span></div>
            </div>
            <div style="background: rgba(16, 185, 129, 0.15); padding: 4px 8px; border-radius: 4px; font-weight: 700; color: var(--accent-emerald); font-size: 13px;">
              -99.79%
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">🧪 Verified Test Suites</span>
            <span class="badge-complete nav-badge">30 Suites</span>
          </div>
          <div style="font-size: 12px; color: var(--text-secondary); margin-top: 6px;">
            Unit, integration, round-trip, move inversion, and IDA* tests passing with 0 verification errors.
          </div>
          <div style="margin-top: 12px; display: flex; gap: 8px;">
            <button class="btn btn-secondary btn-sm" onclick="App.navigateTo('tests')">View Test Lab</button>
            <button class="btn btn-primary btn-sm" onclick="App.navigateTo('solver')">Open Solver Lab</button>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">📸 Active Camera Scans</span>
            <span class="badge-inprogress nav-badge" id="active-scan-badge">Scan 10</span>
          </div>
          <div style="font-size: 12px; color: var(--text-secondary); margin-top: 6px;">
            5 sets of 6-face cropped 360x360 cube images stored in <code>data/captured_faces/</code>.
          </div>
          <div style="margin-top: 12px; display: flex; gap: 8px;">
            <button class="btn btn-secondary btn-sm" onclick="App.navigateTo('camera')">Inspect Scans</button>
            <button class="btn btn-secondary btn-sm" onclick="App.navigateTo('validation')">Run Validation</button>
          </div>
        </div>
      </div>

      <!-- Pipeline Stepper -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <span class="card-title">🚀 Complete System Architecture Pipeline</span>
          <span style="font-size: 12px; color: var(--text-muted);">Click any stage to inspect</span>
        </div>
        <div class="stepper-container" id="pipeline-stepper">
          <div class="text-muted p-4">Loading pipeline stages...</div>
        </div>
      </div>

      <!-- Recent Verified Activity -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">📜 Verified Engineering Activity Log</span>
          <span style="font-size: 11px; color: var(--text-muted);">Chronological milestone validation</span>
        </div>
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>Stage</th>
                <th>Component</th>
                <th>Achievement & Verification</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Stage 06.18</strong></td>
                <td>Final Classical Solver Benchmark</td>
                <td>50 randomized test cases across depths 1–10. 100% solved on depths 1–5. Real 15s process timeout. 0 invalid solutions.</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
              <tr>
                <td><strong>Stage 06.17-B</strong></td>
                <td>Corner Pattern Database (PDB)</td>
                <td>Complete BFS generation of all 40,320 8! corner permutations. Max distance 7 verified via triangle inequality (725,760 edges).</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
              <tr>
                <td><strong>Stage 06.15-C</strong></td>
                <td>Heuristic Optimization</td>
                <td>Admissible MAX(stickers, corners, edges, corner_pdb) lower bound. Node expansion dropped from 14,441 to 30.05 (-99.79%).</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
              <tr>
                <td><strong>Stage 06.11</strong></td>
                <td>Real CubeState → Solver</td>
                <td>Full integration from saved physical images to validator, simulator, IDA*, and independent verification.</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
              <tr>
                <td><strong>Stage 05.12</strong></td>
                <td>Simulator Round-Trip Invariant</td>
                <td>Tested 1,000 random scrambles + inverses. Solved cube restored with 100% fidelity. Physically correct 3D vector rotation.</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
              <tr>
                <td><strong>Stage 04.01</strong></td>
                <td>Cube State Validation</td>
                <td>6 unique center colors, 54 total stickers, 9 stickers per color. Reject duplicate centers, unknown colors, and partial faces.</td>
                <td><span class="stage-pill">✓ Validated</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async init() {
    try {
      const data = await App.fetchAPI('/overview');
      if (!data) return;

      const ov = data.overview;
      document.getElementById('stat-modules').innerText = `${ov.modules.implemented} / ${ov.modules.total}`;
      document.getElementById('stat-success-rate').innerText = `${ov.classical_solver_benchmark_06_18.success_rate_pct}%`;
      document.getElementById('stat-avg-time').innerText = `${ov.classical_solver_benchmark_06_18.average_solve_time_sec}s`;
      document.getElementById('stat-pdb').innerText = ov.corner_pdb_states.toLocaleString();
      document.getElementById('overview-timestamp').innerText = `Last sync: ${ov.timestamp}`;
      document.getElementById('active-scan-badge').innerText = `Scan ${ov.active_scan}`;

      // Render Pipeline Stepper
      const stepperEl = document.getElementById('pipeline-stepper');
      let stepperHtml = '';
      data.pipeline.forEach((step, idx) => {
        const badgeClass = `badge-${step.badge}`;
        stepperHtml += `
          <div class="step-node" onclick="App.navigateTo('${step.page}')" title="${step.description}">
            <div style="font-size: 16px; margin-bottom: 2px;">${this.getStepIcon(step.id)}</div>
            <div class="step-name">${step.name}</div>
            <span class="nav-badge ${badgeClass}">${step.status}</span>
          </div>
          ${idx < data.pipeline.length - 1 ? '<div class="step-arrow">➔</div>' : ''}
        `;
      });
      stepperEl.innerHTML = stepperHtml;
    } catch (err) {
      console.error("Overview init error:", err);
    }
  },

  getStepIcon(id) {
    const icons = {
      camera: "📷",
      vision: "👁️",
      state: "🧱",
      validation: "🛡️",
      simulator: "🔄",
      solver: "⚡",
      aiml: "🧠",
      rl: "🤖",
      verification: "✓",
      visualization: "🎨",
      benchmark: "📊",
      deployment: "🌐"
    };
    return icons[id] || "⚙️";
  }
};

window.OverviewView = OverviewView;
