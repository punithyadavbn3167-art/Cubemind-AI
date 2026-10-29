/**
 * Cube Simulator View
 * Interactive 3D vector rotation simulator with move controls, scrambles, and sequence runner.
 */

const SimulatorView = {
  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Cube Simulator & Move Engine</h1>
        <p class="section-desc">Physically correct 3D vector rotation simulation implementing all 18 standard moves, sequence parsing, random scrambles, and state mapping.</p>
      </div>

      <!-- Simulator State Banner -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <div id="sim-solved-badge">
              <span class="stage-pill">Checking state...</span>
            </div>
            <span style="font-size: 13px; color: var(--text-secondary);" id="sim-moves-count">History: 0 moves</span>
          </div>

          <div style="display: flex; align-items: center; gap: 8px;">
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.undo()">
              ↩️ Undo Move
            </button>
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.reset()">
              🔄 Reset Solved
            </button>
            <button class="btn btn-emerald btn-sm" onclick="App.navigateTo('solver')">
              ⚡ Send to Solver Lab ➔
            </button>
          </div>
        </div>
      </div>

      <!-- Main Simulator Layout: Left (Cube Net), Right (Controls) -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <!-- Left: Live Cube Visualization (2D Net or 3D Isometric) -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🧊 Virtual Cube Model</span>
            <div style="display: flex; gap: 6px;">
              <button class="btn btn-secondary btn-sm" id="btn-sim-mode-2d" onclick="SimulatorView.setViewMode('2d')">2D Net</button>
              <button class="btn btn-primary btn-sm" id="btn-sim-mode-3d" onclick="SimulatorView.setViewMode('3d')">3D Isometric</button>
            </div>
          </div>
          <div id="sim-cube-net-container" style="min-height: 330px; display: flex; align-items: center; justify-content: center;">
            <div class="text-muted">Loading simulator...</div>
          </div>
          <div style="text-align: center; font-size: 11px; color: var(--text-muted); margin-top: 6px;">
            Physically modeled face rotations (X=Right, Y=Down, Z=Front)
          </div>
        </div>

        <!-- Right: 18 Face Turn Move Buttons -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🎮 18 Legal Cube Turns (Singles, Inverses, Doubles)</span>
            <span style="font-size: 11px; color: var(--text-muted);">Singmaster notation</span>
          </div>

          <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;">
            Clockwise 90°:
          </div>
          <div class="move-btn-grid" style="margin-top: 0; margin-bottom: 12px;">
            ${["U", "D", "R", "L", "F", "B"].map(m => `
              <button class="btn-move" onclick="SimulatorView.applyMove('${m}')">${m}</button>
            `).join('')}
          </div>

          <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;">
            Counter-Clockwise 90° (Prime):
          </div>
          <div class="move-btn-grid" style="margin-top: 0; margin-bottom: 12px;">
            ${["U'", "D'", "R'", "L'", "F'", "B'"].map(m => `
              <button class="btn-move" onclick="SimulatorView.applyMove('${m}')">${m}</button>
            `).join('')}
          </div>

          <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;">
            180° Half-Turns (Double):
          </div>
          <div class="move-btn-grid" style="margin-top: 0;">
            ${["U2", "D2", "R2", "L2", "F2", "B2"].map(m => `
              <button class="btn-move" onclick="SimulatorView.applyMove('${m}')">${m}</button>
            `).join('')}
          </div>
        </div>
      </div>

      <!-- Scramble & Custom Sequence Execution -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <!-- Scramble Generator -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🎲 Random Scramble Generator</span>
            <span style="font-size: 11px; color: var(--text-muted);">Prevents consecutive same-face moves</span>
          </div>
          <div style="display: flex; align-items: center; gap: 14px; margin-bottom: 14px;">
            <label style="font-size: 13px;">Moves:</label>
            <input type="range" id="scramble-len-slider" min="1" max="30" value="8" style="flex: 1;" oninput="document.getElementById('scramble-len-val').innerText = this.value">
            <span id="scramble-len-val" style="font-family: var(--font-mono); font-weight: 700; width: 24px;">8</span>
            <button class="btn btn-primary btn-sm" onclick="SimulatorView.generateScramble()">
              🎲 Apply Scramble
            </button>
          </div>
          <div style="background: var(--bg-input); padding: 10px; border-radius: var(--radius-sm); border: 1px solid var(--border-card); font-family: var(--font-mono); font-size: 12px; min-height: 40px; color: var(--accent-cyan);" id="last-scramble-display">
            No scramble applied yet
          </div>
        </div>

        <!-- Custom Sequence Runner -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">⌨️ Execute Move Sequence</span>
            <span style="font-size: 11px; color: var(--text-muted);">Space-separated notation</span>
          </div>
          <div style="display: flex; gap: 8px; margin-bottom: 14px;">
            <input type="text" id="custom-sequence-input" class="text-input" style="flex: 1; font-family: var(--font-mono);" placeholder="e.g. R U R' U' F R2" value="R U R' U'">
            <button class="btn btn-emerald btn-sm" onclick="SimulatorView.executeSequence()">
              ▶ Run Sequence
            </button>
          </div>
          <div style="display: flex; gap: 6px; flex-wrap: wrap;">
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.loadPreset('R U R\\' U\\'')">Sexy Move</button>
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.loadPreset('R U R\\' U\\' R\\' F R2 U\\' R\\' U\\' R U R\\' F\\'')">T-Perm</button>
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.loadPreset('R2 U2 R2 U2 R2 U2')">Checkerboard-H</button>
            <button class="btn btn-secondary btn-sm" onclick="SimulatorView.loadPreset('U D\\' R L\\' F B\\' U D\\'')">Six-Spots</button>
          </div>
        </div>
      </div>

      <!-- Move History -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">📜 Session Action History</span>
          <span style="font-size: 11px; color: var(--text-muted);">Chronological order</span>
        </div>
        <div id="sim-history-pills" style="display: flex; flex-wrap: wrap; gap: 6px; max-height: 120px; overflow-y: auto;">
          <!-- Populated by JS -->
        </div>
      </div>
    `;
  },

  viewMode: '3d',

  setViewMode(mode) {
    this.viewMode = mode;
    const btn2d = document.getElementById('btn-sim-mode-2d');
    const btn3d = document.getElementById('btn-sim-mode-3d');
    if (btn2d && btn3d) {
      btn2d.className = (mode === '2d') ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
      btn3d.className = (mode === '3d') ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
    }
    this.refreshState();
  },

  async init() {
    await this.refreshState();
  },

  async refreshState() {
    try {
      const data = await App.fetchAPI('/simulator/state');
      if (!data) return;

      // Update 2D net or 3D isometric cube
      const container = document.getElementById('sim-cube-net-container');
      if (this.viewMode === '3d' && window.Cube3D) {
        container.innerHTML = Cube3D.renderSVG(data.state, 270);
      } else {
        container.innerHTML = CubeNet.renderHTML(data.state, 'md');
      }

      // Update solved badge
      const badge = document.getElementById('sim-solved-badge');
      if (data.is_solved) {
        badge.innerHTML = `<span class="stage-pill" style="color:var(--accent-emerald); background:rgba(16,185,129,0.12);"><span class="stage-dot" style="background:#10b981;"></span> SOLVED</span>`;
      } else {
        badge.innerHTML = `<span class="stage-pill" style="color:var(--accent-amber); background:rgba(245,158,11,0.12);"><span class="stage-dot" style="background:#f59e0b;"></span> SCRAMBLED</span>`;
      }

      document.getElementById('sim-moves-count').innerText = `History: ${data.history_length} actions`;

      // Update history pills
      const historyEl = document.getElementById('sim-history-pills');
      if (data.history && data.history.length > 0) {
        historyEl.innerHTML = data.history.map(h => `
          <span style="background:var(--bg-secondary); border:1px solid var(--border-card); padding:3px 8px; border-radius:4px; font-size:11px; font-family:var(--font-mono);">
            ${h.action}
          </span>
        `).join('');
      } else {
        historyEl.innerHTML = '<span class="text-muted" style="font-size:12px;">No actions recorded yet</span>';
      }
    } catch (e) {
      console.error(e);
    }
  },

  async applyMove(m) {
    try {
      await App.fetchAPI('/simulator/move', 'POST', { notation: m });
      await this.refreshState();
    } catch (e) {
      App.showToast(`Move failed: ${e.message}`, 'error');
    }
  },

  async executeSequence() {
    const seq = document.getElementById('custom-sequence-input').value.trim();
    if (!seq) return;
    App.showToast(`Executing: ${seq}`, 'info');
    try {
      await App.fetchAPI('/simulator/sequence', 'POST', { sequence: seq });
      await this.refreshState();
    } catch (e) {
      App.showToast(`Sequence failed: ${e.message}`, 'error');
    }
  },

  loadPreset(seq) {
    document.getElementById('custom-sequence-input').value = seq;
    this.executeSequence();
  },

  async generateScramble() {
    const len = parseInt(document.getElementById('scramble-len-slider').value, 10);
    App.showToast(`Generating ${len}-move scramble...`, 'info');
    try {
      const res = await App.fetchAPI('/simulator/scramble', 'POST', { length: len });
      if (res && res.scramble_sequence) {
        document.getElementById('last-scramble-display').innerText = res.scramble_sequence;
      }
      await this.refreshState();
    } catch (e) {
      App.showToast(`Scramble failed: ${e.message}`, 'error');
    }
  },

  async reset() {
    try {
      await App.fetchAPI('/simulator/reset', 'POST');
      document.getElementById('last-scramble-display').innerText = 'Cube reset to solved';
      await this.refreshState();
      App.showToast('Cube reset to solved state', 'success');
    } catch (e) {
      App.showToast(e.message, 'error');
    }
  },

  async undo() {
    try {
      await App.fetchAPI('/simulator/undo', 'POST');
      await this.refreshState();
    } catch (e) {
      App.showToast(e.message, 'error');
    }
  }
};

window.SimulatorView = SimulatorView;
