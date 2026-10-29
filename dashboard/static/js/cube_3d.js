/**
 * CubeMind AI — Isometric 3D Rubik's Cube Visualizer Component
 * Pure SVG isometric projection of a 3D Rubik's Cube with perspective toggle,
 * layer highlighting, and real-time state synchronization.
 */

const Cube3D = {
  viewAngle: "default", // "default" (U-F-R) or "reverse" (D-B-L)

  toggleViewAngle() {
    this.viewAngle = (this.viewAngle === "default") ? "reverse" : "default";
  },

  /**
   * Render an SVG isometric 3D cube given a faces dictionary:
   * faces: { up, down, front, back, left, right }
   */
  renderSVG(faces, size = 260) {
    if (!faces) {
      return '<div class="text-muted p-4">No cube state loaded</div>';
    }

    const isReverse = (this.viewAngle === "reverse");
    const topFace = isReverse ? "down" : "up";
    const leftFace = isReverse ? "back" : "front";
    const rightFace = isReverse ? "left" : "right";

    const topStickers = faces[topFace] || Array(9).fill("?");
    const leftStickers = faces[leftFace] || Array(9).fill("?");
    const rightStickers = faces[rightFace] || Array(9).fill("?");

    // Geometry constants
    const cx = size / 2;
    const cy = size / 2;
    const scale = size / 3.4;
    const d = scale / 3;

    // Isometric projection angle (30 deg)
    const cos30 = Math.cos(Math.PI / 6);
    const sin30 = Math.sin(Math.PI / 6);

    let svg = `
      <div class="cube-3d-wrapper" style="position: relative; display: flex; flex-direction: column; align-items: center;">
        <svg viewBox="0 0 ${size} ${size}" class="cube-3d-svg" style="width: ${size}px; height: ${size}px; filter: drop-shadow(0 10px 20px rgba(0,0,0,0.4));">
    `;

    // 1. TOP FACE (Rhombus tiles)
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        const idx = r * 3 + c;
        const colorVal = topStickers[idx];
        const hex = this.getHexColor(colorVal);

        // Compute 4 corner points of top tile
        const p1 = this.topIsoPoint(cx, cy, scale, c * d, r * d, cos30, sin30);
        const p2 = this.topIsoPoint(cx, cy, scale, (c + 1) * d, r * d, cos30, sin30);
        const p3 = this.topIsoPoint(cx, cy, scale, (c + 1) * d, (r + 1) * d, cos30, sin30);
        const p4 = this.topIsoPoint(cx, cy, scale, c * d, (r + 1) * d, cos30, sin30);

        svg += `
          <polygon points="${p1.x},${p1.y} ${p2.x},${p2.y} ${p3.x},${p3.y} ${p4.x},${p4.y}"
            fill="${hex}" stroke="#0b0f19" stroke-width="2.5" stroke-linejoin="round"
            class="sticker-3d-tile">
            <title>${topFace.toUpperCase()} [${r},${c}]: ${colorVal}</title>
          </polygon>
        `;
      }
    }

    // 2. LEFT / FRONT FACE
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        const idx = r * 3 + c;
        const colorVal = leftStickers[idx];
        const hex = this.getHexColor(colorVal);

        const p1 = this.leftIsoPoint(cx, cy, scale, c * d, r * d, cos30, sin30);
        const p2 = this.leftIsoPoint(cx, cy, scale, (c + 1) * d, r * d, cos30, sin30);
        const p3 = this.leftIsoPoint(cx, cy, scale, (c + 1) * d, (r + 1) * d, cos30, sin30);
        const p4 = this.leftIsoPoint(cx, cy, scale, c * d, (r + 1) * d, cos30, sin30);

        // Apply slight shadow to left face for depth
        svg += `
          <polygon points="${p1.x},${p1.y} ${p2.x},${p2.y} ${p3.x},${p3.y} ${p4.x},${p4.y}"
            fill="${hex}" stroke="#0b0f19" stroke-width="2.5" stroke-linejoin="round"
            class="sticker-3d-tile">
            <title>${leftFace.toUpperCase()} [${r},${c}]: ${colorVal}</title>
          </polygon>
          <polygon points="${p1.x},${p1.y} ${p2.x},${p2.y} ${p3.x},${p3.y} ${p4.x},${p4.y}"
            fill="black" opacity="0.1" pointer-events="none" />
        `;
      }
    }

    // 3. RIGHT FACE
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        const idx = r * 3 + c;
        const colorVal = rightStickers[idx];
        const hex = this.getHexColor(colorVal);

        const p1 = this.rightIsoPoint(cx, cy, scale, c * d, r * d, cos30, sin30);
        const p2 = this.rightIsoPoint(cx, cy, scale, (c + 1) * d, r * d, cos30, sin30);
        const p3 = this.rightIsoPoint(cx, cy, scale, (c + 1) * d, (r + 1) * d, cos30, sin30);
        const p4 = this.rightIsoPoint(cx, cy, scale, c * d, (r + 1) * d, cos30, sin30);

        // Apply slight darker shade to right face for 3D realism
        svg += `
          <polygon points="${p1.x},${p1.y} ${p2.x},${p2.y} ${p3.x},${p3.y} ${p4.x},${p4.y}"
            fill="${hex}" stroke="#0b0f19" stroke-width="2.5" stroke-linejoin="round"
            class="sticker-3d-tile">
            <title>${rightFace.toUpperCase()} [${r},${c}]: ${colorVal}</title>
          </polygon>
          <polygon points="${p1.x},${p1.y} ${p2.x},${p2.y} ${p3.x},${p3.y} ${p4.x},${p4.y}"
            fill="black" opacity="0.22" pointer-events="none" />
        `;
      }
    }

    svg += `
        </svg>
        <div style="margin-top: 6px; display: flex; align-items: center; gap: 8px;">
          <span style="font-size: 11px; font-weight: 600; color: var(--text-muted);">
            Perspective: <strong>${topFace.toUpperCase()} • ${leftFace.toUpperCase()} • ${rightFace.toUpperCase()}</strong>
          </span>
          <button class="btn btn-secondary btn-sm" style="font-size: 10px; padding: 2px 8px;" onclick="Cube3D.togglePerspective()">
            🔄 Flip Angle
          </button>
        </div>
      </div>
    `;

    return svg;
  },

  topIsoPoint(cx, cy, s, x, y, cos30, sin30) {
    return {
      x: cx + (x - y) * cos30,
      y: cy - (s * sin30) + (x + y) * sin30 - s * 0.45
    };
  },

  leftIsoPoint(cx, cy, s, x, y, cos30, sin30) {
    const originY = cy - (s * sin30) + (s + 0) * sin30 - s * 0.45;
    return {
      x: cx - (s - x) * cos30,
      y: originY + (x) * sin30 + y
    };
  },

  rightIsoPoint(cx, cy, s, x, y, cos30, sin30) {
    const originY = cy - (s * sin30) + (s + 0) * sin30 - s * 0.45;
    return {
      x: cx + x * cos30,
      y: originY + (s - x) * sin30 + y
    };
  },

  getHexColor(code) {
    const map = {
      "W": "#f8fafc", "WHITE": "#f8fafc", "U": "#f8fafc",
      "Y": "#facc15", "YELLOW": "#facc15", "D": "#facc15",
      "R": "#ef4444", "RED": "#ef4444",
      "O": "#f97316", "ORANGE": "#f97316", "L": "#f97316",
      "G": "#22c55e", "GREEN": "#22c55e", "F": "#22c55e",
      "B": "#3b82f6", "BLUE": "#3b82f6",
      "?": "#475569"
    };
    return map[String(code).toUpperCase()] || "#475569";
  },

  togglePerspective() {
    this.toggleViewAngle();
    if (window.App && window.App.activeView === "simulator") {
      window.SimulatorView.refreshState();
    } else if (window.App && window.App.activeView === "solver") {
      window.SolverView.refreshDisplay();
    } else if (window.App && window.App.activeView === "visualization") {
      window.VisualizationView.init();
    }
  }
};

window.Cube3D = Cube3D;
