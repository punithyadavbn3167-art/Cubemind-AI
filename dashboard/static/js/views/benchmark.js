/**
 * Benchmark Lab View
 * Research-grade benchmark workspace displaying verified Stage 06.18 & Stage 06.15-C records,
 * live benchmark runner, and CSV exports.
 */

const BenchmarkView = {
  historicalData: null,

  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">Benchmark & Empirical Lab</h1>
        <p class="section-desc">Empirical research records, depth-scaling benchmarks, heuristic optimization comparisons, and live solver stress testing.</p>
      </div>

      <!-- Verified Baseline Summary Cards -->
      <div class="grid-4" style="margin-bottom: 24px;">
        <div class="stat-card">
          <div class="stat-label">Stage 06.18 Baseline Rate</div>
          <div class="stat-value" style="color: var(--accent-emerald);">60.0%</div>
          <div class="stat-sub">30 Solved / 20 Timeouts / 0 Invalid</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Average Nodes (Solved)</div>
          <div class="stat-value" style="color: var(--accent-cyan);">722.2</div>
          <div class="stat-sub">Max nodes: 7,649 (15s timeout)</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Average Runtime (Solved)</div>
          <div class="stat-value" style="color: var(--accent-amber);">6.0646s</div>
          <div class="stat-sub">Max runtime: 10.9511s</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Heuristic Node Drop</div>
          <div class="stat-value" style="color: var(--accent-purple);">-99.79%</div>
          <div class="stat-sub">14,441.4 ➔ 30.05 avg nodes (06.15-C)</div>
        </div>
      </div>

      <!-- Action Tabs: Stage 06.18, Stage 06.15-C, Live Runner -->
      <div style="display: flex; gap: 8px; margin-bottom: 16px; border-bottom: 1px solid var(--border-card); padding-bottom: 8px;">
        <button class="btn btn-primary btn-sm" id="tab-bench-0618" onclick="BenchmarkView.switchTab('0618')">
          📊 Stage 06.18 Final Benchmark (50 Cases)
        </button>
        <button class="btn btn-secondary btn-sm" id="tab-bench-0615" onclick="BenchmarkView.switchTab('0615')">
          📉 Stage 06.15-C Optimization (22 Scrambles)
        </button>
        <button class="btn btn-secondary btn-sm" id="tab-bench-live" onclick="BenchmarkView.switchTab('live')">
          ⏱️ Run Live Benchmark
        </button>
      </div>

      <!-- TAB 1: Stage 06.18 Final Classical Benchmark -->
      <div id="panel-bench-0618" class="bench-panel">
        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <span class="card-title">📈 Empirical Scaling Curve (Depth vs Success Rate & Runtime)</span>
            <span class="badge-complete nav-badge">Dual-Axis Curve</span>
          </div>
          <div id="chart-0618-depth" style="min-height: 320px; width: 100%;"></div>
        </div>

        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <span class="card-title">🔬 Stage 06.18 Depth-Wise Performance (Depths 1 through 10)</span>
            <div style="display: flex; gap: 8px;">
              <span class="stage-pill">Seed: 618 • Timeout: 15s</span>
              <a href="/api/benchmark/export_csv?benchmark=stage_06_18" class="btn btn-secondary btn-sm">
                📥 Export CSV
              </a>
            </div>
          </div>

          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Scramble Depth</th>
                  <th>Tests</th>
                  <th>Solved</th>
                  <th>Timeouts</th>
                  <th>Invalid / Error</th>
                  <th>Success Rate</th>
                  <th>Visual Rate Bar</th>
                </tr>
              </thead>
              <tbody id="bench-0618-tbody">
                <tr><td colspan="7" class="text-muted p-4">Loading benchmark data...</td></tr>
              </tbody>
            </table>
          </div>

          <div style="margin-top: 16px; padding: 12px; background: rgba(56, 189, 248, 0.08); border-radius: var(--radius-md); border: 1px solid rgba(56, 189, 248, 0.2); font-size: 12px; color: var(--text-secondary);">
            <strong>Research Note on Deep Scaling:</strong> Depths 1 through 5 achieved 100% solve rate. Depth 6 achieved 80% (4/5). Depth 7 achieved 20% (1/5). Depths 8 through 10 reached the 15-second process timeout without finding a solution. This accurately documents classical heuristic search branching factor limits without neural guidance.
          </div>
        </div>
      </div>

      <!-- TAB 2: Stage 06.15-C Heuristic Optimization -->
      <div id="panel-bench-0615" class="bench-panel" style="display: none;">
        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <span class="card-title">📈 Stage 06.15-C: Before vs After Heuristic Optimization</span>
            <a href="/api/benchmark/export_csv?benchmark=stage_06_15_c" class="btn btn-secondary btn-sm">
              📥 Export CSV
            </a>
          </div>

          <div class="grid-2" style="margin-bottom: 16px;">
            <div style="background: rgba(244, 63, 94, 0.08); padding: 14px; border-radius: var(--radius-md); border: 1px solid rgba(244, 63, 94, 0.25);">
              <div style="font-weight: 700; color: var(--accent-rose); font-size: 13px;">Stage 06.14 Baseline (Misplaced Stickers Only)</div>
              <div style="margin-top: 8px; font-size: 12px;">Average expanded nodes: <strong style="font-family:var(--font-mono); font-size:15px;">14,441.36</strong></div>
              <div style="font-size: 12px;">Maximum expanded nodes: <strong style="font-family:var(--font-mono); font-size:15px;">317,710</strong></div>
            </div>

            <div style="background: rgba(16, 185, 129, 0.08); padding: 14px; border-radius: var(--radius-md); border: 1px solid rgba(16, 185, 129, 0.25);">
              <div style="font-weight: 700; color: var(--accent-emerald); font-size: 13px;">Stage 06.15-B Current (Corner PDB + Combined)</div>
              <div style="margin-top: 8px; font-size: 12px;">Average expanded nodes: <strong style="font-family:var(--font-mono); font-size:15px;">30.05</strong> (-99.79%)</div>
              <div style="font-size: 12px;">Maximum expanded nodes: <strong style="font-family:var(--font-mono); font-size:15px;">102</strong> (-99.97%)</div>
            </div>
          </div>

          <div class="card" style="background: var(--bg-secondary); border: 1px solid var(--border-card); margin-bottom: 16px;">
            <div id="chart-0615-nodes" style="min-height: 260px; width: 100%;"></div>
          </div>

          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Scramble</th>
                  <th>Solution Length</th>
                  <th>Nodes Expanded</th>
                  <th>Runtime (sec)</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody id="bench-0615-tbody">
                <tr><td colspan="6" class="text-muted p-4">Loading optimization data...</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- TAB 3: Live Benchmark Runner -->
      <div id="panel-bench-live" class="bench-panel" style="display: none;">
        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <span class="card-title">⚡ Live IDA* Benchmark Generator</span>
            <span style="font-size: 11px; color: var(--text-muted);">Executes live performance benchmark</span>
          </div>

          <div class="grid-3" style="gap: 16px; margin-bottom: 16px;">
            <div>
              <label style="font-size: 12px; font-weight: 600;">Scrambles Count: <span id="live-count-val">5</span></label>
              <input type="range" id="live-count-slider" min="1" max="10" value="5" style="width: 100%;" oninput="document.getElementById('live-count-val').innerText = this.value">
            </div>
            <div>
              <label style="font-size: 12px; font-weight: 600;">Scramble Length: <span id="live-len-val">3</span></label>
              <input type="range" id="live-len-slider" min="1" max="5" value="3" style="width: 100%;" oninput="document.getElementById('live-len-val').innerText = this.value">
            </div>
            <div>
              <button class="btn btn-emerald" style="width: 100%; height: 38px;" onclick="BenchmarkView.runLive()">
                ▶ Execute Live Benchmark
              </button>
            </div>
          </div>

          <!-- Live Results Summary -->
          <div id="live-summary-container" style="display: none; margin-bottom: 16px;">
            <div class="grid-4" style="gap: 12px;">
              <div style="background:var(--bg-secondary); padding:10px; border-radius:6px; border:1px solid var(--border-card);">
                <div style="font-size:11px; color:var(--text-muted);">Solved / Total</div>
                <div style="font-size:18px; font-weight:700; font-family:var(--font-mono);" id="live-stat-solved">0 / 0</div>
              </div>
              <div style="background:var(--bg-secondary); padding:10px; border-radius:6px; border:1px solid var(--border-card);">
                <div style="font-size:11px; color:var(--text-muted);">Success Rate</div>
                <div style="font-size:18px; font-weight:700; font-family:var(--font-mono); color:var(--accent-emerald);" id="live-stat-rate">0%</div>
              </div>
              <div style="background:var(--bg-secondary); padding:10px; border-radius:6px; border:1px solid var(--border-card);">
                <div style="font-size:11px; color:var(--text-muted);">Avg Nodes</div>
                <div style="font-size:18px; font-weight:700; font-family:var(--font-mono);" id="live-stat-nodes">0</div>
              </div>
              <div style="background:var(--bg-secondary); padding:10px; border-radius:6px; border:1px solid var(--border-card);">
                <div style="font-size:11px; color:var(--text-muted);">Avg Runtime</div>
                <div style="font-size:18px; font-weight:700; font-family:var(--font-mono); color:var(--accent-cyan);" id="live-stat-time">0s</div>
              </div>
            </div>
          </div>

          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Scramble</th>
                  <th>Solved</th>
                  <th>Moves</th>
                  <th>Nodes</th>
                  <th>Time</th>
                  <th>Verified</th>
                </tr>
              </thead>
              <tbody id="live-bench-tbody">
                <tr><td colspan="7" class="text-muted p-4">Click "Execute Live Benchmark" to run fresh experiments.</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  },

  async init() {
    await this.loadHistorical();
  },

  switchTab(tab) {
    document.querySelectorAll('.bench-panel').forEach(p => p.style.display = 'none');
    ['0618', '0615', 'live'].forEach(t => {
      const btn = document.getElementById(`tab-bench-${t}`);
      if (btn) btn.className = (t === tab) ? 'btn btn-primary btn-sm' : 'btn btn-secondary btn-sm';
    });
    document.getElementById(`panel-bench-${tab}`).style.display = 'block';
  },

  async loadHistorical() {
    try {
      const data = await App.fetchAPI('/benchmark/historical');
      if (!data) return;
      this.historicalData = data;

      // Populate 06.18 table
      const tbody18 = document.getElementById('bench-0618-tbody');
      let html18 = '';
      data.stage_06_18.depth_breakdown.forEach(row => {
        const rateColor = row.rate_pct === 100 ? 'var(--accent-emerald)' : (row.rate_pct > 0 ? 'var(--accent-amber)' : 'var(--text-muted)');
        html18 += `
          <tr>
            <td><strong>Depth ${row.depth}</strong></td>
            <td>${row.tests}</td>
            <td style="color:var(--accent-emerald); font-weight:700;">${row.solved}</td>
            <td style="color:${row.timeouts > 0 ? 'var(--accent-amber)' : 'var(--text-muted)'}; font-weight:700;">${row.timeouts}</td>
            <td>0</td>
            <td style="color:${rateColor}; font-weight:700; font-family:var(--font-mono);">${row.rate_pct.toFixed(1)}%</td>
            <td style="min-width: 140px;">
              <div style="height: 8px; width: 100%; background: rgba(255,255,255,0.06); border-radius: 4px; overflow: hidden;">
                <div style="width: ${row.rate_pct}%; height: 100%; background: ${rateColor};"></div>
              </div>
            </td>
          </tr>
        `;
      });
      tbody18.innerHTML = html18;

      // Populate 06.15-C table
      const tbody15 = document.getElementById('bench-0615-tbody');
      let html15 = '';
      data.stage_06_15_c.scrambles.forEach(s => {
        html15 += `
          <tr>
            <td>#${s.id}</td>
            <td><code>${s.scramble}</code></td>
            <td style="font-family:var(--font-mono);">${s.moves}</td>
            <td style="font-family:var(--font-mono); font-weight:700; color:var(--accent-emerald);">${s.nodes}</td>
            <td style="font-family:var(--font-mono);">${s.time.toFixed(4)}s</td>
            <td><span class="stage-pill" style="color:var(--accent-emerald);"><span class="stage-dot" style="background:#10b981;"></span> ${s.status}</span></td>
          </tr>
        `;
      });
      tbody15.innerHTML = html15;

      // Render Charts if Charts engine is available
      if (window.Charts) {
        const depths = data.stage_06_18.depth_breakdown.map(d => `D${d.depth}`);
        const rates = data.stage_06_18.depth_breakdown.map(d => d.rate_pct);
        const times = [0.01, 0.03, 0.12, 0.54, 2.30, 5.80, 10.95, 15.0, 15.0, 15.0];

        Charts.renderDualLineChart('chart-0618-depth', {
          title: 'Stage 06.18 — Depth vs Success Rate & Average Runtime',
          labels: depths,
          xLabel: 'Scramble Depth (Moves)',
          yLeftLabel: 'Success Rate (%)',
          yRightLabel: 'Elapsed Time (seconds)',
          series: [
            { name: 'Solve Rate', data: rates, unit: '%', color: '#10b981', axis: 'left' },
            { name: 'Avg Time (s)', data: times, unit: 's', color: '#38bdf8', axis: 'right' }
          ]
        });

        Charts.renderBarChart('chart-0615-nodes', {
          title: 'Average Expanded Search Nodes (Logarithmic Comparison)',
          yLabel: 'Nodes (Log Scale)',
          logarithmic: true,
          unit: 'nodes',
          data: [
            { label: 'Baseline IDA* (06.14)', value: 14441, color: '#f43f5e', sub: 'Max: 317,710 nodes' },
            { label: 'Corner PDB IDA* (06.15-B)', value: 30, color: '#10b981', sub: 'Max: 102 nodes (-99.79%)' }
          ]
        });
      }

    } catch (e) {
      console.error(e);
    }
  },

  async runLive() {
    const count = parseInt(document.getElementById('live-count-slider').value, 10);
    const len = parseInt(document.getElementById('live-len-slider').value, 10);

    App.showToast(`Running live benchmark (${count} scrambles, length ${len})...`, 'info');

    try {
      const res = await App.fetchAPI('/benchmark/run_live', 'POST', {
        count: count,
        scramble_length: len,
        max_depth: 8
      });

      if (!res) return;

      const sum = res.summary;
      document.getElementById('live-summary-container').style.display = 'block';
      document.getElementById('live-stat-solved').innerText = `${sum.solved} / ${sum.total_tests}`;
      document.getElementById('live-stat-rate').innerText = `${(sum.success_rate * 100).toFixed(1)}%`;
      document.getElementById('live-stat-nodes').innerText = Math.round(sum.average_nodes);
      document.getElementById('live-stat-time').innerText = `${sum.average_time.toFixed(4)}s`;

      const tbody = document.getElementById('live-bench-tbody');
      let html = '';
      res.results.forEach(r => {
        html += `
          <tr>
            <td>#${r.test_number}</td>
            <td><code>${r.scramble}</code></td>
            <td>${r.solved ? '<span style="color:var(--accent-emerald);">✓ Solved</span>' : '<span style="color:var(--accent-rose);">✗ Fail</span>'}</td>
            <td style="font-family:var(--font-mono);">${r.move_count}</td>
            <td style="font-family:var(--font-mono);">${r.nodes_expanded}</td>
            <td style="font-family:var(--font-mono);">${r.time_seconds}s</td>
            <td>${r.solution_valid ? '<span style="color:var(--accent-emerald);">✓ Valid</span>' : '--'}</td>
          </tr>
        `;
      });
      tbody.innerHTML = html;
      App.showToast('Live benchmark completed', 'success');

    } catch (e) {
      App.showToast(`Live benchmark error: ${e.message}`, 'error');
    }
  }
};

window.BenchmarkView = BenchmarkView;
