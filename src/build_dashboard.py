"""
Interactive HTML Dashboard Builder
Embeds `dashboard/dashboard_data.json` into a single-file, contemporary,
interactive scouting & analytics dashboard (`dashboard/index.html`) plus
a root `index.html` redirect for instant GitHub Pages deployment.
"""

import json
from pathlib import Path

DASHBOARD_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Football Player Performance Analytics — Top 5 Leagues (2025–2026)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #070b14;
      --bg-elev: #0e1526;
      --bg-card: rgba(17, 25, 43, 0.86);
      --bg-hover: rgba(30, 41, 68, 0.72);
      --border: rgba(148, 163, 184, 0.14);
      --border-strong: rgba(148, 163, 184, 0.28);
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --accent: #38bdf8;
      --accent-soft: rgba(56, 189, 248, 0.14);
      --emerald: #10b981;
      --emerald-soft: rgba(16, 185, 129, 0.15);
      --rose: #f43f5e;
      --rose-soft: rgba(244, 63, 94, 0.15);
      --indigo: #818cf8;
      --indigo-soft: rgba(129, 140, 248, 0.15);
      --amber: #f59e0b;
      --amber-soft: rgba(245, 158, 11, 0.15);
      --shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
      --radius: 16px;
    }
    [data-theme="light"] {
      --bg: #f8fafc;
      --bg-elev: #ffffff;
      --bg-card: rgba(255, 255, 255, 0.94);
      --bg-hover: #f1f5f9;
      --border: rgba(15, 23, 42, 0.10);
      --border-strong: rgba(15, 23, 42, 0.20);
      --text: #0f172a;
      --text-muted: #475569;
      --text-dim: #64748b;
      --accent: #0284c7;
      --accent-soft: rgba(2, 132, 199, 0.10);
      --shadow: 0 12px 32px rgba(15, 23, 42, 0.08);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      background:
        radial-gradient(1200px 600px at 10% -10%, rgba(56, 189, 248, 0.12), transparent 60%),
        radial-gradient(900px 500px at 90% -10%, rgba(129, 140, 248, 0.11), transparent 55%),
        var(--bg);
      color: var(--text);
      line-height: 1.5;
      min-height: 100vh;
      -webkit-font-smoothing: antialiased;
    }

    .mono { font-family: 'JetBrains Mono', monospace; }

    /* Top Header */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 40;
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      background: rgba(7, 11, 20, 0.78);
      border-bottom: 1px solid var(--border);
    }
    [data-theme="light"] .topbar { background: rgba(248, 250, 252, 0.85); }

    .topbar-inner {
      max-width: 1440px;
      margin: 0 auto;
      padding: 14px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .brand-badge {
      width: 38px;
      height: 38px;
      border-radius: 11px;
      background: linear-gradient(135deg, #0ea5e9, #6366f1);
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 15px;
      color: #fff;
      box-shadow: 0 8px 20px rgba(14, 165, 233, 0.35);
    }
    .brand h1 { font-size: 16px; font-weight: 700; letter-spacing: -0.02em; }
    .brand p { font-size: 12px; color: var(--text-muted); }

    .nav-pills {
      display: flex;
      gap: 6px;
      background: var(--bg-elev);
      border: 1px solid var(--border);
      padding: 4px;
      border-radius: 12px;
      flex-wrap: wrap;
    }
    .nav-btn {
      border: none;
      background: transparent;
      color: var(--text-muted);
      font-family: inherit;
      font-size: 13px;
      font-weight: 600;
      padding: 8px 14px;
      border-radius: 9px;
      cursor: pointer;
      transition: all 0.18s ease;
    }
    .nav-btn:hover { color: var(--text); background: var(--bg-hover); }
    .nav-btn.active {
      background: linear-gradient(135deg, #0ea5e9, #6366f1);
      color: #fff;
      box-shadow: 0 4px 14px rgba(14, 165, 233, 0.32);
    }

    .topbar-actions {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .chip {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 11px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      background: var(--bg-elev);
      border: 1px solid var(--border);
      color: var(--text-muted);
    }
    .chip-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--emerald);
      box-shadow: 0 0 8px var(--emerald);
    }
    .icon-btn {
      border: 1px solid var(--border);
      background: var(--bg-elev);
      color: var(--text);
      padding: 8px 12px;
      border-radius: 10px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: border-color 0.18s;
    }
    .icon-btn:hover { border-color: var(--border-strong); }

    /* Container */
    .container {
      max-width: 1440px;
      margin: 0 auto;
      padding: 24px;
    }

    .tab-panel { display: none; animation: fadeIn 0.25s ease; }
    .tab-panel.active { display: block; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }

    /* Grid helpers */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 16px;
      margin-bottom: 20px;
    }
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
      margin-bottom: 20px;
    }
    .grid-3 {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 18px;
      margin-bottom: 20px;
    }
    .grid-explorer {
      display: grid;
      grid-template-columns: 1.65fr 1fr;
      gap: 18px;
      margin-bottom: 20px;
    }
    @media (max-width: 1120px) {
      .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .grid-2, .grid-3, .grid-explorer { grid-template-columns: 1fr; }
    }
    @media (max-width: 640px) {
      .kpi-grid { grid-template-columns: 1fr; }
      .container { padding: 14px; }
    }

    /* Cards */
    .card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow);
      position: relative;
      overflow: hidden;
    }
    .kpi-card {
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .kpi-label {
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
    }
    .kpi-val {
      font-size: 29px;
      font-weight: 800;
      letter-spacing: -0.03em;
    }
    .kpi-sub {
      font-size: 12.5px;
      color: var(--text-muted);
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 600;
    }
    .badge-emerald { background: var(--emerald-soft); color: var(--emerald); }
    .badge-rose { background: var(--rose-soft); color: var(--rose); }
    .badge-indigo { background: var(--indigo-soft); color: var(--indigo); }
    .badge-amber { background: var(--amber-soft); color: var(--amber); }
    .badge-sky { background: var(--accent-soft); color: var(--accent); }

    .card-header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
      flex-wrap: wrap;
    }
    .card-title { font-size: 15.5px; font-weight: 700; letter-spacing: -0.01em; }
    .card-subtitle { font-size: 12.5px; color: var(--text-muted); margin-top: 2px; }

    .chart-wrap { position: relative; height: 310px; width: 100%; }
    .chart-wrap-lg { position: relative; height: 430px; width: 100%; }
    .chart-wrap-sm { position: relative; height: 240px; width: 100%; }

    /* Insight callout */
    .insight-box {
      margin-top: 14px;
      padding: 12px 14px;
      border-radius: 12px;
      background: var(--accent-soft);
      border: 1px solid rgba(56, 189, 248, 0.25);
      font-size: 12.8px;
      color: var(--text);
    }
    .insight-box strong { color: var(--accent); }

    /* Funnel Steps */
    .funnel-list { display: flex; flex-direction: column; gap: 10px; margin-top: 6px; }
    .funnel-step {
      display: grid;
      grid-template-columns: 155px 1fr 78px;
      align-items: center;
      gap: 12px;
      font-size: 12.5px;
    }
    .funnel-bar-bg {
      height: 12px;
      border-radius: 999px;
      background: var(--bg-hover);
      overflow: hidden;
    }
    .funnel-bar-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, #0ea5e9, #818cf8);
    }
    .funnel-num { text-align: right; font-weight: 700; }

    /* Filters bar */
    .filters-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 16px;
      padding: 14px 16px;
      border-radius: 14px;
      background: var(--bg-card);
      border: 1px solid var(--border);
    }
    .filter-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
      min-width: 140px;
    }
    .filter-group label {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }
    select, input[type="text"], input[type="search"] {
      background: var(--bg-elev);
      border: 1px solid var(--border-strong);
      color: var(--text);
      padding: 8px 11px;
      border-radius: 9px;
      font-family: inherit;
      font-size: 13px;
      outline: none;
    }
    select:focus, input:focus { border-color: var(--accent); }
    input[type="range"] {
      accent-color: #0ea5e9;
      cursor: pointer;
    }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }
    th {
      text-align: left;
      padding: 11px 13px;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
      background: var(--bg-elev);
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
      cursor: pointer;
    }
    td {
      padding: 10px 13px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    tbody tr { transition: background 0.14s; cursor: pointer; }
    tbody tr:hover { background: var(--bg-hover); }

    /* Player Dossier */
    .dossier-empty {
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 30px;
      color: var(--text-muted);
      gap: 10px;
    }
    .dossier-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 14px;
    }
    .dossier-name { font-size: 20px; font-weight: 800; letter-spacing: -0.02em; }
    .dossier-meta { font-size: 12.5px; color: var(--text-muted); margin-top: 2px; }
    .dossier-metrics {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin-bottom: 14px;
    }
    .mini-stat {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 10px 12px;
    }
    .mini-stat-label { font-size: 11px; color: var(--text-muted); font-weight: 600; }
    .mini-stat-val { font-size: 17px; font-weight: 700; margin-top: 2px; }

    /* Simulator */
    .sim-sliders {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    @media (max-width: 700px) { .sim-sliders { grid-template-columns: 1fr; } }
    .slider-card {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
    }
    .slider-head {
      display: flex;
      justify-content: space-between;
      font-size: 12.5px;
      font-weight: 600;
      margin-bottom: 6px;
    }
    .slider-card input[type="range"] { width: 100%; }

    .sim-output-hero {
      text-align: center;
      padding: 24px 18px;
      border-radius: 16px;
      background: linear-gradient(135deg, rgba(14, 165, 233, 0.16), rgba(99, 102, 241, 0.16));
      border: 1px solid rgba(56, 189, 248, 0.30);
      margin-bottom: 16px;
    }
    .sim-big-num { font-size: 46px; font-weight: 800; letter-spacing: -0.04em; color: var(--accent); }

    .preset-bar { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
    .preset-btn {
      border: 1px solid var(--border-strong);
      background: var(--bg-elev);
      color: var(--text);
      padding: 7px 12px;
      border-radius: 999px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s;
    }
    .preset-btn:hover, .preset-btn.active {
      background: var(--accent-soft);
      border-color: var(--accent);
      color: var(--accent);
    }

    .footer {
      max-width: 1440px;
      margin: 12px auto 36px;
      padding: 18px 24px 0;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 12.5px;
      color: var(--text-muted);
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <div class="brand-badge">FA</div>
        <div>
          <h1>Football Performance Analytics</h1>
          <p>Europe's Top 5 Leagues (2025–2026) · RUAS CSE431A</p>
        </div>
      </div>

      <nav class="nav-pills" role="tablist">
        <button class="nav-btn active" data-tab="overview">Executive Overview</button>
        <button class="nav-btn" data-tab="explorer">Scouting Explorer</button>
        <button class="nav-btn" data-tab="audit">Model Audit & Sensitivity</button>
        <button class="nav-btn" data-tab="simulator">What-If Simulator</button>
        <button class="nav-btn" data-tab="shortlist">Player Shortlists</button>
      </nav>

      <div class="topbar-actions">
        <span class="chip"><span class="chip-dot"></span><span class="mono" id="chip-n">2,349</span>&nbsp;Outfield Players</span>
        <button class="icon-btn" id="theme-toggle" title="Toggle light/dark mode">Light Mode</button>
      </div>
    </div>
  </header>

  <main class="container">
    <!-- TAB 1: EXECUTIVE OVERVIEW -->
    <section id="tab-overview" class="tab-panel active">
      <div class="kpi-grid">
        <div class="card kpi-card">
          <div class="kpi-label">Clean Outfield Sample</div>
          <div class="kpi-val mono" id="kpi-clean">2,349</div>
          <div class="kpi-sub">
            <span class="badge badge-sky">600 FW · 882 MF · 867 DF</span>
            <span>from 2,853 raw</span>
          </div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">Ridge Accuracy (5-Fold CV R²)</div>
          <div class="kpi-val mono" id="kpi-r2">0.871</div>
          <div class="kpi-sub">
            <span class="badge badge-emerald" id="kpi-r2-test">Test R² 0.856</span>
            <span id="kpi-r2-std">± 0.017 across 5 folds</span>
          </div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">Prediction Error (Test RMSE)</div>
          <div class="kpi-val mono" id="kpi-rmse">0.097</div>
          <div class="kpi-sub">
            <span class="badge badge-emerald" id="kpi-rmse-cut">-62.1% vs Baseline</span>
            <span id="kpi-mae">MAE 0.078 G+A/90</span>
          </div>
        </div>
        <div class="card kpi-card">
          <div class="kpi-label">Chance Quality Weight (xG + xAG)</div>
          <div class="kpi-val mono" id="kpi-xg-share">67.8%</div>
          <div class="kpi-sub">
            <span class="badge badge-rose">Dominant Signal</span>
            <span>4 K-Means tactical roles</span>
          </div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Standardized Ridge Regression Feature Drivers</div>
              <div class="card-subtitle">Relative predictive weight (%) of each Z-scored metric on G+A/90 (α = 15)</div>
            </div>
            <span class="badge badge-indigo">L2 Regularized</span>
          </div>
          <div class="chart-wrap"><canvas id="chart-drivers"></canvas></div>
          <div class="insight-box">
            <strong>Key Takeaway:</strong> Expected Goals (<strong>xG/90</strong>) and Expected Assists (<strong>xAG/90</strong>) explain over two-thirds of repeatable attacking output, while <strong>Age</strong> shows a mild negative slope reflecting post-peak attacking decline.
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Positional Output Profile (FW vs. MF vs. DF)</div>
              <div class="card-subtitle">Average per-90 attacking, progression, and defensive rates across 2,349 players</div>
            </div>
            <span class="badge badge-sky">Stratified Cohort</span>
          </div>
          <div class="chart-wrap"><canvas id="chart-positional"></canvas></div>
          <div class="insight-box">
            <strong>Why overall G+A/90 is right-skewed:</strong> Forwards average ~3.5× the attacking rate of Defenders, while Midfielders lead ball progression (PrgP/90) and Defenders lead pass accuracy (Cmp%).
          </div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Data Preparation & Cleaning Funnel</div>
              <div class="card-subtitle">Five-stage Python pipeline converting raw FBref Top-5 CSV into leak-free matrix</div>
            </div>
            <span class="badge badge-emerald">0 Nulls Remaining</span>
          </div>
          <div class="funnel-list" id="funnel-container"></div>
          <div class="insight-box">
            <strong>Outlier Governance:</strong> 257 low-minute substitutes (&lt;450 mins) were dropped as small-sample noise, whereas elite high-minute scorers above the IQR fence and |Z| &gt; 3 cutoff were <strong>retained</strong> as genuine world-class talent.
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">K-Means Tactical Archetypes (k = 4)</div>
              <div class="card-subtitle">Unsupervised role segmentation across 6 standardized match-event features</div>
            </div>
            <span class="badge badge-amber" id="badge-sil">Silhouette 0.17</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Archetype</th>
                  <th>Players</th>
                  <th>G+A/90</th>
                  <th>xG/90</th>
                  <th>PrgP/90</th>
                  <th>Cmp%</th>
                </tr>
              </thead>
              <tbody id="archetype-tbody"></tbody>
            </table>
          </div>
          <div class="insight-box">
            <strong>Scouting Value:</strong> Replaces coarse DF/MF/FW labels with functional profiles—separating high-volume <strong>Progressive Playmakers</strong> from box-threat <strong>Primary Attackers</strong> and ball-winning <strong>Defensive Anchors</strong>.
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 2: SCOUTING EXPLORER -->
    <section id="tab-explorer" class="tab-panel">
      <div class="filters-bar">
        <div class="filter-group">
          <label>Chart View</label>
          <select id="exp-view">
            <option value="fit">Actual vs. Predicted G+A/90</option>
            <option value="residual">Residual Diagnostics (Value Finder)</option>
            <option value="kmeans">K-Means Tactical Map (PrgP vs xG+xAG)</option>
          </select>
        </div>
        <div class="filter-group">
          <label>League</label>
          <select id="exp-league">
            <option value="ALL">All Top 5 Leagues</option>
            <option value="Premier League">Premier League</option>
            <option value="La Liga">La Liga</option>
            <option value="Bundesliga">Bundesliga</option>
            <option value="Serie A">Serie A</option>
            <option value="Ligue 1">Ligue 1</option>
          </select>
        </div>
        <div class="filter-group">
          <label>Position</label>
          <select id="exp-pos">
            <option value="ALL">All Outfield</option>
            <option value="FW">Forwards (FW)</option>
            <option value="MF">Midfielders (MF)</option>
            <option value="DF">Defenders (DF)</option>
          </select>
        </div>
        <div class="filter-group">
          <label>Archetype</label>
          <select id="exp-arch">
            <option value="ALL">All Archetypes</option>
            <option value="Primary Attackers">Primary Attackers</option>
            <option value="Progressive Playmakers">Progressive Playmakers</option>
            <option value="Balanced Two-Way">Balanced Two-Way</option>
            <option value="Defensive Anchors">Defensive Anchors</option>
          </select>
        </div>
        <div class="filter-group">
          <label>Min Minutes: <span class="mono" id="exp-min-val">450</span></label>
          <input type="range" id="exp-min" min="450" max="2700" step="90" value="450" />
        </div>
        <div class="filter-group" style="flex: 1; min-width: 190px;">
          <label>Quick Player Search</label>
          <input type="search" id="exp-search" placeholder="Search player or club..." />
        </div>
      </div>

      <div class="grid-explorer">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title" id="exp-chart-title">Actual vs. Predicted G+A/90</div>
              <div class="card-subtitle" id="exp-chart-sub">Click any player dot to inspect their full scouting dossier and radar profile</div>
            </div>
            <span class="badge badge-sky mono" id="exp-count-badge">2,349 shown</span>
          </div>
          <div class="chart-wrap-lg"><canvas id="chart-explorer"></canvas></div>
        </div>

        <div class="card" id="dossier-card">
          <div class="dossier-empty" id="dossier-empty">
            <div style="font-size: 30px;">🎯</div>
            <div style="font-weight: 700; color: var(--text);">Select a Player to Inspect</div>
            <p style="font-size: 13px; max-width: 280px;">Click any point on the scatter plot or pick a player from the Shortlists tab to view their Ridge forecast, residual value flag, and positional radar comparison.</p>
          </div>
          <div id="dossier-content" style="display: none;">
            <div class="dossier-header">
              <div>
                <div class="dossier-name" id="dos-name">—</div>
                <div class="dossier-meta" id="dos-meta">—</div>
              </div>
              <span class="badge badge-sky" id="dos-arch">—</span>
            </div>
            <div class="dossier-metrics">
              <div class="mini-stat">
                <div class="mini-stat-label">Actual G+A/90</div>
                <div class="mini-stat-val mono" id="dos-ga">—</div>
              </div>
              <div class="mini-stat">
                <div class="mini-stat-label">Predicted G+A/90</div>
                <div class="mini-stat-val mono" id="dos-pred" style="color: var(--accent);">—</div>
              </div>
              <div class="mini-stat">
                <div class="mini-stat-label">Residual</div>
                <div class="mini-stat-val mono" id="dos-res">—</div>
              </div>
            </div>
            <div id="dos-verdict" class="insight-box" style="margin-top: 0; margin-bottom: 14px;"></div>
            <div class="chart-wrap-sm"><canvas id="chart-radar"></canvas></div>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 3: MODEL AUDIT & SENSITIVITY -->
    <section id="tab-audit" class="tab-panel">
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">5-Fold Stratified Cross-Validation Stability</div>
              <div class="card-subtitle">Each fold trains on 80% of players and tests on the unseen 20% with fold-only scaling</div>
            </div>
            <span class="badge badge-emerald mono" id="audit-cv-badge">CV R² 0.871</span>
          </div>
          <div class="chart-wrap"><canvas id="chart-cv"></canvas></div>
          <div class="insight-box">
            <strong>Zero Overfitting Proof:</strong> Tight consistency across all 5 folds proves model performance isn't driven by a single lucky train/test split.
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Model Benchmark & Feature Ablation</div>
              <div class="card-subtitle">5-Fold CV R² comparing Mean Baseline, No xG/xAG ablation, OLS, and Ridge (α = 15)</div>
            </div>
            <span class="badge badge-rose">Ablation Audit</span>
          </div>
          <div class="chart-wrap"><canvas id="chart-ablation"></canvas></div>
          <div class="insight-box">
            <strong>Why xG & xAG are indispensable:</strong> Dropping chance-quality metrics causes a sharp ~10–13 point collapse in CV R², proving shot/pass quality cannot be replaced by volume stats alone.
          </div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Sensitivity Stress-Test Matrix</div>
              <div class="card-subtitle">Testing whether model accuracy holds when assumptions change</div>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Stress-Test Scenario</th>
                  <th>Sample (N)</th>
                  <th>5-Fold CV R²</th>
                  <th>CV RMSE</th>
                </tr>
              </thead>
              <tbody id="sensitivity-tbody"></tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Ridge Regularization Sweep (α = 0 to 100)</div>
              <div class="card-subtitle">L2 penalty stability across two orders of magnitude</div>
            </div>
            <span class="badge badge-indigo">Hyperparameter Robustness</span>
          </div>
          <div class="chart-wrap"><canvas id="chart-alpha"></canvas></div>
          <div class="insight-box">
            <strong>Flat Performance Curve:</strong> CV R² stays rock-solid across α ∈ [0, 100], confirming the model is completely insensitive to aggressive hyperparameter tuning.
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 4: LIVE WHAT-IF SIMULATOR -->
    <section id="tab-simulator" class="tab-panel">
      <div class="grid-explorer">
        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Interactive Ridge Regression Scouting Simulator</div>
              <div class="card-subtitle">Adjust a player's per-90 event metrics to forecast repeatable G+A/90 in real time</div>
            </div>
            <div style="display:flex; gap:8px;">
              <button class="preset-btn" onclick="applySimPreset('striker')">Elite Striker</button>
              <button class="preset-btn" onclick="applySimPreset('playmaker')">Playmaker</button>
              <button class="preset-btn" onclick="applySimPreset('fullback')">Attacking DF</button>
            </div>
          </div>

          <div class="filters-bar" style="margin-bottom: 14px; padding: 10px 14px;">
            <div class="filter-group" style="min-width: 180px;">
              <label>Primary Position</label>
              <select id="sim-pos" oninput="updateSimulator()">
                <option value="FW">Forward (FW)</option>
                <option value="MF">Midfielder (MF)</option>
                <option value="DF">Defender (DF)</option>
              </select>
            </div>
            <div class="filter-group" style="flex:1;">
              <label>Player Age: <span class="mono" id="val-age">24</span> yrs</label>
              <input type="range" id="sim-age" min="17" max="38" step="1" value="24" oninput="updateSimulator()" />
            </div>
          </div>

          <div class="sim-sliders">
            <div class="slider-card">
              <div class="slider-head"><span>Expected Goals (xG/90)</span><span class="mono" id="val-xg">0.48</span></div>
              <input type="range" id="sim-xg" min="0.00" max="1.05" step="0.01" value="0.48" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Expected Assists (xAG/90)</span><span class="mono" id="val-xag">0.24</span></div>
              <input type="range" id="sim-xag" min="0.00" max="0.65" step="0.01" value="0.24" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Shots on Target / 90</span><span class="mono" id="val-sot">1.55</span></div>
              <input type="range" id="sim-sot" min="0.00" max="3.00" step="0.05" value="1.55" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Progressive Carries / 90</span><span class="mono" id="val-prgc">3.40</span></div>
              <input type="range" id="sim-prgc" min="0.00" max="8.00" step="0.10" value="3.40" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Progressive Passes / 90</span><span class="mono" id="val-prgp">3.60</span></div>
              <input type="range" id="sim-prgp" min="0.00" max="12.00" step="0.10" value="3.60" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Key Passes / 90</span><span class="mono" id="val-kp">1.65</span></div>
              <input type="range" id="sim-kp" min="0.00" max="4.50" step="0.05" value="1.65" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Tackles + Interceptions / 90</span><span class="mono" id="val-def">1.20</span></div>
              <input type="range" id="sim-def" min="0.00" max="7.50" step="0.10" value="1.20" oninput="updateSimulator()" />
            </div>
            <div class="slider-card">
              <div class="slider-head"><span>Pass Completion %</span><span class="mono" id="val-cmp">78.5%</span></div>
              <input type="range" id="sim-cmp" min="55.0" max="96.0" step="0.5" value="78.5" oninput="updateSimulator()" />
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Live Model Forecast</div>
              <div class="card-subtitle">Computed via trained Ridge coefficients (α = 15)</div>
            </div>
            <span class="badge badge-emerald" id="sim-tier">Elite Tier</span>
          </div>

          <div class="sim-output-hero">
            <div style="font-size: 12px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); font-weight: 700;">Predicted Repeatable Output</div>
            <div class="sim-big-num mono" id="sim-pred-ga">0.84</div>
            <div style="font-size: 13px; color: var(--text-muted);">Goals + Assists per 90 Minutes</div>
          </div>

          <div class="dossier-metrics">
            <div class="mini-stat">
              <div class="mini-stat-label">30-Match Projection</div>
              <div class="mini-stat-val mono" id="sim-30m">25.2 G+A</div>
            </div>
            <div class="mini-stat">
              <div class="mini-stat-label">League Percentile</div>
              <div class="mini-stat-val mono" id="sim-pct">94th</div>
            </div>
            <div class="mini-stat">
              <div class="mini-stat-label">Outlier Status</div>
              <div class="mini-stat-val" id="sim-outlier" style="font-size: 14px;">Normal</div>
            </div>
          </div>

          <div class="insight-box" id="sim-explain"></div>
        </div>
      </div>
    </section>

    <!-- TAB 5: PLAYER SHORTLISTS -->
    <section id="tab-shortlist" class="tab-panel">
      <div class="card">
        <div class="card-header">
          <div>
            <div class="card-title">Actionable Recruitment Shortlists (2,349 Outfield Players)</div>
            <div class="card-subtitle">Filter by recruitment strategy, click any column to sort, or click a player row to open their Scouting Dossier</div>
          </div>
          <button class="icon-btn" id="export-csv-btn">Export Current View (CSV)</button>
        </div>

        <div class="preset-bar">
          <button class="preset-btn active" data-preset="undervalued">Undervalued High-xG Targets</button>
          <button class="preset-btn" data-preset="overperformers">Clinical Overperformers</button>
          <button class="preset-btn" data-preset="iqr">IQR Elite Outliers</button>
          <button class="preset-btn" data-preset="playmakers">Top Progressive Playmakers</button>
          <button class="preset-btn" data-preset="all">All Players</button>
          <input type="search" id="tbl-search" placeholder="Filter by name, squad, league..." style="margin-left: auto; min-width: 230px;" />
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th data-sort="n">Player</th>
                <th data-sort="s">Squad</th>
                <th data-sort="l">League</th>
                <th data-sort="p">Pos</th>
                <th data-sort="age">Age</th>
                <th data-sort="min">Mins</th>
                <th data-sort="ga">Actual G+A/90</th>
                <th data-sort="pred">Pred G+A/90</th>
                <th data-sort="res">Residual</th>
                <th data-sort="xg">xG/90</th>
                <th data-sort="xag">xAG/90</th>
                <th data-sort="arch">Archetype</th>
              </tr>
            </thead>
            <tbody id="shortlist-tbody"></tbody>
          </table>
        </div>
        <div style="margin-top: 12px; font-size: 12.5px; color: var(--text-muted);" id="tbl-status">Showing top 50 matching players</div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <div><strong>RUAS · CSE431A Data Analytics</strong> — Team: Mohammed Zeeshan K S, Athul Krishna, Amogha B R, Harshith, Harry</div>
    <div>Course Leader: Mrs. Shaista Tarannum · Dataset Schema: FBref / Kaggle Top 5 Leagues (2025–2026)</div>
  </footer>

  <script id="embedded-data" type="application/json">__DASHBOARD_JSON__</script>
  <script>
    const DATA = JSON.parse(document.getElementById('embedded-data').textContent);
    const PLAYERS = DATA.players;
    const CHARTS = {};
    let currentPreset = 'undervalued';
    let sortKey = 'res';
    let sortAsc = true;
    let currentTableRows = [];

    const ARCH_COLORS = {
      'Primary Attackers': '#f43f5e',
      'Progressive Playmakers': '#38bdf8',
      'Balanced Two-Way': '#f59e0b',
      'Defensive Anchors': '#10b981',
    };
    const POS_COLORS = {
      'FW': '#f43f5e',
      'MF': '#818cf8',
      'DF': '#10b981',
    };

    function chartColors() {
      const dark = document.documentElement.getAttribute('data-theme') === 'dark';
      return {
        text: dark ? '#cbd5e1' : '#334155',
        grid: dark ? 'rgba(148,163,184,0.12)' : 'rgba(15,23,42,0.09)',
      };
    }

    // Tab navigation
    document.querySelectorAll('.nav-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
        btn.classList.add('active');
        document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
      });
    });

    // Theme toggle
    document.getElementById('theme-toggle').addEventListener('click', () => {
      const root = document.documentElement;
      const isDark = root.getAttribute('data-theme') === 'dark';
      root.setAttribute('data-theme', isDark ? 'light' : 'dark');
      document.getElementById('theme-toggle').textContent = isDark ? 'Dark Mode' : 'Light Mode';
      renderAllCharts();
    });

    // Populate KPIs & Tables
    function populateStatic() {
      const c = DATA.cleaning;
      const r = DATA.benchmarks.ridge;
      document.getElementById('chip-n').textContent = c.clean_players.toLocaleString();
      document.getElementById('kpi-clean').textContent = c.clean_players.toLocaleString();
      document.getElementById('kpi-r2').textContent = r.cv_r2.toFixed(3);
      document.getElementById('kpi-r2-test').textContent = `Test R² ${r.test.r2.toFixed(3)}`;
      document.getElementById('kpi-r2-std').textContent = `± ${r.cv_std.toFixed(3)} across 5 folds`;
      document.getElementById('kpi-rmse').textContent = r.test.rmse.toFixed(3);
      document.getElementById('kpi-rmse-cut').textContent = `-${r.rmse_reduction_pct}% vs Baseline`;
      document.getElementById('kpi-mae').textContent = `MAE ${r.test.mae.toFixed(3)} G+A/90`;

      const xgW = DATA.feature_weights.find(f => f.feature === 'xG/90')?.weight_pct || 0;
      const xagW = DATA.feature_weights.find(f => f.feature === 'xAG/90')?.weight_pct || 0;
      document.getElementById('kpi-xg-share').textContent = `${(xgW + xagW).toFixed(1)}%`;
      document.getElementById('badge-sil').textContent = `Silhouette ${DATA.clustering.silhouette.toFixed(2)}`;
      document.getElementById('audit-cv-badge').textContent = `CV R² ${r.cv_r2.toFixed(3)} ± ${r.cv_std.toFixed(3)}`;

      // Funnel
      const funnelSteps = [
        { label: '1. Raw Ingestion', n: c.raw_rows, pct: 100 },
        { label: '2. Deduplication (-14)', n: c.unique_players, pct: (c.unique_players / c.raw_rows) * 100 },
        { label: '3. Imputation (84 nulls)', n: c.unique_players, pct: (c.unique_players / c.raw_rows) * 100 },
        { label: '4. Exclude GKs (-233)', n: c.unique_players - c.goalkeepers_excluded, pct: ((c.unique_players - c.goalkeepers_excluded) / c.raw_rows) * 100 },
        { label: '5. Min ≥ 450 (-257)', n: c.clean_players, pct: (c.clean_players / c.raw_rows) * 100 },
      ];
      document.getElementById('funnel-container').innerHTML = funnelSteps.map(s => `
        <div class="funnel-step">
          <span style="color: var(--text-muted); font-weight: 600;">${s.label}</span>
          <div class="funnel-bar-bg"><div class="funnel-bar-fill" style="width:${s.pct.toFixed(1)}%"></div></div>
          <span class="funnel-num mono">${s.n.toLocaleString()}</span>
        </div>
      `).join('');

      // Archetype table
      document.getElementById('archetype-tbody').innerHTML = DATA.clustering.archetypes.map(a => `
        <tr>
          <td><span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${ARCH_COLORS[a.archetype]};margin-right:8px;"></span><strong>${a.archetype}</strong></td>
          <td class="mono">${a.count.toLocaleString()}</td>
          <td class="mono">${a.mean_ga90.toFixed(3)}</td>
          <td class="mono">${a.mean_xg90.toFixed(3)}</td>
          <td class="mono">${a.mean_prgp90.toFixed(2)}</td>
          <td class="mono">${a.mean_cmp_pct.toFixed(1)}%</td>
        </tr>
      `).join('');

      // Sensitivity table
      document.getElementById('sensitivity-tbody').innerHTML = DATA.sensitivity.map(s => `
        <tr>
          <td><strong>${s.scenario}</strong></td>
          <td class="mono">${s.n.toLocaleString()}</td>
          <td class="mono" style="color:${s.cv_r2 < 0.8 ? 'var(--rose)' : 'var(--emerald)'}; font-weight:700;">${s.cv_r2.toFixed(3)}</td>
          <td class="mono">${s.cv_rmse.toFixed(3)}</td>
        </tr>
      `).join('');
    }

    function destroyChart(id) {
      if (CHARTS[id]) { CHARTS[id].destroy(); delete CHARTS[id]; }
    }

    function renderOverviewCharts() {
      const cc = chartColors();

      // Feature Drivers
      destroyChart('drivers');
      const top6 = DATA.feature_weights.slice(0, 6);
      CHARTS.drivers = new Chart(document.getElementById('chart-drivers'), {
        type: 'bar',
        data: {
          labels: top6.map(d => d.feature),
          datasets: [{
            label: 'Relative Weight (%)',
            data: top6.map(d => d.weight_pct),
            backgroundColor: ['#f43f5e', '#38bdf8', '#10b981', '#818cf8', '#f59e0b', '#64748b'],
            borderRadius: 7,
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                label: ctx => {
                  const item = top6[ctx.dataIndex];
                  return ` ${item.weight_pct}% weight (β = ${item.beta >= 0 ? '+' : ''}${item.beta})`;
                }
              }
            }
          },
          scales: {
            x: { grid: { color: cc.grid }, ticks: { color: cc.text, callback: v => v + '%' } },
            y: { grid: { display: false }, ticks: { color: cc.text, font: { weight: '600' } } }
          }
        }
      });

      // Positional Grouped Bar
      destroyChart('positional');
      const pos = DATA.descriptive.positional;
      CHARTS.positional = new Chart(document.getElementById('chart-positional'), {
        type: 'bar',
        data: {
          labels: ['G+A / 90', 'xG / 90', 'xAG / 90', 'PrgP / 90 (÷10)', 'Tkl+Int / 90 (÷10)'],
          datasets: [
            { label: 'Forwards (FW)', data: [pos.FW.ga90, pos.FW.xg90, pos.FW.xag90, pos.FW.prgp90 / 10, pos.FW.tkl_int90 / 10], backgroundColor: '#f43f5e', borderRadius: 6 },
            { label: 'Midfielders (MF)', data: [pos.MF.ga90, pos.MF.xg90, pos.MF.xag90, pos.MF.prgp90 / 10, pos.MF.tkl_int90 / 10], backgroundColor: '#818cf8', borderRadius: 6 },
            { label: 'Defenders (DF)', data: [pos.DF.ga90, pos.DF.xg90, pos.DF.xag90, pos.DF.prgp90 / 10, pos.DF.tkl_int90 / 10], backgroundColor: '#10b981', borderRadius: 6 },
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { labels: { color: cc.text } } },
          scales: {
            x: { grid: { display: false }, ticks: { color: cc.text } },
            y: { grid: { color: cc.grid }, ticks: { color: cc.text } }
          }
        }
      });
    }

    function renderAuditCharts() {
      const cc = chartColors();
      const r = DATA.benchmarks.ridge;

      // 5-Fold CV
      destroyChart('cv');
      CHARTS.cv = new Chart(document.getElementById('chart-cv'), {
        type: 'bar',
        data: {
          labels: ['Fold 1', 'Fold 2', 'Fold 3', 'Fold 4', 'Fold 5'],
          datasets: [{
            label: 'Fold R²',
            data: r.fold_r2,
            backgroundColor: '#38bdf8',
            borderRadius: 8,
            maxBarThickness: 54,
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { min: 0.75, max: 0.95, grid: { color: cc.grid }, ticks: { color: cc.text } },
            x: { grid: { display: false }, ticks: { color: cc.text } }
          }
        }
      });

      // Ablation Benchmark
      destroyChart('ablation');
      const noXg = DATA.sensitivity.find(s => s.scenario.includes('Drop'))?.cv_r2 || 0.77;
      CHARTS.ablation = new Chart(document.getElementById('chart-ablation'), {
        type: 'bar',
        data: {
          labels: ['Mean Baseline', 'No xG / xAG', 'OLS Linear', 'Ridge (α = 15)'],
          datasets: [{
            label: '5-Fold CV R²',
            data: [0.0, noXg, DATA.benchmarks.ols.cv_r2, r.cv_r2],
            backgroundColor: ['#64748b', '#f59e0b', '#818cf8', '#10b981'],
            borderRadius: 8,
            maxBarThickness: 62,
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { min: 0, max: 1.0, grid: { color: cc.grid }, ticks: { color: cc.text } },
            x: { grid: { display: false }, ticks: { color: cc.text } }
          }
        }
      });

      // Alpha Sweep
      destroyChart('alpha');
      CHARTS.alpha = new Chart(document.getElementById('chart-alpha'), {
        type: 'line',
        data: {
          labels: DATA.alpha_sweep.map(a => `α = ${a.alpha}`),
          datasets: [{
            label: '5-Fold CV R²',
            data: DATA.alpha_sweep.map(a => a.cv_r2),
            borderColor: '#818cf8',
            backgroundColor: 'rgba(129, 140, 248, 0.18)',
            fill: true,
            tension: 0.25,
            pointRadius: 5,
            pointBackgroundColor: '#38bdf8',
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { min: 0.80, max: 0.92, grid: { color: cc.grid }, ticks: { color: cc.text } },
            x: { grid: { color: cc.grid }, ticks: { color: cc.text } }
          }
        }
      });
    }

    // Explorer Scatter
    function getFilteredPlayers() {
      const lg = document.getElementById('exp-league').value;
      const pos = document.getElementById('exp-pos').value;
      const arch = document.getElementById('exp-arch').value;
      const minM = parseInt(document.getElementById('exp-min').value, 10);
      const q = document.getElementById('exp-search').value.trim().toLowerCase();

      return PLAYERS.filter(p =>
        (lg === 'ALL' || p.l === lg) &&
        (pos === 'ALL' || p.p === pos) &&
        (arch === 'ALL' || p.arch === arch) &&
        p.min >= minM &&
        (!q || p.n.toLowerCase().includes(q) || p.s.toLowerCase().includes(q))
      );
    }

    function renderExplorer() {
      const view = document.getElementById('exp-view').value;
      const filtered = getFilteredPlayers();
      document.getElementById('exp-count-badge').textContent = `${filtered.length.toLocaleString()} shown`;
      const cc = chartColors();
      destroyChart('explorer');

      let datasets = [];
      let xLabel = '', yLabel = '';

      if (view === 'fit') {
        document.getElementById('exp-chart-title').textContent = 'Actual vs. Predicted G+A/90';
        document.getElementById('exp-chart-sub').textContent = 'Points below the diagonal are undervalued high-xG targets; points above are clinical overperformers';
        xLabel = 'Actual G+A / 90'; yLabel = 'Predicted G+A / 90';
        ['DF', 'MF', 'FW'].forEach(pos => {
          datasets.push({
            label: pos === 'FW' ? 'Forwards' : pos === 'MF' ? 'Midfielders' : 'Defenders',
            data: filtered.filter(p => p.p === pos).map(p => ({ x: p.ga, y: p.pred, player: p })),
            backgroundColor: POS_COLORS[pos] + 'bb',
            pointRadius: 4,
            pointHoverRadius: 7,
          });
        });
      } else if (view === 'residual') {
        document.getElementById('exp-chart-title').textContent = 'Residual Diagnostics (Actual − Predicted)';
        document.getElementById('exp-chart-sub').textContent = 'Negative residuals flag players generating strong xG/xAG who have not yet converted them';
        xLabel = 'Predicted G+A / 90'; yLabel = 'Residual (Actual − Predicted)';
        datasets = [
          {
            label: 'Clinical Overperformers (+)',
            data: filtered.filter(p => p.res >= 0).map(p => ({ x: p.pred, y: p.res, player: p })),
            backgroundColor: '#10b981bb',
            pointRadius: 4,
            pointHoverRadius: 7,
          },
          {
            label: 'Undervalued High-xG Targets (−)',
            data: filtered.filter(p => p.res < 0).map(p => ({ x: p.pred, y: p.res, player: p })),
            backgroundColor: '#818cf8bb',
            pointRadius: 4,
            pointHoverRadius: 7,
          }
        ];
      } else {
        document.getElementById('exp-chart-title').textContent = 'K-Means Tactical Archetypes (k = 4)';
        document.getElementById('exp-chart-sub').textContent = 'Ball progression (PrgP/90) vs. combined expected threat (xG + xAG / 90)';
        xLabel = 'Progressive Passes / 90'; yLabel = 'xG + xAG / 90';
        Object.keys(ARCH_COLORS).forEach(arch => {
          datasets.push({
            label: arch,
            data: filtered.filter(p => p.arch === arch).map(p => ({ x: p.prgp, y: +(p.xg + p.xag).toFixed(3), player: p })),
            backgroundColor: ARCH_COLORS[arch] + 'bb',
            pointRadius: 4,
            pointHoverRadius: 7,
          });
        });
      }

      CHARTS.explorer = new Chart(document.getElementById('chart-explorer'), {
        type: 'scatter',
        data: { datasets },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          onClick: (_, elements) => {
            if (elements.length > 0) {
              const el = elements[0];
              const pt = CHARTS.explorer.data.datasets[el.datasetIndex].data[el.index];
              if (pt && pt.player) openDossier(pt.player);
            }
          },
          plugins: {
            legend: { labels: { color: cc.text } },
            tooltip: {
              callbacks: {
                label: ctx => {
                  const p = ctx.raw.player;
                  return `${p.n} (${p.s}, ${p.p}) · Actual ${p.ga} | Pred ${p.pred} | Res ${p.res >= 0 ? '+' : ''}${p.res}`;
                }
              }
            }
          },
          scales: {
            x: { title: { display: true, text: xLabel, color: cc.text }, grid: { color: cc.grid }, ticks: { color: cc.text } },
            y: { title: { display: true, text: yLabel, color: cc.text }, grid: { color: cc.grid }, ticks: { color: cc.text } }
          }
        }
      });
    }

    function openDossier(p) {
      document.getElementById('dossier-empty').style.display = 'none';
      document.getElementById('dossier-content').style.display = 'block';
      document.getElementById('dos-name').textContent = p.n;
      document.getElementById('dos-meta').textContent = `${p.s} · ${p.l} · ${p.p} · Age ${p.age} · ${p.min.toLocaleString()} mins`;
      document.getElementById('dos-arch').textContent = p.arch;
      document.getElementById('dos-ga').textContent = p.ga.toFixed(3);
      document.getElementById('dos-pred').textContent = p.pred.toFixed(3);
      const resEl = document.getElementById('dos-res');
      resEl.textContent = `${p.res >= 0 ? '+' : ''}${p.res.toFixed(3)}`;
      resEl.style.color = p.res >= 0 ? 'var(--emerald)' : 'var(--indigo)';

      let verdict = '';
      if (p.res <= -0.08 && (p.xg + p.xag) >= 0.35) {
        verdict = `<strong>Undervalued Target:</strong> Creates high-quality chances (${p.xg.toFixed(2)} xG + ${p.xag.toFixed(2)} xAG/90) but trails expected output by ${Math.abs(p.res).toFixed(3)} G+A/90 — strong regression-to-mean upside.`;
      } else if (p.res >= 0.10) {
        verdict = `<strong>Clinical Overperformer:</strong> Outscoring Ridge forecast by +${p.res.toFixed(3)} G+A/90. Verify finishing sustainability before paying a peak transfer fee.`;
      } else {
        verdict = `<strong>Repeatable Profile:</strong> Actual output tracks closely with underlying xG/xAG and ball progression (${p.prgp.toFixed(1)} PrgP/90, ${p.cmp.toFixed(1)}% Cmp%).`;
      }
      document.getElementById('dos-verdict').innerHTML = verdict;

      // Radar vs Positional Avg
      const avg = DATA.descriptive.positional[p.p];
      const cc = chartColors();
      destroyChart('radar');
      CHARTS.radar = new Chart(document.getElementById('chart-radar'), {
        type: 'radar',
        data: {
          labels: ['G+A/90', 'xG/90', 'xAG/90', 'PrgP/90', 'Def Actions', 'Pass Cmp%'],
          datasets: [
            {
              label: p.n,
              data: [
                Math.min(100, (p.ga / 1.2) * 100),
                Math.min(100, (p.xg / 0.8) * 100),
                Math.min(100, (p.xag / 0.5) * 100),
                Math.min(100, (p.prgp / 10) * 100),
                Math.min(100, (p.def / 6) * 100),
                Math.min(100, p.cmp),
              ],
              borderColor: '#38bdf8',
              backgroundColor: 'rgba(56, 189, 248, 0.24)',
              borderWidth: 2,
            },
            {
              label: `${p.p} League Avg`,
              data: [
                Math.min(100, (avg.ga90 / 1.2) * 100),
                Math.min(100, (avg.xg90 / 0.8) * 100),
                Math.min(100, (avg.xag90 / 0.5) * 100),
                Math.min(100, (avg.prgp90 / 10) * 100),
                Math.min(100, (avg.tkl_int90 / 6) * 100),
                Math.min(100, avg.cmp_pct),
              ],
              borderColor: '#94a3b8',
              backgroundColor: 'rgba(148, 163, 184, 0.14)',
              borderDash: [4, 4],
              borderWidth: 1.5,
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { labels: { color: cc.text, font: { size: 11 } } } },
          scales: {
            r: {
              min: 0, max: 100,
              ticks: { display: false },
              grid: { color: cc.grid },
              angleLines: { color: cc.grid },
              pointLabels: { color: cc.text, font: { size: 11 } }
            }
          }
        }
      });
    }

    // Simulator
    function applySimPreset(type) {
      const presets = {
        striker: { pos: 'FW', age: 23, xg: 0.62, xag: 0.22, sot: 1.95, prgc: 3.1, prgp: 2.5, kp: 1.4, def: 0.8, cmp: 74.5 },
        playmaker: { pos: 'MF', age: 25, xg: 0.22, xag: 0.36, sot: 0.85, prgc: 3.8, prgp: 8.4, kp: 2.8, def: 2.4, cmp: 86.0 },
        fullback: { pos: 'DF', age: 24, xg: 0.09, xag: 0.21, sot: 0.35, prgc: 3.5, prgp: 5.8, kp: 1.6, def: 3.6, cmp: 84.5 },
      };
      const pr = presets[type];
      document.getElementById('sim-pos').value = pr.pos;
      document.getElementById('sim-age').value = pr.age;
      document.getElementById('sim-xg').value = pr.xg;
      document.getElementById('sim-xag').value = pr.xag;
      document.getElementById('sim-sot').value = pr.sot;
      document.getElementById('sim-prgc').value = pr.prgc;
      document.getElementById('sim-prgp').value = pr.prgp;
      document.getElementById('sim-kp').value = pr.kp;
      document.getElementById('sim-def').value = pr.def;
      document.getElementById('sim-cmp').value = pr.cmp;
      updateSimulator();
    }

    function updateSimulator() {
      const pos = document.getElementById('sim-pos').value;
      const age = +document.getElementById('sim-age').value;
      const xg = +document.getElementById('sim-xg').value;
      const xag = +document.getElementById('sim-xag').value;
      const sot = +document.getElementById('sim-sot').value;
      const prgc = +document.getElementById('sim-prgc').value;
      const prgp = +document.getElementById('sim-prgp').value;
      const kp = +document.getElementById('sim-kp').value;
      const def = +document.getElementById('sim-def').value;
      const cmp = +document.getElementById('sim-cmp').value;

      document.getElementById('val-age').textContent = age;
      document.getElementById('val-xg').textContent = xg.toFixed(2);
      document.getElementById('val-xag').textContent = xag.toFixed(2);
      document.getElementById('val-sot').textContent = sot.toFixed(2);
      document.getElementById('val-prgc').textContent = prgc.toFixed(2);
      document.getElementById('val-prgp').textContent = prgp.toFixed(2);
      document.getElementById('val-kp').textContent = kp.toFixed(2);
      document.getElementById('val-def').textContent = def.toFixed(2);
      document.getElementById('val-cmp').textContent = cmp.toFixed(1) + '%';

      const posBias = pos === 'FW' ? 0.045 : pos === 'MF' ? 0.015 : -0.012;
      const pred = Math.max(0,
        0.055 + 0.96 * xg + 0.90 * xag + 0.032 * sot + 0.015 * prgc +
        0.007 * prgp + 0.015 * kp - 0.0042 * (age - 25.0) - 0.002 * def +
        0.0004 * (cmp - 81.4) + posBias
      );

      const below = PLAYERS.filter(p => p.pred <= pred).length;
      const pct = Math.round((below / PLAYERS.length) * 100);
      const fence = DATA.outliers.iqr_upper_fence;
      const zCut = DATA.outliers.z_upper_cutoff;

      document.getElementById('sim-pred-ga').textContent = pred.toFixed(2);
      document.getElementById('sim-30m').textContent = `${(pred * 30).toFixed(1)} G+A`;
      document.getElementById('sim-pct').textContent = `${pct}th`;

      const tierEl = document.getElementById('sim-tier');
      const outEl = document.getElementById('sim-outlier');
      if (pred >= zCut) {
        tierEl.textContent = 'World-Class (|Z| > 3)'; tierEl.className = 'badge badge-rose';
        outEl.textContent = 'Extreme Elite'; outEl.style.color = 'var(--rose)';
      } else if (pred >= fence) {
        tierEl.textContent = 'IQR Elite Outlier'; tierEl.className = 'badge badge-amber';
        outEl.textContent = 'Above IQR Fence'; outEl.style.color = 'var(--amber)';
      } else if (pct >= 75) {
        tierEl.textContent = 'Starter Quality'; tierEl.className = 'badge badge-emerald';
        outEl.textContent = 'Top Quartile'; outEl.style.color = 'var(--emerald)';
      } else {
        tierEl.textContent = 'Squad / Rotation'; tierEl.className = 'badge badge-sky';
        outEl.textContent = 'Normal Range'; outEl.style.color = 'var(--text)';
      }

      document.getElementById('sim-explain').innerHTML =
        `<strong>Model Breakdown:</strong> Expected threat (<strong>${xg.toFixed(2)} xG</strong> + <strong>${xag.toFixed(2)} xAG</strong>) drives the majority of this <strong>${pred.toFixed(2)} G+A/90</strong> forecast (~${(pred*30).toFixed(1)} goal contributions over 30 full matches), placing this profile in the <strong>${pct}th percentile</strong> of Europe's Top 5 leagues.`;
    }

    // Shortlists Table
    function renderShortlist() {
      const q = document.getElementById('tbl-search').value.trim().toLowerCase();
      let rows = PLAYERS.slice();

      if (currentPreset === 'undervalued') {
        rows = rows.filter(p => p.res < -0.06 && (p.xg + p.xag) >= 0.30);
      } else if (currentPreset === 'overperformers') {
        rows = rows.filter(p => p.res > 0.10);
      } else if (currentPreset === 'iqr') {
        rows = rows.filter(p => p.iqr);
      } else if (currentPreset === 'playmakers') {
        rows = rows.filter(p => p.arch === 'Progressive Playmakers');
      }

      if (q) {
        rows = rows.filter(p => p.n.toLowerCase().includes(q) || p.s.toLowerCase().includes(q) || p.l.toLowerCase().includes(q));
      }

      rows.sort((a, b) => {
        const va = a[sortKey], vb = b[sortKey];
        if (typeof va === 'string') return sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
        return sortAsc ? va - vb : vb - va;
      });

      currentTableRows = rows;
      const top50 = rows.slice(0, 50);
      document.getElementById('tbl-status').textContent = `Showing ${top50.length} of ${rows.length.toLocaleString()} matching players (click any row to inspect dossier)`;

      document.getElementById('shortlist-tbody').innerHTML = top50.map(p => `
        <tr onclick="inspectFromTable('${p.id}')">
          <td><strong>${p.n}</strong></td>
          <td>${p.s}</td>
          <td style="color: var(--text-muted);">${p.l}</td>
          <td><span class="badge ${p.p === 'FW' ? 'badge-rose' : p.p === 'MF' ? 'badge-indigo' : 'badge-emerald'}">${p.p}</span></td>
          <td class="mono">${p.age}</td>
          <td class="mono">${p.min.toLocaleString()}</td>
          <td class="mono">${p.ga.toFixed(3)}</td>
          <td class="mono" style="color: var(--accent); font-weight: 700;">${p.pred.toFixed(3)}</td>
          <td class="mono" style="color: ${p.res >= 0 ? 'var(--emerald)' : 'var(--indigo)'}; font-weight: 700;">${p.res >= 0 ? '+' : ''}${p.res.toFixed(3)}</td>
          <td class="mono">${p.xg.toFixed(3)}</td>
          <td class="mono">${p.xag.toFixed(3)}</td>
          <td><span class="badge badge-sky">${p.arch}</span></td>
        </tr>
      `).join('');
    }

    window.inspectFromTable = function(id) {
      const p = PLAYERS.find(x => x.id === id);
      if (!p) return;
      document.querySelector('[data-tab="explorer"]').click();
      openDossier(p);
    };

    document.querySelectorAll('.preset-btn[data-preset]').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.preset-btn[data-preset]').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentPreset = btn.dataset.preset;
        if (currentPreset === 'undervalued') { sortKey = 'res'; sortAsc = true; }
        else if (currentPreset === 'overperformers') { sortKey = 'res'; sortAsc = false; }
        else if (currentPreset === 'iqr') { sortKey = 'ga'; sortAsc = false; }
        else if (currentPreset === 'playmakers') { sortKey = 'prgp'; sortAsc = false; }
        else { sortKey = 'pred'; sortAsc = false; }
        renderShortlist();
      });
    });

    document.querySelectorAll('#tab-shortlist th[data-sort]').forEach(th => {
      th.addEventListener('click', () => {
        const key = th.dataset.sort;
        if (sortKey === key) sortAsc = !sortAsc;
        else { sortKey = key; sortAsc = false; }
        renderShortlist();
      });
    });

    document.getElementById('tbl-search').addEventListener('input', renderShortlist);
    ['exp-view', 'exp-league', 'exp-pos', 'exp-arch', 'exp-search'].forEach(id => {
      document.getElementById(id).addEventListener('input', renderExplorer);
    });
    document.getElementById('exp-min').addEventListener('input', e => {
      document.getElementById('exp-min-val').textContent = e.target.value;
      renderExplorer();
    });

    // CSV Export
    document.getElementById('export-csv-btn').addEventListener('click', () => {
      const headers = ['Player_ID','Player','Squad','League','Pos','Age','Min','Actual_GA90','Pred_GA90','Residual','xG90','xAG90','PrgP90','Archetype'];
      const lines = [headers.join(',')].concat(currentTableRows.map(p =>
        [p.id, `"${p.n}"`, `"${p.s}"`, `"${p.l}"`, p.p, p.age, p.min, p.ga, p.pred, p.res, p.xg, p.xag, p.prgp, `"${p.arch}"`].join(',')
      ));
      const blob = new Blob([lines.join('\n')], { type: 'text/csv' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `scouting_shortlist_${currentPreset}.csv`;
      a.click();
    });

    function renderAllCharts() {
      renderOverviewCharts();
      renderAuditCharts();
      renderExplorer();
    }

    // Init
    populateStatic();
    renderAllCharts();
    updateSimulator();
    renderShortlist();
    // Auto-select top undervalued target in dossier so it looks rich right away
    const topTarget = PLAYERS.filter(p => p.res < -0.08 && p.xg + p.xag >= 0.4).sort((a, b) => a.res - b.res)[0];
    if (topTarget) openDossier(topTarget);
  </script>
</body>
</html>
"""

ROOT_REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url=dashboard/index.html" />
  <title>Football Performance Analytics Dashboard</title>
</head>
<body style="font-family:system-ui,sans-serif;background:#070b14;color:#f1f5f9;display:grid;place-items:center;height:100vh;margin:0;">
  <p>Redirecting to <a href="dashboard/index.html" style="color:#38bdf8;">Interactive Scouting Dashboard</a>…</p>
</body>
</html>
"""


def build_dashboard(repo_root: Path) -> None:
    json_path = repo_root / "dashboard" / "dashboard_data.json"
    html_path = repo_root / "dashboard" / "index.html"
    root_index = repo_root / "index.html"

    raw_json = json_path.read_text(encoding="utf-8")
    # Ensure valid JSON before embedding
    json.loads(raw_json)
    html = DASHBOARD_TEMPLATE.replace("__DASHBOARD_JSON__", raw_json)
    html_path.write_text(html, encoding="utf-8")
    root_index.write_text(ROOT_REDIRECT_HTML, encoding="utf-8")
    print(f"Built interactive dashboard -> {html_path} ({html_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_dashboard(Path(__file__).resolve().parent.parent)
