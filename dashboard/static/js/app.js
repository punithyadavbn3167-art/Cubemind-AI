/**
 * CubeMind AI — Main Dashboard Application Controller
 * Handles routing, API integration, view mounting, theme toggling, and global toasts.
 */

const App = {
  activeView: 'overview',
  views: {},

  init() {
    this.registerViews();
    this.setupNavigation();
    this.setupThemeToggle();
    this.setupRefreshButton();

    // Check URL hash or default to overview
    const hash = window.location.hash.replace('#/', '');
    if (hash && this.views[hash]) {
      this.navigateTo(hash);
    } else {
      this.navigateTo('overview');
    }
  },

  registerViews() {
    this.views = {
      overview: window.OverviewView,
      camera: window.CameraView,
      vision: window.VisionView,
      state: window.StateView,
      validation: window.ValidationView,
      simulator: window.SimulatorView,
      solver: window.SolverView,
      tests: window.TestsView,
      benchmark: window.BenchmarkView,
      aiml: window.AimlView,
      visualization: window.VisualizationView,
      architecture: window.ArchitectureView,
      settings: window.SettingsView
    };
  },

  setupNavigation() {
    document.querySelectorAll('.nav-item').forEach(item => {
      item.addEventListener('click', (e) => {
        e.preventDefault();
        const target = item.getAttribute('data-target');
        if (target) {
          this.navigateTo(target);
        }
      });
    });

    window.addEventListener('hashchange', () => {
      const hash = window.location.hash.replace('#/', '');
      if (hash && this.views[hash] && hash !== this.activeView) {
        this.navigateTo(hash);
      }
    });
  },

  async navigateTo(viewId, params = null) {
    if (!this.views[viewId]) return;

    this.activeView = viewId;
    window.location.hash = `#/${viewId}`;

    // Update active nav item
    document.querySelectorAll('.nav-item').forEach(item => {
      if (item.getAttribute('data-target') === viewId) {
        item.classList.add('active');
      } else {
        item.classList.remove('active');
      }
    });

    // Update breadcrumb
    const pageTitles = {
      overview: "Overview",
      camera: "Camera & Capture",
      vision: "Vision System",
      state: "Cube State",
      validation: "Validation",
      simulator: "Cube Simulator",
      solver: "Solver Lab",
      tests: "Verification & Tests",
      benchmark: "Benchmark Lab",
      aiml: "AI/ML Research",
      visualization: "Visualization & Tutor",
      architecture: "System Architecture",
      settings: "Settings"
    };

    const breadcrumbCurrent = document.getElementById('topbar-breadcrumb-current');
    if (breadcrumbCurrent) {
      breadcrumbCurrent.innerText = pageTitles[viewId] || viewId;
    }

    // Hide all view containers, mount new view
    const content = document.getElementById('content');
    const viewObj = this.views[viewId];

    content.innerHTML = `<div class="view-container active" id="view-${viewId}">${viewObj.render()}</div>`;

    // Initialize view controller
    if (typeof viewObj.init === 'function') {
      try {
        await viewObj.init(params);
      } catch (err) {
        console.error(`Error initializing view ${viewId}:`, err);
      }
    }
  },

  async fetchAPI(endpoint, method = 'GET', body = null) {
    const url = endpoint.startsWith('/api') ? endpoint : `/api${endpoint}`;
    const opts = {
      method,
      headers: {
        'Content-Type': 'application/json'
      }
    };

    if (body) {
      opts.body = JSON.stringify(body);
    }

    try {
      const res = await fetch(url, opts);
      if (!res.ok) {
        let errMsg = `HTTP ${res.status}`;
        try {
          const errData = await res.json();
          if (errData && errData.detail) errMsg = errData.detail;
        } catch {}
        throw new Error(errMsg);
      }
      return await res.json();
    } catch (err) {
      console.error(`API Error [${method} ${url}]:`, err);
      throw err;
    }
  },

  showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icon = type === 'success' ? '✓' : (type === 'error' ? '✗' : 'ℹ');
    toast.innerHTML = `<strong>${icon}</strong> <span>${message}</span>`;

    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      toast.style.transition = 'all 0.2s ease';
      setTimeout(() => toast.remove(), 200);
    }, 3500);
  },

  setupThemeToggle() {
    const btn = document.getElementById('btn-theme-toggle');
    if (!btn) return;

    const isLight = localStorage.getItem('cubemind_theme') === 'light';
    if (isLight) {
      document.body.classList.add('light-theme');
      btn.innerText = '🌙';
    } else {
      btn.innerText = '☀️';
    }

    btn.addEventListener('click', () => {
      document.body.classList.toggle('light-theme');
      const light = document.body.classList.contains('light-theme');
      localStorage.setItem('cubemind_theme', light ? 'light' : 'dark');
      btn.innerText = light ? '🌙' : '☀️';
    });
  },

  setupRefreshButton() {
    const btn = document.getElementById('btn-refresh');
    if (!btn) return;

    btn.addEventListener('click', () => {
      this.showToast('Refreshing view data...', 'info');
      this.navigateTo(this.activeView);
    });
  }
};

window.App = App;

document.addEventListener('DOMContentLoaded', () => {
  App.init();
});
