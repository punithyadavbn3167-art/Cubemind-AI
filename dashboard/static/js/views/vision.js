/**
 * Vision System View
 * Displays OpenCV 3x3 grid extraction, HSV color classification, and debug visual inspection.
 */

const VisionView = {
  scanNumber: 10,
  currentFace: "front",

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Computer Vision System</h1>
        <p class="section-desc">Classical OpenCV pipeline: 3×3 grid extraction, inner-50% ROI sampling, Gaussian/Median filtering, HSV color space distance classification, and Canny edge analysis.</p>
      </div>

      <!-- Controls Bar -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 14px;">
            <label style="font-weight: 600; font-size: 13px;">Scan:</label>
            <select id="vision-scan-select" class="select-input" onchange="VisionView.onScanChange(this.value)">
              <option value="10">Scan 10</option>
              <option value="09">Scan 09</option>
              <option value="08">Scan 08</option>
              <option value="07">Scan 07</option>
              <option value="01">Scan 01</option>
            </select>

            <label style="font-weight: 600; font-size: 13px;">Face:</label>
            <div style="display: flex; gap: 4px;">
              ${["front", "right", "back", "left", "up", "down"].map(f => `
                <button class="btn btn-secondary btn-sm ${f === 'front' ? 'btn-primary' : ''}" id="btn-face-${f}" onclick="VisionView.selectFace('${f}')">
                  ${f.toUpperCase()}
                </button>
              `).join('')}
            </div>
          </div>

          <div style="display: flex; align-items: center; gap: 10px;">
            <span class="stage-pill" id="vision-time-pill">
              ⏱️ Processing: -- ms
            </span>
            <button class="btn btn-secondary btn-sm" onclick="VisionView.analyzeCurrent()">
              🔄 Re-analyze Face
            </button>
          </div>
        </div>
      </div>

      <!-- Split Panel: Raw vs Annotated Grid -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <div class="card">
          <div class="card-header">
            <span class="card-title">📷 1. Raw Input Cropped Face (360×360)</span>
            <span class="badge-complete nav-badge" id="vision-raw-label">Input</span>
          </div>
          <div style="width: 100%; aspect-ratio: 1; max-width: 360px; margin: 0 auto; background: #000; border-radius: 6px; overflow: hidden; border: 1px solid var(--border-card);">
            <img id="vision-raw-img" src="" alt="Raw Input" style="width: 100%; height: 100%; object-fit: contain;">
          </div>
          <div style="font-size: 11px; color: var(--text-muted); text-align: center; margin-top: 8px;">
            Cropped persistent face image from webcam frame
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">🎯 2. Detected 3×3 Grid & Color Labels</span>
            <span class="badge-complete nav-badge">OpenCV Extracted</span>
          </div>
          <div style="width: 100%; aspect-ratio: 1; max-width: 360px; margin: 0 auto; background: #000; border-radius: 6px; overflow: hidden; border: 1px solid var(--border-card);">
            <img id="vision-annotated-img" src="" alt="Annotated Grid" style="width: 100%; height: 100%; object-fit: contain;">
          </div>
          <div style="font-size: 11px; color: var(--text-muted); text-align: center; margin-top: 8px;">
            Each sticker labeled with classified color code and confidence %
          </div>
        </div>
      </div>

      <!-- Nine Sticker Details Table with Debug Views -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <span class="card-title">🔬 9 Sticker Region Analysis (Inner 50% ROI, HSV & Canny Edge Filter)</span>
          <span style="font-size: 12px; color: var(--text-muted);">Inner ROI eliminates edge & border lighting distortion</span>
        </div>
        <div class="table-responsive">
          <table class="data-table" id="stickers-analysis-table">
            <thead>
              <tr>
                <th>Index</th>
                <th>Grid Pos</th>
                <th>Raw Patch</th>
                <th>Center 50% ROI</th>
                <th>Canny Edges</th>
                <th>Median HSV (H, S, V)</th>
                <th>Classified</th>
                <th>Confidence</th>
              </tr>
            </thead>
            <tbody id="stickers-table-body">
              <tr><td colspan="8" class="text-muted p-4">Analyzing face...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async init(params) {
    if (params) {
      if (params.scan) this.scanNumber = parseInt(params.scan, 10);
      if (params.face) this.currentFace = params.face;
    }
    const select = document.getElementById('vision-scan-select');
    if (select) select.value = String(this.scanNumber).padStart(2, '0');
    this.updateFaceButtons();
    await this.analyzeCurrent();
  },

  onScanChange(val) {
    this.scanNumber = parseInt(val, 10);
    this.analyzeCurrent();
  },

  selectFace(face) {
    this.currentFace = face;
    this.updateFaceButtons();
    this.analyzeCurrent();
  },

  updateFaceButtons() {
    ["front", "right", "back", "left", "up", "down"].forEach(f => {
      const btn = document.getElementById(`btn-face-${f}`);
      if (btn) {
        if (f === this.currentFace) {
          btn.className = "btn btn-primary btn-sm";
        } else {
          btn.className = "btn btn-secondary btn-sm";
        }
      }
    });
  },

  async analyzeCurrent() {
    App.showToast(`Analyzing ${this.currentFace.toUpperCase()} face...`, 'info');
    try {
      const data = await App.fetchAPI(`/vision/analyze/${this.scanNumber}/${this.currentFace}`);
      if (!data) return;

      document.getElementById('vision-time-pill').innerText = `⏱️ Processing: ${data.processing_time_ms} ms`;
      document.getElementById('vision-raw-label').innerText = `${this.currentFace.toUpperCase()} (Scan ${this.scanNumber})`;

      document.getElementById('vision-raw-img').src = data.raw_image_b64;
      document.getElementById('vision-annotated-img').src = data.annotated_image_b64;

      const tbody = document.getElementById('stickers-table-body');
      let html = '';

      const colorNames = { "W": "White", "Y": "Yellow", "R": "Red", "O": "Orange", "B": "Blue", "G": "Green", "?": "Unknown" };

      data.stickers.forEach(s => {
        const colorName = colorNames[s.color] || s.color;
        const colorClass = CubeNet.getColorClass(s.color);
        const hsvText = s.hsv ? `H:${s.hsv[0]}°, S:${s.hsv[1]}, V:${s.hsv[2]}` : 'N/A';

        html += `
          <tr>
            <td>
              <strong>#${s.index + 1}</strong>
              ${s.is_center ? '<span class="badge-inprogress nav-badge" style="margin-left:4px;">Center</span>' : ''}
            </td>
            <td>Row ${s.row + 1}, Col ${s.col + 1}</td>
            <td>
              <img src="${s.patch_b64}" alt="Sticker" style="width: 32px; height: 32px; border-radius: 3px; border: 1px solid var(--border-card);">
            </td>
            <td>
              <img src="${s.center_roi_b64}" alt="Center ROI" style="width: 32px; height: 32px; border-radius: 3px; border: 1px solid var(--border-card);">
            </td>
            <td>
              <img src="${s.edges_b64}" alt="Edges" style="width: 32px; height: 32px; border-radius: 3px; border: 1px solid var(--border-card);">
            </td>
            <td style="font-family: var(--font-mono); font-size: 11px;">${hsvText}</td>
            <td>
              <span class="sticker-cell ${colorClass}" style="display:inline-block; width: 18px; height: 18px; vertical-align: middle; margin-right: 6px;"></span>
              <strong>${colorName}</strong> (${s.color})
            </td>
            <td>
              <div style="display: flex; align-items: center; gap: 8px;">
                <div style="flex: 1; height: 6px; background: rgba(255,255,255,0.1); border-radius: 3px; overflow: hidden; min-width: 60px;">
                  <div style="width: ${s.confidence_pct}%; height: 100%; background: ${s.confidence > 0.7 ? 'var(--accent-emerald)' : 'var(--accent-amber)'};"></div>
                </div>
                <span style="font-family: var(--font-mono); font-size: 11px;">${s.confidence_pct}%</span>
              </div>
            </td>
          </tr>
        `;
      });

      tbody.innerHTML = html;
    } catch (e) {
      App.showToast(`Vision analysis error: ${e.message}`, 'error');
    }
  }
};

window.VisionView = VisionView;
