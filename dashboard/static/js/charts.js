/**
 * CubeMind AI — Lightweight Research-Grade SVG Charting Engine
 * Pure vanilla JavaScript SVG charting with labeled axes, units, grids, and hover tooltips.
 * No external dependencies required.
 */

const Charts = {
  /**
   * Render a Dual-Axis Line Chart
   * Options:
   *   containerId: string
   *   title: string
   *   labels: string[] (X axis categories)
   *   series: [
   *     { name: string, data: number[], unit: string, color: string, axis: 'left'|'right' }
   *   ]
   *   xLabel: string
   *   yLeftLabel: string
   *   yRightLabel: string
   *   height: number
   */
  renderDualLineChart(containerId, options) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const width = container.clientWidth || 600;
    const height = options.height || 320;
    const margin = { top: 40, right: 60, bottom: 50, left: 60 };
    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;

    const leftSeries = options.series.filter(s => s.axis !== 'right');
    const rightSeries = options.series.filter(s => s.axis === 'right');

    const leftMax = Math.max(...leftSeries.flatMap(s => s.data), 100);
    const rightMax = rightSeries.length > 0 ? Math.max(...rightSeries.flatMap(s => s.data), 1) * 1.15 : 10;

    const xStep = plotWidth / (options.labels.length - 1 || 1);

    // SVG Construction
    let svg = `<svg viewBox="0 0 ${width} ${height}" class="research-chart-svg" style="width: 100%; height: auto; font-family: var(--font-sans);">`;

    // Background & Title
    svg += `<text x="${margin.left}" y="24" fill="var(--text-primary)" font-size="13" font-weight="700">${options.title || ''}</text>`;

    // Grid lines (5 ticks)
    for (let i = 0; i <= 5; i++) {
      const y = margin.top + (plotHeight * i) / 5;
      svg += `<line x1="${margin.left}" y1="${y}" x2="${margin.left + plotWidth}" y2="${y}" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3" />`;

      // Left axis label
      const leftVal = (leftMax * (5 - i) / 5).toFixed(0);
      svg += `<text x="${margin.left - 10}" y="${y + 4}" fill="var(--text-muted)" font-size="10" text-anchor="end" font-family="var(--font-mono)">${leftVal}${leftSeries[0]?.unit || ''}</text>`;

      // Right axis label if present
      if (rightSeries.length > 0) {
        const rightVal = (rightMax * (5 - i) / 5).toFixed(1);
        svg += `<text x="${margin.left + plotWidth + 10}" y="${y + 4}" fill="var(--text-muted)" font-size="10" text-anchor="start" font-family="var(--font-mono)">${rightVal}${rightSeries[0]?.unit || ''}</text>`;
      }
    }

    // X Axis Labels
    options.labels.forEach((label, idx) => {
      const x = margin.left + idx * xStep;
      svg += `<text x="${x}" y="${margin.top + plotHeight + 20}" fill="var(--text-secondary)" font-size="11" text-anchor="middle" font-family="var(--font-mono)">${label}</text>`;
    });

    // Axis titles
    svg += `<text x="${margin.left + plotWidth / 2}" y="${height - 10}" fill="var(--text-muted)" font-size="11" text-anchor="middle">${options.xLabel || ''}</text>`;
    svg += `<text x="18" y="${margin.top + plotHeight / 2}" fill="var(--text-muted)" font-size="11" text-anchor="middle" transform="rotate(-90 18 ${margin.top + plotHeight / 2})">${options.yLeftLabel || ''}</text>`;
    if (rightSeries.length > 0) {
      svg += `<text x="${width - 15}" y="${margin.top + plotHeight / 2}" fill="var(--text-muted)" font-size="11" text-anchor="middle" transform="rotate(90 ${width - 15} ${margin.top + plotHeight / 2})">${options.yRightLabel || ''}</text>`;
    }

    // Render Series Lines & Points
    options.series.forEach(series => {
      const isRight = (series.axis === 'right');
      const maxVal = isRight ? rightMax : leftMax;

      const points = series.data.map((val, idx) => {
        const x = margin.left + idx * xStep;
        const y = margin.top + plotHeight - (val / maxVal) * plotHeight;
        return { x, y, val };
      });

      const pathData = points.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');

      // Line
      svg += `<path d="${pathData}" fill="none" stroke="${series.color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />`;

      // Area fill underneath
      const areaData = `${pathData} L ${points[points.length - 1].x} ${margin.top + plotHeight} L ${points[0].x} ${margin.top + plotHeight} Z`;
      svg += `<path d="${areaData}" fill="${series.color}" opacity="0.08" />`;

      // Points & Interactive Tooltips
      points.forEach(p => {
        svg += `
          <circle cx="${p.x}" cy="${p.y}" r="4.5" fill="var(--bg-primary)" stroke="${series.color}" stroke-width="2">
            <title>${series.name}: ${p.val}${series.unit || ''}</title>
          </circle>
        `;
      });
    });

    // Legend
    let legendX = margin.left + plotWidth - (options.series.length * 130);
    options.series.forEach(s => {
      svg += `
        <g transform="translate(${legendX}, 18)">
          <rect width="12" height="4" rx="2" fill="${s.color}" y="-3" />
          <text x="18" y="1" fill="var(--text-secondary)" font-size="11">${s.name}</text>
        </g>
      `;
      legendX += 130;
    });

    svg += `</svg>`;
    container.innerHTML = svg;
  },

  /**
   * Render a Grouped / Comparative Bar Chart
   */
  renderBarChart(containerId, options) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const width = container.clientWidth || 600;
    const height = options.height || 260;
    const margin = { top: 35, right: 30, bottom: 45, left: 70 };
    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;

    const isLog = Boolean(options.logarithmic);
    const maxVal = Math.max(...options.data.map(d => d.value), 10);
    const logMax = Math.log10(maxVal || 1);

    const barBand = plotWidth / options.data.length;
    const barWidth = Math.min(barBand * 0.55, 60);

    let svg = `<svg viewBox="0 0 ${width} ${height}" class="research-chart-svg" style="width: 100%; height: auto; font-family: var(--font-sans);">`;

    // Title
    svg += `<text x="${margin.left}" y="20" fill="var(--text-primary)" font-size="13" font-weight="700">${options.title || ''}</text>`;

    // Grid lines
    for (let i = 0; i <= 4; i++) {
      const y = margin.top + (plotHeight * i) / 4;
      svg += `<line x1="${margin.left}" y1="${y}" x2="${margin.left + plotWidth}" y2="${y}" stroke="rgba(255,255,255,0.06)" stroke-dasharray="3,3" />`;

      let tickVal;
      if (isLog) {
        const exp = Math.round((logMax * (4 - i)) / 4);
        tickVal = Math.pow(10, exp).toLocaleString();
      } else {
        tickVal = Math.round((maxVal * (4 - i)) / 4).toLocaleString();
      }
      svg += `<text x="${margin.left - 10}" y="${y + 4}" fill="var(--text-muted)" font-size="10" text-anchor="end" font-family="var(--font-mono)">${tickVal}</text>`;
    }

    // Y Axis Label
    svg += `<text x="18" y="${margin.top + plotHeight / 2}" fill="var(--text-muted)" font-size="11" text-anchor="middle" transform="rotate(-90 18 ${margin.top + plotHeight / 2})">${options.yLabel || ''}</text>`;

    // Render Bars
    options.data.forEach((item, idx) => {
      const x = margin.left + idx * barBand + (barBand - barWidth) / 2;
      let ratio;
      if (isLog) {
        ratio = item.value <= 1 ? 0.02 : Math.log10(item.value) / logMax;
      } else {
        ratio = item.value / maxVal;
      }
      ratio = Math.max(0.01, Math.min(1.0, ratio));

      const barH = plotHeight * ratio;
      const y = margin.top + plotHeight - barH;

      // Bar rectangle
      svg += `
        <rect x="${x}" y="${y}" width="${barWidth}" height="${barH}" rx="3" fill="${item.color || 'var(--accent-cyan)'}" opacity="0.9">
          <title>${item.label}: ${item.value.toLocaleString()} ${options.unit || ''}</title>
        </rect>
      `;

      // Value label on top of bar
      svg += `
        <text x="${x + barWidth / 2}" y="${y - 6}" fill="var(--text-primary)" font-size="11" font-weight="700" text-anchor="middle" font-family="var(--font-mono)">
          ${item.value >= 1000 ? item.value.toLocaleString() : item.value}
        </text>
      `;

      // Category label under bar
      svg += `
        <text x="${x + barWidth / 2}" y="${margin.top + plotHeight + 18}" fill="var(--text-secondary)" font-size="11" text-anchor="middle">
          ${item.label}
        </text>
      `;
      if (item.sub) {
        svg += `
          <text x="${x + barWidth / 2}" y="${margin.top + plotHeight + 32}" fill="var(--text-muted)" font-size="9" text-anchor="middle">
            ${item.sub}
          </text>
        `;
      }
    });

    svg += `</svg>`;
    container.innerHTML = svg;
  }
};

window.Charts = Charts;
