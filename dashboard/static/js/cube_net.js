/**
 * CubeMind AI — 2D Cube Net Renderer Component
 * Renders standard unfolding of Rubik's cube:
 *         [ U ]
 *   [ L ] [ F ] [ R ] [ B ]
 *         [ D ]
 */

const CubeNet = {
  // Standard face positioning in 4x3 grid
  faceLayout: [
    { face: "up",    symbol: "U", col: 2, row: 1 },
    { face: "left",  symbol: "L", col: 1, row: 2 },
    { face: "front", symbol: "F", col: 2, row: 2 },
    { face: "right", symbol: "R", col: 3, row: 2 },
    { face: "back",  symbol: "B", col: 4, row: 2 },
    { face: "down",  symbol: "D", col: 2, row: 3 },
  ],

  // Color mapping for symbolic or color-coded values
  colorMap: {
    "W": "c-W", "WHITE": "c-W", "U": "c-W",
    "Y": "c-Y", "YELLOW": "c-Y", "D": "c-Y",
    "R": "c-R", "RED": "c-R",
    "O": "c-O", "ORANGE": "c-O", "L": "c-O",
    "G": "c-G", "GREEN": "c-G", "F": "c-G",
    "B": "c-B", "BLUE": "c-B",
    "?": "c-unknown"
  },

  /**
   * Render HTML for 2D net given a faces dictionary:
   * faces: { front: [...9], right: [...9], back: [...9], left: [...9], up: [...9], down: [...9] }
   * size: 'sm', 'md', 'lg'
   */
  renderHTML(faces, size = 'md') {
    if (!faces) {
      return '<div class="text-muted p-4">No cube state loaded</div>';
    }

    const boxSize = size === 'sm' ? '72px' : (size === 'lg' ? '120px' : '96px');

    let html = `
      <div class="cube-net-wrapper">
        <div class="cube-net-grid" style="grid-template-columns: repeat(4, ${boxSize}); grid-template-rows: repeat(3, ${boxSize});">
    `;

    this.faceLayout.forEach(item => {
      const faceStickers = faces[item.face] || Array(9).fill("?");
      const posClass = `pos-${item.symbol.toLowerCase()}`;

      html += `
        <div class="face-net-box ${posClass}" title="${item.face.toUpperCase()} face">
          <span class="face-label-tag">${item.symbol}</span>
      `;

      faceStickers.forEach((sticker, idx) => {
        const colorClass = this.getColorClass(sticker);
        const isCenter = idx === 4;
        html += `
          <div class="sticker-cell ${colorClass}" data-face="${item.face}" data-index="${idx}">
            ${isCenter ? `<span style="font-size:9px; opacity:0.8;">${sticker}</span>` : ''}
          </div>
        `;
      });

      html += `</div>`;
    });

    html += `
        </div>
      </div>
    `;

    return html;
  },

  getColorClass(value) {
    if (!value) return "c-unknown";
    const v = String(value).toUpperCase();
    return this.colorMap[v] || "c-unknown";
  }
};

window.CubeNet = CubeNet;
