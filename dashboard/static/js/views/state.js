/**
 * Cube State View
 * Inspects internal CubeState representation and 2D net layout.
 */

const StateView = {
  scanNumber: 10,

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Cube State Representation</h1>
        <p class="section-desc">Internal representation of the Rubik's cube comprising 54 stickers across six oriented faces.</p>
      </div>

      <!-- Scan Selector & Distinction Banner -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 14px;">
            <label style="font-weight: 600; font-size: 13px;">Selected Scan:</label>
            <select id="state-scan-select" class="select-input" onchange="StateView.onScanChange(this.value)">
              <option value="10">Scan 10</option>
              <option value="09">Scan 09</option>
              <option value="08">Scan 08</option>
              <option value="07">Scan 07</option>
              <option value="01">Scan 01</option>
            </select>
            <button class="btn btn-secondary btn-sm" onclick="StateView.loadState()">🔄 Reload State</button>
          </div>
          <div>
            <button class="btn btn-primary btn-sm" onclick="App.navigateTo('validation', {scan: StateView.scanNumber})">
              🛡️ Validate This Scan State ➔
            </button>
          </div>
        </div>
      </div>

      <!-- Pipeline Separation Indicator -->
      <div class="grid-4" style="margin-bottom: 24px;">
        <div class="card" style="border-left: 3px solid var(--accent-cyan);">
          <div style="font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700;">Phase 1</div>
          <div style="font-weight: 600; font-size: 13px; margin: 2px 0;">Image Acquisition</div>
          <div style="font-size: 11px; color: var(--text-secondary);">Physical webcam capture & 360px cropped JPG files</div>
        </div>
        <div class="card" style="border-left: 3px solid var(--accent-indigo);">
          <div style="font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700;">Phase 2</div>
          <div style="font-weight: 600; font-size: 13px; margin: 2px 0;">Color Interpretation</div>
          <div style="font-size: 11px; color: var(--text-secondary);">HSV distance classification & confidence scoring</div>
        </div>
        <div class="card" style="border-left: 3px solid var(--accent-emerald);">
          <div style="font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700;">Phase 3</div>
          <div style="font-weight: 600; font-size: 13px; margin: 2px 0;">CubeState Conversion</div>
          <div style="font-size: 11px; color: var(--text-secondary);">Aggregation into CubeState(F, R, B, L, U, D)</div>
        </div>
        <div class="card" style="border-left: 3px solid var(--accent-amber);">
          <div style="font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 700;">Phase 4</div>
          <div style="font-weight: 600; font-size: 13px; margin: 2px 0;">State Validity Checks</div>
          <div style="font-size: 11px; color: var(--text-secondary);">Strict 54-sticker, color count, and center uniqueness audit</div>
        </div>
      </div>

      <!-- 2D Cube Net & Sticker Inspector -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <!-- Left: 2D Net -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🗺️ 2D Cube Net Unfolding (Physical Orientation)</span>
            <span class="badge-complete nav-badge" id="state-net-badge">Scan 10</span>
          </div>
          <div id="state-cube-net-container" style="min-height: 320px; display: flex; align-items: center; justify-content: center;">
            <div class="text-muted">Loading 2D net...</div>
          </div>
          <div style="display: flex; justify-content: center; gap: 14px; font-size: 11px; color: var(--text-muted); margin-top: 8px;">
            <span>Top: <strong>UP</strong></span>
            <span>Middle: <strong>LEFT • FRONT • RIGHT • BACK</strong></span>
            <span>Bottom: <strong>DOWN</strong></span>
          </div>
        </div>

        <!-- Right: Color Counts & Center Identifiers -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">📊 Color Distribution & Center Orientations</span>
            <span style="font-size: 12px; color: var(--text-muted);">54 Total Stickers</span>
          </div>
          <div id="state-colors-container">
            <!-- Populated by JS -->
          </div>

          <div style="margin-top: 20px;">
            <div style="font-size: 12px; font-weight: 600; margin-bottom: 8px;">Face Centers (Reference Identifiers):</div>
            <div class="grid-3" id="state-centers-grid">
              <!-- Populated by JS -->
            </div>
          </div>
        </div>
      </div>

      <!-- Detailed Face Vectors -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">📋 6-Face Raw Vector Arrays (Stickers 1 through 9)</span>
          <span style="font-size: 11px; color: var(--text-muted); font-family: var(--font-mono);">CubeState.front, .right, .back, .left, .up, .down</span>
        </div>
        <div class="table-responsive">
          <table class="data-table" id="state-raw-table">
            <thead>
              <tr>
                <th>Face</th>
                <th>Center</th>
                <th>Stickers Array [0 .. 8]</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody id="state-raw-tbody">
              <tr><td colspan="4" class="text-muted p-4">Loading vectors...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async init(params) {
    if (params && params.scan) {
      this.scanNumber = parseInt(params.scan, 10);
    }
    const select = document.getElementById('state-scan-select');
    if (select) select.value = String(this.scanNumber).padStart(2, '0');
    await this.loadState();
  },

  onScanChange(val) {
    this.scanNumber = parseInt(val, 10);
    this.loadState();
  },

  async loadState() {
    App.showToast(`Loading CubeState for Scan ${this.scanNumber}...`, 'info');
    try {
      const data = await App.fetchAPI(`/state/${this.scanNumber}`);
      if (!data) return;

      document.getElementById('state-net-badge').innerText = `Scan ${String(this.scanNumber).padStart(2, '0')}`;

      // Render 2D Net
      const netContainer = document.getElementById('state-cube-net-container');
      netContainer.innerHTML = CubeNet.renderHTML(data.faces, 'md');

      // Render Color Counts
      const colorsContainer = document.getElementById('state-colors-container');
      const expected = { "W": 9, "Y": 9, "R": 9, "O": 9, "B": 9, "G": 9 };
      const colorNames = { "W": "White", "Y": "Yellow", "R": "Red", "O": "Orange", "B": "Blue", "G": "Green" };

      let colorsHtml = '<div class="grid-3" style="gap: 8px;">';
      Object.keys(expected).forEach(c => {
        const count = data.color_counts[c] || 0;
        const colorClass = CubeNet.getColorClass(c);
        const isOk = count === 9;
        colorsHtml += `
          <div style="background: var(--bg-secondary); border: 1px solid var(--border-card); padding: 8px 12px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="sticker-cell ${colorClass}" style="width: 14px; height: 14px; display: inline-block;"></span>
              <span style="font-size: 12px; font-weight: 500;">${colorNames[c]}</span>
            </div>
            <span style="font-family: var(--font-mono); font-weight: 700; color: ${isOk ? 'var(--accent-emerald)' : 'var(--accent-rose)'};">
              ${count} / 9 ${isOk ? '✓' : '⚠️'}
            </span>
          </div>
        `;
      });
      colorsHtml += '</div>';
      colorsContainer.innerHTML = colorsHtml;

      // Render Centers
      const centersGrid = document.getElementById('state-centers-grid');
      let centersHtml = '';
      data.face_names.forEach(f => {
        const centerColor = data.centers[f] || "?";
        const colorClass = CubeNet.getColorClass(centerColor);
        centersHtml += `
          <div style="background: var(--bg-secondary); border: 1px solid var(--border-card); padding: 6px 10px; border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: space-between;">
            <span style="font-size: 11px; text-transform: uppercase; font-weight: 600;">${f}</span>
            <div style="display: flex; align-items: center; gap: 6px;">
              <span class="sticker-cell ${colorClass}" style="width: 12px; height: 12px; display: inline-block;"></span>
              <span style="font-family: var(--font-mono); font-weight: 700; font-size: 11px;">${centerColor}</span>
            </div>
          </div>
        `;
      });
      centersGrid.innerHTML = centersHtml;

      // Render Raw Arrays Table
      const rawTbody = document.getElementById('state-raw-tbody');
      let tableHtml = '';
      data.face_names.forEach(f => {
        const stickers = data.faces[f] || [];
        const center = stickers[4] || "?";
        const centerClass = CubeNet.getColorClass(center);

        const stickersPills = stickers.map((s, idx) => {
          const sClass = CubeNet.getColorClass(s);
          return `<span class="sticker-cell ${sClass}" style="display:inline-flex; width: 22px; height: 22px; margin: 1px; font-size: 10px; vertical-align: middle;" title="Index ${idx}: ${s}">${s}</span>`;
        }).join('');

        tableHtml += `
          <tr>
            <td><strong style="text-transform: uppercase;">${f}</strong></td>
            <td>
              <span class="sticker-cell ${centerClass}" style="display:inline-block; width: 14px; height: 14px; vertical-align: middle; margin-right: 4px;"></span>
              <strong>${center}</strong>
            </td>
            <td>${stickersPills}</td>
            <td><strong>${stickers.length}</strong> / 9</td>
          </tr>
        `;
      });
      rawTbody.innerHTML = tableHtml;

    } catch (e) {
      App.showToast(`Error loading cube state: ${e.message}`, 'error');
    }
  }
};

window.StateView = StateView;
