/**
 * System Architecture View
 * Interactive module graph detailing verified component boundaries, responsibilities,
 * actual source paths, and input/output contracts.
 */

const ArchitectureView = {
  render() {
    return `
      <div class="section-header">
        <h1 class="section-title">System Architecture & Module Registry</h1>
        <p class="section-desc">Complete architectural pipeline mapping from physical camera acquisition to computer vision, state extraction, 3D simulation, heuristic search, verification, and empirical benchmarking.</p>
      </div>

      <!-- Module Counts Summary -->
      <div class="grid-4" style="margin-bottom: 24px;">
        <div class="stat-card">
          <div class="stat-label">Total Pipeline Modules</div>
          <div class="stat-value" id="arch-total-nodes">14</div>
          <div class="stat-sub">Across 8 core functional packages</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Completed & Verified</div>
          <div class="stat-value" style="color: var(--accent-emerald);" id="arch-completed-nodes">11</div>
          <div class="stat-sub">100% test-backed in repository</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Partially Implemented</div>
          <div class="stat-value" style="color: var(--accent-amber);" id="arch-partial-nodes">1</div>
          <div class="stat-sub">2D net complete, 3D engine in design</div>
        </div>

        <div class="stat-card">
          <div class="stat-label">Planned Future Research</div>
          <div class="stat-value" style="color: var(--text-muted);" id="arch-planned-nodes">2</div>
          <div class="stat-sub">Deep Learning & Reinforcement Learning</div>
        </div>
      </div>

      <!-- Architecture Pipeline Graph Card -->
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <span class="card-title">🗺️ Complete Module Flowchart & Dataflow</span>
          <span style="font-size: 11px; color: var(--text-muted);">Physical Input ➔ Symbolic State ➔ Search ➔ Verification</span>
        </div>

        <div style="padding: 16px; background: #060a12; border-radius: var(--radius-md); border: 1px solid var(--border-subtle); overflow-x: auto;">
          <div style="display: flex; flex-direction: column; gap: 14px; min-width: 800px;" id="architecture-flow-diagram">
            <!-- Populated by JS -->
          </div>
        </div>
      </div>

      <!-- Detailed Module Specifications Table -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">📋 Verified Module Specifications & Contracts</span>
        </div>
        <div class="table-responsive">
          <table class="data-table">
            <thead>
              <tr>
                <th>Module & Stage</th>
                <th>Responsibility</th>
                <th>Source File Path</th>
                <th>Input Contract</th>
                <th>Output Contract</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody id="arch-specs-tbody">
              <tr><td colspan="6" class="text-muted p-4">Loading architecture specifications...</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    `;
  },

  async init() {
    try {
      const data = await App.fetchAPI('/architecture');
      if (!data) return;

      document.getElementById('arch-total-nodes').innerText = data.total_nodes;
      document.getElementById('arch-completed-nodes').innerText = data.completed_nodes;
      document.getElementById('arch-partial-nodes').innerText = data.partial_nodes;
      document.getElementById('arch-planned-nodes').innerText = data.planned_nodes;

      // Render Visual Flow Diagram
      const diagramEl = document.getElementById('architecture-flow-diagram');
      let flowHtml = `
        <div style="display: flex; align-items: center; justify-content: space-between; gap: 10px;">
          ${this.renderFlowNode(data.nodes[0])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[1])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[2])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[3])}
        </div>
        <div style="text-align: center; color: var(--text-muted); font-size: 18px;">⬇</div>
        <div style="display: flex; align-items: center; justify-content: space-between; gap: 10px;">
          ${this.renderFlowNode(data.nodes[4])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[5])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[7])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[9])}
        </div>
        <div style="text-align: center; color: var(--text-muted); font-size: 18px;">⬇</div>
        <div style="display: flex; align-items: center; justify-content: space-between; gap: 10px;">
          ${this.renderFlowNode(data.nodes[10])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[11])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[12])}
          <span style="color:var(--accent-cyan); font-weight:700;">➔</span>
          ${this.renderFlowNode(data.nodes[13])}
        </div>
      `;
      diagramEl.innerHTML = flowHtml;

      // Render Table
      const tbody = document.getElementById('arch-specs-tbody');
      let tableHtml = '';
      data.nodes.forEach(n => {
        const badgeClass = n.status === "Complete" ? "badge-complete" : (n.status === "Partial" ? "badge-partial" : "badge-planned");
        tableHtml += `
          <tr>
            <td><strong>${n.label}</strong></td>
            <td style="font-size: 12px; color: var(--text-secondary); max-width: 240px;">${this.getResponsibility(n.id)}</td>
            <td><code style="font-size: 11px;">${n.file}</code></td>
            <td style="font-size: 11px; color: var(--text-muted);">${n.inputs}</td>
            <td style="font-size: 11px; color: var(--text-primary); font-weight: 500;">${n.outputs}</td>
            <td><span class="nav-badge ${badgeClass}">${n.status}</span></td>
          </tr>
        `;
      });
      tbody.innerHTML = tableHtml;

    } catch (e) {
      console.error(e);
    }
  },

  renderFlowNode(node) {
    if (!node) return '';
    const isComp = node.status === "Complete";
    const isPart = node.status === "Partial";
    const borderColor = isComp ? 'var(--accent-emerald)' : (isPart ? 'var(--accent-amber)' : 'var(--text-muted)');
    return `
      <div style="background:var(--bg-secondary); border:1px solid ${borderColor}; border-radius:6px; padding:10px 14px; flex:1; text-align:center;">
        <div style="font-size:12px; font-weight:700; color:var(--text-primary);">${node.label}</div>
        <div style="font-size:10px; font-family:var(--font-mono); color:var(--text-muted); margin-top:2px;">${node.file}</div>
      </div>
    `;
  },

  getResponsibility(id) {
    const map = {
      cam: "Direct webcam capture with center 360px square crop and persistent disk storage.",
      vis: "OpenCV noise filtering, 3x3 grid slicing, HSV distance classification & confidence estimation.",
      state: "Data structure holding 54 color-coded stickers across six oriented faces.",
      val: "Enforcing physical legality: 54 total stickers, 9/face, 9/color, 6 unique centers.",
      sim: "Mathematical 3D vector rotation model implementing 18 legal face turns and sequence parsing.",
      map: "Bidirectional mapping between real color-coded faces and symbolic simulator notation.",
      bfs: "Exhaustive breadth-first search baseline ensuring guaranteed shortest-path correctness.",
      ida: "Iterative Deepening A* search utilizing admissible heuristic bounds and move pruning.",
      pdb: "Exact 40,320-state corner permutation database generated via exhaustive BFS from solved.",
      ver: "Independent solution verification on clean cloned virtual cube without modifying input.",
      bench: "Depth-wise scaling benchmark harness with 15-second real process-level timeouts.",
      ai: "Planned cost-to-go deep neural network (DeepCubeA) estimating heuristic distance.",
      rl: "Planned autodidactic iteration and policy-value reinforcement learning model.",
      tutor: "2D net visualization active; 3D WebGL orbit controls & CFOP strategy tutor planned."
    };
    return map[id] || "System component.";
  }
};

window.ArchitectureView = ArchitectureView;
