/**
 * Camera & Capture View
 * Connects directly to existing OpenCV six-face camera capture pipeline.
 */

const CameraView = {
  currentScan: 10,
  currentFaceIndex: 0,
  faceNames: ["front", "right", "back", "left", "up", "down"],

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Camera & Capture System</h1>
        <p class="section-desc">Physical Rubik's Cube six-face image acquisition with 360×360 center square cropping and persistent image storage.</p>
      </div>

      <!-- Controls & Status Bar -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 14px;">
            <label style="font-size: 13px; font-weight: 600;">Active Scan Set:</label>
            <select id="camera-scan-select" class="select-input" onchange="CameraView.onScanChange(this.value)">
              <option value="10">Scan 10 (Active)</option>
              <option value="09">Scan 09</option>
              <option value="08">Scan 08</option>
              <option value="07">Scan 07</option>
              <option value="01">Scan 01</option>
            </select>
            <button class="btn btn-secondary btn-sm" onclick="CameraView.refreshScans()">🔄 Refresh Scans</button>
          </div>

          <div style="display: flex; align-items: center; gap: 12px;">
            <div id="webcam-status-pill" class="stage-pill">
              <span class="stage-dot"></span> Checking webcam...
            </div>
            <button class="btn btn-emerald btn-sm" id="btn-live-capture" onclick="CameraView.captureCurrentFace()">
              📷 Capture Face (<span id="next-capture-face-label">FRONT</span>)
            </button>
          </div>
        </div>
      </div>

      <!-- Capture Order Guide -->
      <div class="card" style="margin-bottom: 20px;">
        <div class="card-header">
          <span class="card-title">🧭 Standard Capture Sequence & Completion</span>
          <span style="font-size: 12px; color: var(--text-muted);">Required order: Front ➔ Right ➔ Back ➔ Left ➔ Up ➔ Down</span>
        </div>
        <div class="grid-6" id="capture-order-stepper">
          <!-- Populated by JS -->
        </div>
      </div>

      <!-- 6-Face Cropped Images Gallery -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">🖼️ Saved Cropped Cube Images (360×360 Square Region)</span>
          <span style="font-size: 12px; color: var(--text-muted);" id="gallery-scan-title">Scan 10 Gallery</span>
        </div>
        <div class="grid-3" id="faces-gallery-grid">
          <div class="text-muted p-4">Loading captured faces...</div>
        </div>
      </div>
    `;
  },

  async init() {
    await this.checkWebcam();
    await this.refreshScans();
    this.renderOrderStepper();
    this.renderGallery();
  },

  async checkWebcam() {
    const statusEl = document.getElementById('webcam-status-pill');
    try {
      const data = await App.fetchAPI('/camera/status');
      if (data && data.available) {
        statusEl.innerHTML = `<span class="stage-dot" style="background:#10b981;"></span> Webcam Ready (Index ${data.index})`;
        statusEl.style.color = 'var(--accent-emerald)';
      } else {
        statusEl.innerHTML = `<span class="stage-dot" style="background:#f59e0b;"></span> Camera Offline (${data.error || 'Unavailable'})`;
        statusEl.style.color = 'var(--accent-amber)';
      }
    } catch {
      statusEl.innerHTML = `<span class="stage-dot" style="background:#f43f5e;"></span> Camera Status Unavailable`;
    }
  },

  async refreshScans() {
    try {
      const scans = await App.fetchAPI('/camera/scans');
      const select = document.getElementById('camera-scan-select');
      if (scans && scans.length > 0) {
        select.innerHTML = scans.map(s => `
          <option value="${s.scan_number}" ${s.scan_number === this.currentScan ? 'selected' : ''}>
            Scan ${s.prefix} (${s.faces_count}/6 faces ${s.complete ? '✓' : '⚠️'})
          </option>
        `).join('');
      }
    } catch (e) {
      console.error(e);
    }
  },

  onScanChange(val) {
    this.currentScan = parseInt(val, 10);
    this.renderGallery();
  },

  renderOrderStepper() {
    const container = document.getElementById('capture-order-stepper');
    if (!container) return;

    let html = '';
    this.faceNames.forEach((name, idx) => {
      const isCurrent = idx === this.currentFaceIndex;
      html += `
        <div style="background: ${isCurrent ? 'rgba(56, 189, 248, 0.15)' : 'var(--bg-secondary)'};
                    border: 1px solid ${isCurrent ? 'var(--accent-cyan)' : 'var(--border-card)'};
                    padding: 10px; border-radius: var(--radius-md); text-align: center;">
          <div style="font-size: 10px; color: var(--text-muted); font-weight: 700;">STEP 0${idx + 1}</div>
          <div style="font-size: 13px; font-weight: 600; text-transform: uppercase; margin: 2px 0;">${name}</div>
          <div style="font-size: 11px; color: var(--accent-cyan);">${isCurrent ? '● Active' : 'Waiting'}</div>
        </div>
      `;
    });
    container.innerHTML = html;
    document.getElementById('next-capture-face-label').innerText = this.faceNames[this.currentFaceIndex].toUpperCase();
  },

  async renderGallery() {
    const grid = document.getElementById('faces-gallery-grid');
    const title = document.getElementById('gallery-scan-title');
    if (!grid) return;

    title.innerText = `Scan ${String(this.currentScan).padStart(2, '0')} Gallery`;

    let html = '';
    this.faceNames.forEach((face, idx) => {
      const imgUrl = `/api/camera/image/${this.currentScan}/${face}?t=${Date.now()}`;
      const prefix = String(this.currentScan).padStart(2, '0');
      const filename = `data/captured_faces/${prefix}_${face}.jpg`;

      html += `
        <div class="card" style="padding: 12px; background: var(--bg-secondary);">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <span style="font-weight: 700; text-transform: uppercase; font-size: 13px; color: var(--text-primary);">
              0${idx + 1}. ${face}
            </span>
            <span class="badge-complete nav-badge">360×360</span>
          </div>
          <div style="width: 100%; aspect-ratio: 1; background: #000; border-radius: 4px; overflow: hidden; display: flex; align-items: center; justify-content: center; border: 1px solid var(--border-card);">
            <img src="${imgUrl}" alt="${face} face" style="width: 100%; height: 100%; object-fit: cover;" onerror="this.onerror=null; this.src=''; this.parentElement.innerHTML='<div style=\'color:var(--text-muted); font-size:12px;\'>No image saved</div>';">
          </div>
          <div style="margin-top: 8px; font-size: 11px; font-family: var(--font-mono); color: var(--text-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${filename}">
            ${filename}
          </div>
          <div style="margin-top: 8px; display: flex; gap: 6px;">
            <button class="btn btn-secondary btn-sm" style="flex: 1;" onclick="App.navigateTo('vision', {scan: ${this.currentScan}, face: '${face}'})">
              🔍 Analyze Vision
            </button>
            <button class="btn btn-secondary btn-sm" onclick="CameraView.retakeFace('${face}')" title="Retake this face with webcam">
              📸 Retake
            </button>
          </div>
        </div>
      `;
    });

    grid.innerHTML = html;
  },

  async captureCurrentFace() {
    const face = this.faceNames[this.currentFaceIndex];
    App.showToast(`Capturing ${face.toUpperCase()} from webcam...`, 'info');

    try {
      const res = await App.fetchAPI('/camera/capture', 'POST', {
        face: face,
        scan_number: this.currentScan
      });

      if (res && res.success) {
        App.showToast(`Captured and saved: ${res.file}`, 'success');
        this.currentFaceIndex = (this.currentFaceIndex + 1) % 6;
        this.renderOrderStepper();
        this.renderGallery();
      }
    } catch (e) {
      App.showToast(`Capture failed: ${e.message}`, 'error');
    }
  },

  async retakeFace(face) {
    App.showToast(`Retaking ${face.toUpperCase()} face...`, 'info');
    try {
      const res = await App.fetchAPI('/camera/capture', 'POST', {
        face: face,
        scan_number: this.currentScan
      });
      if (res && res.success) {
        App.showToast(`Retake saved for ${face.toUpperCase()}`, 'success');
        this.renderGallery();
      }
    } catch (e) {
      App.showToast(`Retake failed: ${e.message}`, 'error');
    }
  }
};

window.CameraView = CameraView;
