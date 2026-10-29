/**
 * Validation View
 * Strict 4-point Rubik's cube state verification matching validator.py.
 */

const ValidationView = {
  scanNumber: 10,

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Cube State Validation</h1>
        <p class="section-desc">Strict physical validity checks: 54 total stickers, 9 stickers per face, 9 stickers per color (W, Y, R, O, B, G), and 6 unique center stickers.</p>
      </div>

      <!-- Controls & Status Banner -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 14px;">
            <label style="font-weight: 600; font-size: 13px;">Audit Scan:</label>
            <select id="val-scan-select" class="select-input" onchange="ValidationView.onScanChange(this.value)">
              <option value="10">Scan 10</option>
              <option value="09">Scan 09</option>
              <option value="08">Scan 08</option>
              <option value="07">Scan 07</option>
              <option value="01">Scan 01</option>
            </select>
            <button class="btn btn-primary btn-sm" onclick="ValidationView.runValidation()">
              🛡️ Re-run Full Validator
            </button>
          </div>

          <div id="validation-overall-badge">
            <span class="stage-pill">Checking...</span>
          </div>
        </div>
      </div>

      <!-- 4 Audit Pillars -->
      <div class="grid-4" style="margin-bottom: 24px;">
        <div class="card" id="pillar-total">
          <div class="stat-label">1. Total Sticker Count</div>
          <div class="stat-value" id="val-total-stickers">54 / 54</div>
          <div class="stat-sub" id="val-total-sub">Target: exactly 54</div>
        </div>

        <div class="card" id="pillar-faces">
          <div class="stat-label">2. Face Sticker Integrity</div>
          <div class="stat-value" id="val-faces-status">6 / 6 Faces</div>
          <div class="stat-sub">9 stickers required per face</div>
        </div>

        <div class="card" id="pillar-colors">
          <div class="stat-label">3. Six Color Invariant</div>
          <div class="stat-value" id="val-colors-status">6 / 6 Colors</div>
          <div class="stat-sub">Exactly 9 of each color</div>
        </div>

        <div class="card" id="pillar-centers">
          <div class="stat-label">4. Center Uniqueness</div>
          <div class="stat-value" id="val-centers-status">6 Unique</div>
          <div class="stat-sub">Zero duplicates or unknowns</div>
        </div>
      </div>

      <!-- Errors / Warnings Callout -->
      <div id="validation-errors-callout" style="display: none; margin-bottom: 24px;">
        <!-- Populated if errors exist -->
      </div>

      <!-- Detailed Breakdown Tables -->
      <div class="grid-2">
        <!-- Face-by-Face Audit -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🔍 Face-by-Face Sticker Counts</span>
            <span style="font-size: 11px; color: var(--text-muted);">9 required per face</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Face</th>
                <th>Center Sticker</th>
                <th>Detected Count</th>
                <th>Validation</th>
              </tr>
            </thead>
            <tbody id="val-faces-tbody">
              <tr><td colspan="4" class="text-muted p-4">Running checks...</td></tr>
            </tbody>
          </table>
        </div>

        <!-- Color Frequency Audit -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🎨 Color Frequency Distribution</span>
            <span style="font-size: 11px; color: var(--text-muted);">9 expected per color</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Color</th>
                <th>Code</th>
                <th>Actual Count</th>
                <th>Expected</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody id="val-colors-tbody">
              <tr><td colspan="5" class="text-muted p-4">Running checks...</td></tr>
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
    const select = document.getElementById('val-scan-select');
    if (select) select.value = String(this.scanNumber).padStart(2, '0');
    await this.runValidation();
  },

  onScanChange(val) {
    this.scanNumber = parseInt(val, 10);
    this.runValidation();
  },

  async runValidation() {
    App.showToast(`Validating Scan ${this.scanNumber}...`, 'info');
    try {
      const data = await App.fetchAPI(`/validation/${this.scanNumber}`);
      if (!data) return;

      // Overall Badge
      const badge = document.getElementById('validation-overall-badge');
      if (data.is_valid) {
        badge.innerHTML = `
          <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.4); color: var(--accent-emerald); padding: 6px 16px; border-radius: 20px; font-weight: 700; font-size: 13px; display: inline-flex; align-items: center; gap: 6px;">
            <span style="font-size: 16px;">✓</span> CUBE STATE: VALID
          </div>
        `;
      } else {
        badge.innerHTML = `
          <div style="background: rgba(244, 63, 94, 0.15); border: 1px solid rgba(244, 63, 94, 0.4); color: var(--accent-rose); padding: 6px 16px; border-radius: 20px; font-weight: 700; font-size: 13px; display: inline-flex; align-items: center; gap: 6px;">
            <span style="font-size: 16px;">✗</span> CUBE STATE: INVALID
          </div>
        `;
      }

      // Pillars
      document.getElementById('val-total-stickers').innerText = `${data.total_stickers} / 54`;
      document.getElementById('val-total-stickers').style.color = (data.total_stickers === 54) ? 'var(--accent-emerald)' : 'var(--accent-rose)';

      const allFacesValid = Object.values(data.face_checks).every(f => f.valid);
      document.getElementById('val-faces-status').innerText = allFacesValid ? '6 / 6 Valid' : 'Mismatch';
      document.getElementById('val-faces-status').style.color = allFacesValid ? 'var(--accent-emerald)' : 'var(--accent-rose)';

      const allColorsValid = Object.values(data.color_counts).every(c => c.valid);
      document.getElementById('val-colors-status').innerText = allColorsValid ? '6 / 6 Valid' : 'Mismatch';
      document.getElementById('val-colors-status').style.color = allColorsValid ? 'var(--accent-emerald)' : 'var(--accent-rose)';

      const centersOk = (data.unique_centers_count === 6);
      document.getElementById('val-centers-status').innerText = `${data.unique_centers_count} / 6 Centers`;
      document.getElementById('val-centers-status').style.color = centersOk ? 'var(--accent-emerald)' : 'var(--accent-rose)';

      // Errors Callout
      const callout = document.getElementById('validation-errors-callout');
      if (data.errors && data.errors.length > 0) {
        callout.style.display = 'block';
        callout.innerHTML = `
          <div class="card" style="border-left: 4px solid var(--accent-rose); background: rgba(244, 63, 94, 0.08);">
            <div style="font-weight: 700; color: var(--accent-rose); margin-bottom: 6px; font-size: 14px;">Validation Warnings / Errors:</div>
            <ul style="margin-left: 20px; color: var(--text-primary); font-size: 13px;">
              ${data.errors.map(e => `<li>${e}</li>`).join('')}
            </ul>
          </div>
        `;
      } else {
        callout.style.display = 'none';
      }

      // Faces Table
      const facesTbody = document.getElementById('val-faces-tbody');
      let facesHtml = '';
      Object.entries(data.face_checks).forEach(([f, check]) => {
        const centerClass = CubeNet.getColorClass(check.center);
        facesHtml += `
          <tr>
            <td><strong style="text-transform: uppercase;">${f}</strong></td>
            <td>
              <span class="sticker-cell ${centerClass}" style="display:inline-block; width: 14px; height: 14px; vertical-align: middle; margin-right: 6px;"></span>
              <strong>${check.center}</strong>
            </td>
            <td><strong>${check.count}</strong> / 9</td>
            <td>
              ${check.valid
                ? '<span style="color:var(--accent-emerald); font-weight:700;">✓ Pass</span>'
                : '<span style="color:var(--accent-rose); font-weight:700;">✗ Fail</span>'}
            </td>
          </tr>
        `;
      });
      facesTbody.innerHTML = facesHtml;

      // Colors Table
      const colorsTbody = document.getElementById('val-colors-tbody');
      let colorsHtml = '';
      Object.values(data.color_counts).forEach(c => {
        const cClass = CubeNet.getColorClass(c.color);
        colorsHtml += `
          <tr>
            <td>
              <span class="sticker-cell ${cClass}" style="display:inline-block; width: 14px; height: 14px; vertical-align: middle; margin-right: 6px;"></span>
              <strong>${c.name}</strong>
            </td>
            <td><code>${c.color}</code></td>
            <td style="font-family: var(--font-mono); font-weight: 700;">${c.actual}</td>
            <td style="font-family: var(--font-mono);">${c.expected}</td>
            <td>
              ${c.valid
                ? '<span style="color:var(--accent-emerald); font-weight:700;">✓ 9/9</span>'
                : `<span style="color:var(--accent-rose); font-weight:700;">✗ ${c.actual}/9</span>`}
            </td>
          </tr>
        `;
      });
      colorsTbody.innerHTML = colorsHtml;

    } catch (e) {
      App.showToast(`Validation error: ${e.message}`, 'error');
    }
  }
};

window.ValidationView = ValidationView;
