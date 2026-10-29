/**
 * Settings View
 * Configuration panel for camera, storage paths, active scan number, and solver parameters.
 */

const SettingsView = {
  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">System Configuration & Parameters</h1>
        <p class="section-desc">Centralized runtime configuration matching <code>config/settings.py</code> and environment diagnostics.</p>
      </div>

      <!-- Settings Cards Grid -->
      <div class="grid-2" style="margin-bottom: 24px;">
        <!-- Camera & Vision Configuration -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">📷 Camera & Image Storage Configuration</span>
            <span class="badge-complete nav-badge">config/settings.py</span>
          </div>

          <div style="display: flex; flex-direction: column; gap: 14px;">
            <div>
              <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Camera Index (OpenCV VideoCapture):</label>
              <input type="number" id="cfg-cam-index" class="text-input" style="width: 100%;" value="0">
              <span style="font-size: 11px; color: var(--text-muted);">Default: 0 (DirectShow backend on Windows)</span>
            </div>

            <div>
              <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Active Scan Number (SCAN_NUMBER):</label>
              <input type="number" id="cfg-scan-number" class="text-input" style="width: 100%;" value="10">
              <span style="font-size: 11px; color: var(--text-muted);">Current scan set referenced by converter and validator</span>
            </div>

            <div>
              <label style="font-size: 12px; font-weight: 600; display: block; margin-bottom: 4px;">Persistent Storage Directory (SAVE_DIRECTORY):</label>
              <input type="text" id="cfg-save-dir" class="text-input" style="width: 100%;" value="data/captured_faces" disabled>
              <span style="font-size: 11px; color: var(--text-muted);">Relative project path where 360px cropped face images are stored</span>
            </div>

            <div style="padding-top: 10px;">
              <button class="btn btn-primary btn-sm" onclick="SettingsView.saveSettings()">
                💾 Save Configuration
              </button>
            </div>
          </div>
        </div>

        <!-- Runtime Environment Readout -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">💻 Python & System Environment Readout</span>
            <span class="stage-pill">Python 3.14.2</span>
          </div>

          <table class="data-table">
            <tbody>
              <tr>
                <td><strong>Python Runtime</strong></td>
                <td><code>3.14.2 (Windows 64-bit)</code></td>
              </tr>
              <tr>
                <td><strong>Web Framework</strong></td>
                <td><code>FastAPI 0.128.0 + Uvicorn 0.40.0</code></td>
              </tr>
              <tr>
                <td><strong>Computer Vision</strong></td>
                <td><code>OpenCV (opencv-python) 4.13.0.92</code></td>
              </tr>
              <tr>
                <td><strong>Linear Algebra</strong></td>
                <td><code>NumPy 2.4.2</code></td>
              </tr>
              <tr>
                <td><strong>Deep Learning</strong></td>
                <td><code>PyTorch 2.14.0 (CPU / CUDA ready)</code></td>
              </tr>
              <tr>
                <td><strong>Corner PDB State Space</strong></td>
                <td><code>40,320 permutations (8! states in memory)</code></td>
              </tr>
              <tr>
                <td><strong>Encoding Standard</strong></td>
                <td><code>UTF-8 (PYTHONUTF8=1)</code></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async init() {
    try {
      const data = await App.fetchAPI('/settings');
      if (!data) return;
      document.getElementById('cfg-cam-index').value = data.camera_index;
      document.getElementById('cfg-scan-number').value = data.scan_number;
    } catch (e) {
      console.error(e);
    }
  },

  async saveSettings() {
    const camIndex = parseInt(document.getElementById('cfg-cam-index').value, 10);
    const scanNum = parseInt(document.getElementById('cfg-scan-number').value, 10);

    try {
      await App.fetchAPI('/settings', 'POST', {
        camera_index: camIndex,
        scan_number: scanNum
      });
      App.showToast('Settings successfully updated', 'success');
    } catch (e) {
      App.showToast(`Failed to update settings: ${e.message}`, 'error');
    }
  }
};

window.SettingsView = SettingsView;
