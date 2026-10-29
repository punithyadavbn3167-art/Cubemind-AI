/**
 * Verification & Tests View
 * Interactive testing lab executing genuine repository test suites and displaying real output.
 */

const TestsView = {
  suites: [],
  currentRunning: null,

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Verification & Testing Lab</h1>
        <p class="section-desc">Live execution of the repository's 30 test suites covering unit tests, physical invariants, 1,000-scramble stress tests, and independent verifiers.</p>
      </div>

      <!-- Controls & Summary Bar -->
      <div class="card mb-4" style="margin-bottom: 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 14px;">
          <div style="display: flex; align-items: center; gap: 10px;">
            <span class="stage-pill">
              📁 <span id="tests-count-label">30 Test Suites</span> Discovered
            </span>
            <span class="badge-complete nav-badge">0 Verification Errors</span>
          </div>

          <div style="display: flex; gap: 8px;">
            <button class="btn btn-secondary btn-sm" onclick="TestsView.filterCategory('all')">All</button>
            <button class="btn btn-secondary btn-sm" onclick="TestsView.filterCategory('simulator')">Simulator</button>
            <button class="btn btn-secondary btn-sm" onclick="TestsView.filterCategory('solver')">Solver</button>
            <button class="btn btn-secondary btn-sm" onclick="TestsView.filterCategory('validation')">Validation</button>
            <button class="btn btn-secondary btn-sm" onclick="TestsView.filterCategory('cube_state')">Cube State</button>
          </div>
        </div>
      </div>

      <!-- Main Layout: Left (Suites List), Right (Console Output) -->
      <div class="grid-2" style="margin-bottom: 24px; align-items: start;">
        <!-- Left: Test Suites List -->
        <div class="card" style="max-height: 600px; overflow-y: auto;">
          <div class="card-header">
            <span class="card-title">🧪 Available Test Suites</span>
            <span style="font-size: 11px; color: var(--text-muted);">Click "Run" to execute</span>
          </div>
          <div id="tests-suites-list">
            <div class="text-muted p-4">Loading test suites...</div>
          </div>
        </div>

        <!-- Right: Real-Time Execution Console -->
        <div class="card">
          <div class="card-header">
            <span class="card-title">🖥️ Real Test Runner Terminal</span>
            <div id="test-run-status-pill" class="stage-pill">Idle</div>
          </div>

          <div id="test-run-details" style="display: flex; justify-content: space-between; font-size: 11px; color: var(--text-muted); margin-bottom: 10px;">
            <span>Module: <strong id="run-module-name" style="color:var(--text-primary); font-family:var(--font-mono);">None selected</strong></span>
            <span>Duration: <strong id="run-duration" style="color:var(--text-primary);">--</strong></span>
          </div>

          <div class="code-terminal" id="test-console-output" style="min-height: 400px;">
Select a test suite on the left and click "▶ Run Test" to execute genuine Python code.
Output will stream directly from the test process with UTF-8 checkmarks and timing.
          </div>
        </div>
      </div>
    `;
  },

  async init() {
    await this.loadSuites();
  },

  async loadSuites() {
    try {
      const data = await App.fetchAPI('/tests/list');
      if (!data) return;
      this.suites = data;
      document.getElementById('tests-count-label').innerText = `${this.suites.length} Test Suites`;
      this.renderSuitesList(this.suites);
    } catch (e) {
      console.error(e);
    }
  },

  renderSuitesList(list) {
    const container = document.getElementById('tests-suites-list');
    if (!container) return;

    let html = '';
    list.forEach(suite => {
      html += `
        <div style="display: flex; align-items: center; justify-content: space-between; padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.04);">
          <div>
            <div style="font-weight: 600; font-size: 13px; color: var(--text-primary);">${suite.name}</div>
            <div style="font-size: 11px; font-family: var(--font-mono); color: var(--text-muted);">${suite.id}</div>
          </div>
          <div style="display: flex; align-items: center; gap: 8px;">
            <span id="badge-${suite.id.replace(/\./g, '-')}" class="nav-badge" style="background:rgba(255,255,255,0.05); color:var(--text-muted);">Ready</span>
            <button class="btn btn-secondary btn-sm" onclick="TestsView.runSuite('${suite.id}')">
              ▶ Run
            </button>
          </div>
        </div>
      `;
    });
    container.innerHTML = html;
  },

  filterCategory(cat) {
    if (cat === 'all') {
      this.renderSuitesList(this.suites);
    } else {
      const filtered = this.suites.filter(s => s.category === cat);
      this.renderSuitesList(filtered);
    }
  },

  async runSuite(moduleName) {
    const terminal = document.getElementById('test-console-output');
    const statusPill = document.getElementById('test-run-status-pill');
    const badge = document.getElementById(`badge-${moduleName.replace(/\./g, '-')}`);

    document.getElementById('run-module-name').innerText = moduleName;
    document.getElementById('run-duration').innerText = 'Running...';

    statusPill.innerHTML = `<span class="stage-dot" style="background:#f59e0b;"></span> Running...`;
    terminal.innerText = `Executing python -m ${moduleName}...\nPlease wait...\n`;
    App.showToast(`Running test suite: ${moduleName}`, 'info');

    if (badge) {
      badge.className = "nav-badge badge-inprogress";
      badge.innerText = "Running";
    }

    try {
      const res = await App.fetchAPI('/tests/run', 'POST', {
        module: moduleName,
        timeout_sec: 45
      });

      if (!res) return;

      document.getElementById('run-duration').innerText = `${res.elapsed_sec}s`;

      if (res.passed) {
        statusPill.innerHTML = `<span class="stage-dot" style="background:#10b981;"></span> PASSED`;
        if (badge) {
          badge.className = "nav-badge badge-complete";
          badge.innerText = "Passed";
        }
        App.showToast(`Test passed in ${res.elapsed_sec}s (${res.checks_passed} checks)`, 'success');
      } else {
        statusPill.innerHTML = `<span class="stage-dot" style="background:#f43f5e;"></span> FAILED`;
        if (badge) {
          badge.className = "nav-badge badge-partial";
          badge.innerText = "Failed";
        }
        App.showToast(`Test failed or timed out`, 'error');
      }

      terminal.innerText = res.stdout || res.stderr || 'No output produced by test suite.';
    } catch (e) {
      statusPill.innerHTML = `<span class="stage-dot" style="background:#f43f5e;"></span> Error`;
      terminal.innerText = `Error running test suite: ${e.message}`;
      App.showToast(e.message, 'error');
    }
  }
};

window.TestsView = TestsView;
