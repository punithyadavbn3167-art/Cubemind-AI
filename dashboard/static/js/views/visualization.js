/**
 * Visualization & Tutor View
 * Interactive 2D cube net visualization and roadmap for future 3D WebGL / algorithmic tutor.
 */

const VisualizationView = {
  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Visualization & Strategy Tutor</h1>
        <p class="section-desc">Interactive representation of cube states and educational framework for solving algorithms.</p>
      </div>

      <!-- Implementation Status Banner -->
      <div class="card mb-4" style="margin-bottom: 24px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div>
            <div style="font-weight: 700; font-size: 14px; margin-bottom: 4px;">
              Component Implementation: <span class="badge-complete nav-badge">2D Net: Complete</span> <span class="badge-planned nav-badge">3D WebGL: Planned</span>
            </div>
            <p style="font-size: 13px; color: var(--text-secondary); max-width: 680px;">
              The current system uses a physically validated, 2D unfolded cube net reflecting exact internal simulator state.
              Advanced Three.js / WebGL 3D cube rendering and interactive human tutors (CFOP / Roux / Beginner) are staged for future phases.
            </p>
          </div>
          <div>
            <button class="btn btn-primary btn-sm" onclick="App.navigateTo('simulator')">
              🎮 Open Simulator Controller
            </button>
          </div>
        </div>
      </div>

      <!-- 2D Net Live Showcase -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <div class="card">
          <div class="card-header">
            <span class="card-title">🗺️ Real-Time 2D Cube Net Display</span>
            <span class="badge-complete nav-badge">Live Simulator State</span>
          </div>
          <div id="vis-net-showcase" style="min-height: 300px; display: flex; align-items: center; justify-content: center;">
            <div class="text-muted">Loading cube net...</div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">📚 Strategy Tutor Roadmap (Human Solvers)</span>
            <span class="badge-planned nav-badge">Phase 08</span>
          </div>
          <div style="font-size: 13px; line-height: 1.7; color: var(--text-secondary);">
            <p style="margin-bottom: 10px;">
              Classical IDA* finds shortest computer-optimal paths without regard for human memorization.
              The Tutor module will bridge this gap by decomposing scrambles into human-teachable stages:
            </p>
            <ul style="margin-left: 20px; margin-bottom: 14px;">
              <li><strong>Stage 1 — White Cross:</strong> Orienting the 4 bottom edge cubies.</li>
              <li><strong>Stage 2 — First Two Layers (F2L):</strong> Pairing 4 corner-edge slots simultaneously.</li>
              <li><strong>Stage 3 — Orientation of Last Layer (OLL):</strong> 57 algorithms orienting the top face yellow.</li>
              <li><strong>Stage 4 — Permutation of Last Layer (PLL):</strong> 21 algorithms permuting remaining pieces.</li>
            </ul>
            <div style="background: var(--bg-secondary); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-card); font-size: 12px;">
              <strong>Upcoming 3D Engine:</strong> Three.js WebGL orbit controls with animated layer turns matching our 3D vector rotation simulator.
            </div>
          </div>
        </div>
      </div>
    `;
  },

  async init() {
    try {
      const data = await App.fetchAPI('/simulator/state');
      if (data && data.state) {
        document.getElementById('vis-net-showcase').innerHTML = CubeNet.renderHTML(data.state, 'md');
      }
    } catch (e) {
      console.error(e);
    }
  }
};

window.VisualizationView = VisualizationView;
