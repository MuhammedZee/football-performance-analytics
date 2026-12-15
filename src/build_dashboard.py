"""Build the standalone interactive PITCH//INTEL Football Performance Analytics dashboard.

Reads ``dashboard/dashboard_data.json`` and compiles it into a self-contained,
editorial tactical-studio single-page application at ``dashboard/index.html``,
plus a root GitHub Pages redirect at ``index.html``.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "dashboard" / "dashboard_data.json"
OUT_HTML = ROOT / "dashboard" / "index.html"
ROOT_INDEX = ROOT / "index.html"

DASHBOARD_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>PITCH//INTEL — European Football Performance Analytics</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
:root {
  --bg: #090b0a;
  --bg-grid: rgba(200, 255, 62, 0.028);
  --surface: #111513;
  --surface-2: #171d1a;
  --surface-3: #1e2622;
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.16);
  --text: #f3f2ec;
  --text-2: #a5afa9;
  --text-3: #6c7771;
  --lime: #c8ff3e;
  --lime-dim: rgba(200, 255, 62, 0.14);
  --coral: #ff5757;
  --coral-dim: rgba(255, 87, 87, 0.14);
  --cyan: #38e8ff;
  --cyan-dim: rgba(56, 232, 255, 0.14);
  --amber: #ffb648;
  --amber-dim: rgba(255, 182, 72, 0.15);
  --violet: #a78bfa;
  --pitch-bg: #0c1711;
  --pitch-stripe: rgba(200, 255, 62, 0.024);
  --pitch-line: rgba(243, 242, 236, 0.16);
  --shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
  --serif: 'Iowan Old Style', 'Palatino Linotype', 'Book Antiqua', Georgia, serif;
  --sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  --mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
  --rail-w: 68px;
  --header-h: 56px;
}

[data-theme="light"] {
  --bg: #f4f1ea;
  --bg-grid: rgba(17, 22, 19, 0.032);
  --surface: #fcfbf7;
  --surface-2: #efece3;
  --surface-3: #e5e0d4;
  --border: rgba(17, 22, 19, 0.10);
  --border-strong: rgba(17, 22, 19, 0.22);
  --text: #111613;
  --text-2: #4b554f;
  --text-3: #76817b;
  --lime: #15803d;
  --lime-dim: rgba(21, 128, 61, 0.11);
  --coral: #d93838;
  --coral-dim: rgba(217, 56, 56, 0.10);
  --cyan: #0284c7;
  --cyan-dim: rgba(2, 132, 199, 0.10);
  --amber: #b45309;
  --amber-dim: rgba(180, 83, 9, 0.11);
  --violet: #6d28d9;
  --pitch-bg: #12291c;
  --pitch-stripe: rgba(255, 255, 255, 0.035);
  --pitch-line: rgba(255, 255, 255, 0.24);
  --shadow: 0 14px 36px rgba(17, 22, 19, 0.08);
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; }
body {
  font-family: var(--sans);
  background-color: var(--bg);
  background-image:
    linear-gradient(to right, var(--bg-grid) 1px, transparent 1px),
    linear-gradient(to bottom, var(--bg-grid) 1px, transparent 1px);
  background-size: 32px 32px;
  color: var(--text);
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
  line-height: 1.45;
}

/* ===== SHELL LAYOUT ===== */
.app-shell {
  display: flex;
  min-height: 100vh;
}

/* Left Tactical Rail */
.rail {
  position: fixed;
  top: 0; left: 0; bottom: 0;
  width: var(--rail-w);
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 14px 0;
  z-index: 50;
}
.rail-brand {
  width: 40px; height: 40px;
  border: 1.5px solid var(--lime);
  border-radius: 10px;
  display: grid;
  place-items: center;
  color: var(--lime);
  font-family: var(--mono);
  font-weight: 600;
  font-size: 13px;
  letter-spacing: -0.04em;
  margin-bottom: 22px;
  background: var(--lime-dim);
  cursor: pointer;
  transition: transform 0.18s ease;
}
.rail-brand:hover { transform: scale(1.06); }

.rail-nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}
.rail-btn {
  position: relative;
  width: 44px; height: 44px;
  border-radius: 10px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--text-3);
  display: grid;
  place-items: center;
  cursor: pointer;
  transition: all 0.16s ease;
}
.rail-btn:hover {
  color: var(--text);
  background: var(--surface-2);
  border-color: var(--border);
}
.rail-btn.active {
  color: var(--lime);
  background: var(--lime-dim);
  border-color: var(--lime);
}
.rail-btn.active::before {
  content: '';
  position: absolute;
  left: -12px; top: 10px; bottom: 10px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--lime);
}
.rail-btn svg { width: 20px; height: 20px; stroke-width: 1.8; }
.rail-btn .tip {
  position: absolute;
  left: 56px;
  background: var(--surface-3);
  color: var(--text);
  border: 1px solid var(--border-strong);
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
  opacity: 0;
  pointer-events: none;
  transform: translateX(-4px);
  transition: all 0.15s ease;
  box-shadow: var(--shadow);
  z-index: 90;
}
.rail-btn:hover .tip { opacity: 1; transform: translateX(0); }

.rail-foot {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: center;
}

/* Main Stage */
.stage {
  margin-left: var(--rail-w);
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

/* Top Telemetry Masthead */
.masthead {
  position: sticky;
  top: 0;
  height: var(--header-h);
  background: color-mix(in srgb, var(--bg) 86%, transparent);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  z-index: 40;
  gap: 16px;
}
.mast-left {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}
.mast-wordmark {
  font-family: var(--mono);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--text);
  display: flex;
  align-items: center;
  gap: 6px;
}
.mast-wordmark span { color: var(--lime); }
.mast-sep { color: var(--text-3); font-family: var(--mono); font-size: 12px; }
.mast-crumb {
  font-size: 12px;
  color: var(--text-2);
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.live-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: var(--mono);
  font-size: 10.5px;
  letter-spacing: 0.04em;
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  color: var(--text-2);
  background: var(--surface);
}
.live-dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: var(--lime);
  box-shadow: 0 0 8px var(--lime);
}

.mast-right {
  display: flex;
  align-items: center;
  gap: 10px;
}
.cmd-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text-2);
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.15s ease;
  min-width: 210px;
  justify-content: space-between;
}
.cmd-trigger:hover { border-color: var(--border-strong); color: var(--text); }
.kbd {
  font-family: var(--mono);
  font-size: 10px;
  padding: 2px 5px;
  border-radius: 4px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text-3);
}
.theme-pill {
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text-2);
  padding: 6px 11px;
  border-radius: 8px;
  font-size: 11.5px;
  font-family: var(--mono);
  cursor: pointer;
  transition: all 0.15s ease;
}
.theme-pill:hover { border-color: var(--lime); color: var(--text); }

/* Content Viewport */
.viewport {
  padding: 24px 28px 48px;
  max-width: 1480px;
  width: 100%;
  margin: 0 auto;
}
.view { display: none; animation: fadeUp 0.24s ease; }
.view.active { display: block; }
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: translateY(0); }
}

/* ===== EDITORIAL HERO & HAIRLINE TELEMETRY ===== */
.hero-band {
  display: grid;
  grid-template-columns: 1.15fr 1.85fr;
  gap: 24px;
  align-items: end;
  padding-bottom: 22px;
  margin-bottom: 22px;
  border-bottom: 1px solid var(--border);
}
.eyebrow {
  font-family: var(--mono);
  font-size: 10.5px;
  text-transform: uppercase;
  letter-spacing: 0.14em;
  color: var(--lime);
  margin-bottom: 8px;
}
.hero-title {
  font-size: clamp(28px, 3vw, 40px);
  font-weight: 800;
  letter-spacing: -0.04em;
  line-height: 1.04;
  color: var(--text);
}
.hero-title em {
  font-family: var(--serif);
  font-style: italic;
  font-weight: 400;
  color: var(--lime);
  letter-spacing: -0.01em;
}
.hero-sub {
  margin-top: 10px;
  font-size: 13px;
  color: var(--text-2);
  max-width: 48ch;
}

/* Architectural Telemetry Strip (replaces generic KPI cards) */
.telemetry-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface);
  overflow: hidden;
}
.tele-cell {
  padding: 15px 18px;
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 6px;
}
.tele-cell:last-child { border-right: none; }
.tele-label {
  font-family: var(--mono);
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--text-3);
}
.tele-val {
  font-family: var(--mono);
  font-size: 28px;
  font-weight: 600;
  letter-spacing: -0.04em;
  line-height: 1;
  color: var(--text);
}
.tele-val.lime { color: var(--lime); }
.tele-val.cyan { color: var(--cyan); }
.tele-val.coral { color: var(--coral); }
.tele-meta {
  font-size: 11px;
  color: var(--text-2);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.tele-bar {
  height: 3px;
  background: var(--surface-3);
  border-radius: 2px;
  overflow: hidden;
  margin-top: 2px;
}
.tele-bar > i { display: block; height: 100%; background: var(--lime); border-radius: 2px; }

/* ===== PANELS & BENTO GRIDS ===== */
.bento-7-5 {
  display: grid;
  grid-template-columns: 7fr 5fr;
  gap: 20px;
  margin-bottom: 20px;
}
.bento-5-7 {
  display: grid;
  grid-template-columns: 5fr 7fr;
  gap: 20px;
  margin-bottom: 20px;
}
.bento-6-6 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}
.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.panel-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}
.panel-kicker {
  font-family: var(--mono);
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--text-3);
  margin-bottom: 3px;
}
.panel-title {
  font-size: 16px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text);
}
.panel-sub {
  font-size: 12px;
  color: var(--text-2);
  margin-top: 2px;
}

/* Segmented Controls & Pills */
.seg {
  display: inline-flex;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 3px;
  gap: 2px;
}
.seg button {
  border: none;
  background: transparent;
  color: var(--text-2);
  font-family: var(--mono);
  font-size: 11px;
  padding: 5px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}
.seg button:hover { color: var(--text); }
.seg button.active {
  background: var(--surface-3);
  color: var(--lime);
  box-shadow: inset 0 0 0 1px var(--border-strong);
}

.tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-family: var(--mono);
  font-size: 10.5px;
  padding: 3px 8px;
  border-radius: 5px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text-2);
  white-space: nowrap;
}
.tag.lime { background: var(--lime-dim); border-color: color-mix(in srgb, var(--lime) 45%, transparent); color: var(--lime); }
.tag.coral { background: var(--coral-dim); border-color: color-mix(in srgb, var(--coral) 45%, transparent); color: var(--coral); }
.tag.cyan { background: var(--cyan-dim); border-color: color-mix(in srgb, var(--cyan) 45%, transparent); color: var(--cyan); }
.tag.amber { background: var(--amber-dim); border-color: color-mix(in srgb, var(--amber) 45%, transparent); color: var(--amber); }

/* ===== INTERACTIVE TACTICAL PITCH ===== */
.pitch-wrap {
  position: relative;
  background: var(--pitch-bg);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  overflow: hidden;
  padding: 10px;
}
.pitch-svg {
  width: 100%;
  height: auto;
  display: block;
}
.pitch-node {
  cursor: pointer;
  transition: transform 0.2s ease;
}
.pitch-node circle.pulse {
  transform-box: fill-box;
  transform-origin: center;
  animation: pulseRing 2.6s ease-out infinite;
}
@keyframes pulseRing {
  0% { opacity: 0.65; transform: scale(1); }
  100% { opacity: 0; transform: scale(1.75); }
}
.arch-readout {
  margin-top: 14px;
  padding: 14px 16px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  display: grid;
  grid-template-columns: 1.3fr 2fr auto;
  gap: 14px;
  align-items: center;
}
.arch-metrics {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}
.arch-m {
  border-left: 1px solid var(--border);
  padding-left: 10px;
}
.arch-m span {
  display: block;
  font-family: var(--mono);
  font-size: 9.5px;
  color: var(--text-3);
  text-transform: uppercase;
}
.arch-m strong {
  font-family: var(--mono);
  font-size: 14px;
  color: var(--text);
}
.btn-lime {
  background: var(--lime);
  color: #090b0a;
  border: none;
  padding: 8px 14px;
  border-radius: 8px;
  font-family: var(--mono);
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: opacity 0.15s ease, transform 0.15s ease;
}
[data-theme="light"] .btn-lime { color: #fcfbf7; }
.btn-lime:hover { opacity: 0.9; transform: translateY(-1px); }

.btn-ghost {
  background: var(--surface-2);
  color: var(--text);
  border: 1px solid var(--border-strong);
  padding: 7px 13px;
  border-radius: 8px;
  font-family: var(--mono);
  font-size: 11px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.btn-ghost:hover { border-color: var(--lime); color: var(--lime); }

/* ===== FUNNEL & SPOTLIGHT CARDS ===== */
.funnel-list { display: flex; flex-direction: column; gap: 11px; }
.funnel-row { display: flex; flex-direction: column; gap: 5px; }
.funnel-top {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--text-2);
}
.funnel-top strong { font-family: var(--mono); color: var(--text); font-weight: 600; }
.funnel-track {
  height: 8px;
  background: var(--surface-2);
  border-radius: 4px;
  overflow: hidden;
}
.funnel-fill { height: 100%; border-radius: 4px; transition: width 0.4s ease; }

.gem-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}
.gem-card {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px;
  cursor: pointer;
  transition: all 0.16s ease;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.gem-card:hover {
  border-color: var(--lime);
  transform: translateY(-2px);
}
.gem-rank {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-family: var(--mono);
  font-size: 10px;
  color: var(--text-3);
}
.gem-name {
  font-size: 14.5px;
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.02em;
}
.gem-club { font-size: 11.5px; color: var(--text-2); }
.gem-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
  padding-top: 8px;
  border-top: 1px solid var(--border);
  font-family: var(--mono);
}
.gem-stats div span { display: block; font-size: 9.5px; color: var(--text-3); }
.gem-stats div strong { font-size: 12.5px; color: var(--text); }

/* ===== FILTER DOCK (TAB 2 & TAB 5) ===== */
.filter-dock {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  margin-bottom: 18px;
}
.input, .select {
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text);
  padding: 7px 11px;
  border-radius: 8px;
  font-family: var(--sans);
  font-size: 12.5px;
  outline: none;
  transition: border-color 0.15s ease;
}
.input:focus, .select:focus { border-color: var(--lime); }
.input { min-width: 210px; }

/* ===== PLAYER DOSSIER & FBREF PERCENTILE BARS ===== */
.dossier-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
}
.dossier-name {
  font-size: 22px;
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.1;
}
.dossier-sub {
  font-size: 12px;
  color: var(--text-2);
  margin-top: 4px;
}
.dossier-trio {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin: 12px 0;
}
.trio-box {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 9px 11px;
}
.trio-box span {
  display: block;
  font-family: var(--mono);
  font-size: 9.5px;
  text-transform: uppercase;
  color: var(--text-3);
}
.trio-box strong {
  font-family: var(--mono);
  font-size: 18px;
  font-weight: 600;
}
.compare-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  padding: 8px 10px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 11.5px;
  color: var(--text-2);
}
.compare-bar select { flex: 1; min-width: 0; }

.pct-list {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-top: 12px;
}
.pct-row {
  display: grid;
  grid-template-columns: 72px 1fr 48px 34px;
  align-items: center;
  gap: 8px;
  font-size: 11.5px;
}
.pct-label { color: var(--text-2); font-family: var(--mono); font-size: 10.5px; }
.pct-track {
  height: 7px;
  background: var(--surface-2);
  border-radius: 4px;
  overflow: hidden;
}
.pct-bar { height: 100%; border-radius: 4px; transition: width 0.3s ease; }
.pct-raw { font-family: var(--mono); font-size: 11px; text-align: right; color: var(--text); }
.pct-num {
  font-family: var(--mono);
  font-size: 10.5px;
  font-weight: 600;
  text-align: center;
  padding: 2px 4px;
  border-radius: 4px;
}

/* ===== SIMULATOR SLIDERS, GAUGE & NEAREST TWINS ===== */
.slider-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 18px;
}
.slider-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.slider-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}
.slider-top label { color: var(--text-2); font-weight: 500; }
.slider-top output {
  font-family: var(--mono);
  font-size: 12px;
  font-weight: 600;
  color: var(--lime);
  background: var(--lime-dim);
  padding: 2px 7px;
  border-radius: 5px;
}
input[type="range"] {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 5px;
  border-radius: 3px;
  background: var(--surface-3);
  outline: none;
}
input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 15px; height: 15px;
  border-radius: 50%;
  background: var(--lime);
  border: 2px solid var(--bg);
  cursor: pointer;
  box-shadow: 0 0 0 1px var(--lime);
}

.gauge-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px 0 6px;
}
.twin-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 12px;
}
.twin-row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 9px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.twin-row:hover { border-color: var(--lime); transform: translateX(2px); }

/* ===== SHORTLIST TABLE ===== */
.table-wrap {
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface);
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
th {
  position: sticky;
  top: 0;
  background: var(--surface-2);
  font-family: var(--mono);
  font-size: 10.5px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-3);
  text-align: left;
  padding: 11px 12px;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
}
th:hover { color: var(--lime); }
td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  color: var(--text);
  white-space: nowrap;
}
tbody tr { cursor: pointer; transition: background 0.12s ease; }
tbody tr:hover { background: var(--surface-2); }
.mono { font-family: var(--mono); }

.res-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--mono);
  font-size: 11.5px;
}
.res-track {
  width: 54px; height: 6px;
  background: var(--surface-3);
  border-radius: 3px;
  position: relative;
  overflow: hidden;
}
.res-mid {
  position: absolute;
  left: 50%; top: 0; bottom: 0;
  width: 1px;
  background: var(--border-strong);
}
.res-fill {
  position: absolute;
  top: 0; bottom: 0;
  border-radius: 2px;
}

/* ===== AUDIT ABLATION STRIP ===== */
.ablation-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}
.ablation-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px 18px;
}
.ablation-card.winner {
  border-color: var(--lime);
  background: linear-gradient(135deg, var(--lime-dim), var(--surface) 60%);
}

/* ===== COMMAND PALETTE MODAL ===== */
.cmd-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.68);
  backdrop-filter: blur(6px);
  display: none;
  align-items: flex-start;
  justify-content: center;
  padding-top: 11vh;
  z-index: 200;
}
.cmd-backdrop.open { display: flex; }
.cmd-modal {
  width: min(620px, 92vw);
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: 14px;
  box-shadow: var(--shadow);
  overflow: hidden;
}
.cmd-input-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border);
}
.cmd-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text);
  font-size: 15px;
  font-family: var(--sans);
}
.cmd-results {
  max-height: 360px;
  overflow-y: auto;
  padding: 6px;
}
.cmd-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
}
.cmd-item:hover, .cmd-item.selected { background: var(--surface-2); }

/* ===== FOOTER ===== */
.site-foot {
  margin-top: 28px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--text-3);
}

/* ===== CHART CONTAINERS ===== */
.chart-h-280 { position: relative; height: 280px; width: 100%; }
.chart-h-340 { position: relative; height: 340px; width: 100%; }
.chart-h-420 { position: relative; height: 420px; width: 100%; }
.chart-h-230 { position: relative; height: 230px; width: 100%; }

/* ===== RESPONSIVE ===== */
@media (max-width: 1120px) {
  .hero-band, .bento-7-5, .bento-5-7, .bento-6-6 { grid-template-columns: 1fr; }
  .telemetry-strip { grid-template-columns: repeat(2, 1fr); }
  .tele-cell:nth-child(2) { border-right: none; }
  .tele-cell:nth-child(1), .tele-cell:nth-child(2) { border-bottom: 1px solid var(--border); }
  .arch-readout { grid-template-columns: 1fr; }
  .gem-grid { grid-template-columns: 1fr; }
  .ablation-grid { grid-template-columns: 1fr; }
}
@media (max-width: 720px) {
  .rail {
    top: auto; right: 0; bottom: 0; left: 0;
    width: 100%; height: 58px;
    flex-direction: row;
    justify-content: space-around;
    border-right: none;
    border-top: 1px solid var(--border);
    padding: 0 10px;
  }
  .rail-brand, .rail-foot, .rail-btn .tip { display: none; }
  .rail-nav { flex-direction: row; justify-content: space-around; width: 100%; }
  .rail-btn.active::before { display: none; }
  .stage { margin-left: 0; margin-bottom: 64px; }
  .masthead { padding: 0 14px; }
  .cmd-trigger { min-width: auto; }
  .viewport { padding: 16px 14px 36px; }
  .slider-grid { grid-template-columns: 1fr; }
}
</style>
</head>
<body>
<div class="app-shell">
  <!-- LEFT TACTICAL RAIL -->
  <aside class="rail" aria-label="Primary Navigation">
    <div class="rail-brand" onclick="switchView('briefing')" title="PITCH//INTEL Home">PI</div>
    <nav class="rail-nav">
      <button class="rail-btn active" data-view="briefing" onclick="switchView('briefing')" aria-label="Executive Briefing">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="3" width="8" height="5" rx="1.5"/><rect x="13" y="10" width="8" height="11" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/></svg>
        <span class="tip">01 / Briefing</span>
      </button>
      <button class="rail-btn" data-view="scout" onclick="switchView('scout')" aria-label="Scouting Pitch & Dossier">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.35-4.35"/><path d="M11 8v6M8 11h6"/></svg>
        <span class="tip">02 / Scouting Lab</span>
      </button>
      <button class="rail-btn" data-view="audit" onclick="switchView('audit')" aria-label="Model Audit & Stress Lab">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M3 3v18h18"/><path d="M7 15l4-5 4 3 5-7"/></svg>
        <span class="tip">03 / Model Audit</span>
      </button>
      <button class="rail-btn" data-view="simulator" onclick="switchView('simulator')" aria-label="What-If Scouting Simulator">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M2 14h4M10 8h4M18 16h4"/></svg>
        <span class="tip">04 / What-If Engine</span>
      </button>
      <button class="rail-btn" data-view="shortlist" onclick="switchView('shortlist')" aria-label="Recruitment Shortlists">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>
        <span class="tip">05 / Shortlists</span>
      </button>
    </nav>
    <div class="rail-foot">
      <button class="rail-btn" onclick="openCmd()" aria-label="Quick Search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <span class="tip">Quick Scout (⌘K)</span>
      </button>
      <button class="rail-btn" onclick="toggleTheme()" aria-label="Switch Theme">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>
        <span class="tip">Broadsheet / Obsidian</span>
      </button>
    </div>
  </aside>

  <!-- MAIN STAGE -->
  <div class="stage">
    <header class="masthead">
      <div class="mast-left">
        <div class="mast-wordmark">PITCH<span>//</span>INTEL</div>
        <span class="mast-sep">/</span>
        <div class="mast-crumb" id="mast-crumb">01 · Executive Briefing</div>
        <span class="live-pill"><span class="live-dot"></span><span id="mast-cohort">2,349 PLAYERS · TOP 5</span></span>
      </div>
      <div class="mast-right">
        <button class="cmd-trigger" onclick="openCmd()">
          <span>Scout any player or club…</span>
          <span class="kbd">⌘K</span>
        </button>
        <button class="theme-pill" id="theme-btn" onclick="toggleTheme()">BROADSHEET</button>
      </div>
    </header>

    <main class="viewport">
      <!-- ==================== VIEW 1: EXECUTIVE BRIEFING ==================== -->
      <section class="view active" id="view-briefing">
        <div class="hero-band">
          <div>
            <div class="eyebrow">EUROPE TOP-5 LEAGUES · SEASON 2025–2026 · RUAS CSE431A</div>
            <h1 class="hero-title">Expected Threat, <em>Decoded.</em></h1>
            <p class="hero-sub">Ridge-regularized attacking output modeling and unsupervised K-Means++ tactical profiling across 2,349 vetted outfield players.</p>
          </div>
          <div class="telemetry-strip">
            <div class="tele-cell">
              <div class="tele-label">5-Fold CV R²</div>
              <div class="tele-val lime" id="kpi-r2">0.871</div>
              <div class="tele-meta"><span>Test 0.856</span><span class="mono">±0.017</span></div>
              <div class="tele-bar"><i style="width:87.1%"></i></div>
            </div>
            <div class="tele-cell">
              <div class="tele-label">Test RMSE</div>
              <div class="tele-val cyan" id="kpi-rmse">0.097</div>
              <div class="tele-meta"><span>-62.1% vs Mean</span><span class="mono">MAE 0.078</span></div>
              <div class="tele-bar"><i style="width:62.1%;background:var(--cyan)"></i></div>
            </div>
            <div class="tele-cell">
              <div class="tele-label">xG + xAG Share</div>
              <div class="tele-val" id="kpi-xg">67.8%</div>
              <div class="tele-meta"><span>Chance Quality</span><span class="mono">9 Drivers</span></div>
              <div class="tele-bar"><i style="width:67.8%;background:var(--amber)"></i></div>
            </div>
            <div class="tele-cell">
              <div class="tele-label">Clean Cohort</div>
              <div class="tele-val" id="kpi-n">2,349</div>
              <div class="tele-meta"><span>600 FW · 882 MF</span><span class="mono">867 DF</span></div>
              <div class="tele-bar"><i style="width:82.3%;background:var(--violet)"></i></div>
            </div>
          </div>
        </div>

        <div class="bento-7-5">
          <!-- Interactive Tactical Pitch -->
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">UNSUPERVISED K-MEANS++ (k = 4 · SILHOUETTE 0.17)</div>
                <div class="panel-title">Interactive Tactical Role Map</div>
                <div class="panel-sub">Click any pitch zone to inspect its centroid telemetry and jump straight to matching players.</div>
              </div>
              <span class="tag lime">CLICK ZONES</span>
            </div>
            <div class="pitch-wrap">
              <svg class="pitch-svg" viewBox="0 0 680 340" xmlns="http://www.w3.org/2000/svg" id="tactical-pitch">
                <defs>
                  <radialGradient id="floodlight" cx="50%" cy="50%" r="65%">
                    <stop offset="0%" stop-color="#c8ff3e" stop-opacity="0.09"/>
                    <stop offset="100%" stop-color="#090b0a" stop-opacity="0"/>
                  </radialGradient>
                </defs>
                <!-- Mowed grass stripes -->
                <rect x="0" y="0" width="680" height="340" fill="url(#floodlight)"/>
                <g fill="var(--pitch-stripe)">
                  <rect x="30" y="18" width="62" height="304"/>
                  <rect x="154" y="18" width="62" height="304"/>
                  <rect x="278" y="18" width="62" height="304"/>
                  <rect x="402" y="18" width="62" height="304"/>
                  <rect x="526" y="18" width="62" height="304"/>
                </g>
                <!-- Pitch Markings -->
                <g fill="none" stroke="var(--pitch-line)" stroke-width="1.4">
                  <rect x="30" y="18" width="620" height="304" rx="2"/>
                  <line x1="340" y1="18" x2="340" y2="322"/>
                  <circle cx="340" cy="170" r="46"/>
                  <circle cx="340" cy="170" r="2.5" fill="var(--pitch-line)"/>
                  <!-- Left Box -->
                  <rect x="30" y="78" width="96" height="184"/>
                  <rect x="30" y="122" width="34" height="96"/>
                  <path d="M126 130 A44 44 0 0 1 126 210"/>
                  <!-- Right Box -->
                  <rect x="554" y="78" width="96" height="184"/>
                  <rect x="616" y="122" width="34" height="96"/>
                  <path d="M554 130 A44 44 0 0 0 554 210"/>
                </g>
                <!-- Attack Direction Arrow -->
                <text x="340" y="335" text-anchor="middle" fill="rgba(243,242,236,0.35)" font-family="JetBrains Mono, monospace" font-size="9" letter-spacing="2">BUILD-UP &amp; REST DEFENSE ──────────▶ FINAL THIRD &amp; BOX ENTRY</text>
                <!-- Archetype Nodes injected by JS -->
                <g id="pitch-nodes"></g>
              </svg>
            </div>
            <div class="arch-readout" id="arch-readout"></div>
          </div>

          <!-- Switchable Chart Studio -->
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker" id="studio-kicker">L2 REGULARIZED · α = 15</div>
                <div class="panel-title" id="studio-title">Ridge Feature Importance</div>
                <div class="panel-sub" id="studio-sub">Normalized standardized |β| share driving G+A/90.</div>
              </div>
              <div class="seg">
                <button class="active" id="btn-studio-weights" onclick="setStudioMode('weights')">Weights</button>
                <button id="btn-studio-pos" onclick="setStudioMode('pos')">Positional</button>
              </div>
            </div>
            <div class="chart-h-340">
              <canvas id="chart-studio"></canvas>
            </div>
            <div style="margin-top:12px;padding-top:10px;border-top:1px solid var(--border);font-size:12px;color:var(--text-2);" id="studio-note">
              <strong style="color:var(--lime)">67.8%</strong> of repeatable attacking output comes from chance quality (<span class="mono">xG/90</span> + <span class="mono">xAG/90</span>); <span class="mono">Age</span> carries a mild negative slope (<span class="mono">β = -0.020</span>).
            </div>
          </div>
        </div>

        <div class="bento-5-7">
          <!-- Cleaning Funnel -->
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">LEAK-FREE PREPROCESSING</div>
                <div class="panel-title">5-Stage Data Pipeline</div>
                <div class="panel-sub">Raw FBref Top-5 ingestion to vetted outfield matrix.</div>
              </div>
              <span class="tag cyan">0 NULLS LEFT</span>
            </div>
            <div class="funnel-list" id="funnel-list"></div>
          </div>

          <!-- Spotlight Gems -->
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">RECRUITMENT RADAR · CLICK ANY PLAYER</div>
                <div class="panel-title" id="gem-title">Undervalued High-xG Targets</div>
                <div class="panel-sub" id="gem-sub">High expected threat currently underperforming actual G+A/90 (prime buy-low regression candidates).</div>
              </div>
              <div class="seg">
                <button class="active" id="gem-tab-under" onclick="renderGems('under')">Buy-Low</button>
                <button id="gem-tab-over" onclick="renderGems('over')">Clinical</button>
                <button id="gem-tab-u21" onclick="renderGems('u21')">U21 Gems</button>
              </div>
            </div>
            <div class="gem-grid" id="gem-grid"></div>
          </div>
        </div>
      </section>

      <!-- ==================== VIEW 2: SCOUTING LAB ==================== -->
      <section class="view" id="view-scout">
        <div class="filter-dock">
          <input class="input" id="scout-search" type="text" placeholder="Filter player or club…" oninput="updateScout()" />
          <div class="seg" id="scout-pos-seg">
            <button class="active" onclick="setScoutPos('ALL', this)">ALL</button>
            <button onclick="setScoutPos('FW', this)">FW</button>
            <button onclick="setScoutPos('MF', this)">MF</button>
            <button onclick="setScoutPos('DF', this)">DF</button>
          </div>
          <select class="select" id="scout-league" onchange="updateScout()"><option value="ALL">All Top-5 Leagues</option></select>
          <select class="select" id="scout-arch" onchange="updateScout()"><option value="ALL">All 4 Archetypes</option></select>
          <div class="seg" style="margin-left:auto">
            <button class="active" id="smode-fit" onclick="setScatterMode('fit', this)">Actual vs Pred</button>
            <button id="smode-res" onclick="setScatterMode('res', this)">Value Residual</button>
            <button id="smode-tac" onclick="setScatterMode('tac', this)">xG vs PrgP</button>
          </div>
        </div>

        <div class="bento-7-5">
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker" id="scatter-kicker">2,349 OUTFIELD PLAYERS · CLICK ANY DOT</div>
                <div class="panel-title" id="scatter-title">Actual vs. Ridge Predicted G+A/90</div>
                <div class="panel-sub" id="scatter-sub">Points above the diagonal overperform chance quality; points below represent buy-low regression value.</div>
              </div>
              <span class="tag lime" id="scatter-count">2,349 SHOWN</span>
            </div>
            <div class="chart-h-420">
              <canvas id="chart-scatter"></canvas>
            </div>
          </div>

          <div class="panel" id="dossier-panel">
            <div class="dossier-head">
              <div>
                <div class="eyebrow" style="margin-bottom:4px" id="dos-arch">ELITE ATTACKING FORWARD</div>
                <div class="dossier-name" id="dos-name">—</div>
                <div class="dossier-sub" id="dos-sub">—</div>
              </div>
              <span class="tag lime" id="dos-pos">FW</span>
            </div>

            <div class="dossier-trio">
              <div class="trio-box"><span>Actual G+A/90</span><strong id="dos-ga">—</strong></div>
              <div class="trio-box"><span>Ridge Pred</span><strong id="dos-pred" style="color:var(--cyan)">—</strong></div>
              <div class="trio-box"><span>Residual</span><strong id="dos-res">—</strong></div>
            </div>

            <div class="compare-bar">
              <span class="mono" style="font-size:10px;text-transform:uppercase;color:var(--coral)">VS</span>
              <select class="select" id="compare-select" onchange="renderDossier()" style="padding:4px 8px;font-size:11.5px">
                <option value="">Overlay comparison player on Radar…</option>
              </select>
            </div>

            <div class="chart-h-230">
              <canvas id="chart-radar"></canvas>
            </div>

            <div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center">
              <span class="panel-kicker" style="margin:0">POSITIONAL PERCENTILES (VS SAME POSITION)</span>
              <span class="mono" style="font-size:10px;color:var(--text-3)">1–99TH PCT</span>
            </div>
            <div class="pct-list" id="dos-pcts"></div>
          </div>
        </div>
      </section>

      <!-- ==================== VIEW 3: MODEL AUDIT ==================== -->
      <section class="view" id="view-audit">
        <div class="ablation-grid" id="ablation-grid"></div>

        <div class="bento-6-6">
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">CROSS-VALIDATION STABILITY</div>
                <div class="panel-title">5-Fold CV R² Distribution</div>
                <div class="panel-sub">Mean 0.871 ± 0.017 across stratified folds — zero variance spike.</div>
              </div>
              <span class="tag lime">CV R² 0.871</span>
            </div>
            <div class="chart-h-280"><canvas id="chart-cv"></canvas></div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">REGULARIZATION SENSITIVITY</div>
                <div class="panel-title">Ridge α Hyperparameter Sweep</div>
                <div class="panel-sub">CV R² vs RMSE from unregularized OLS (α = 0) to strong L2 shrinkage (α = 100).</div>
              </div>
              <span class="tag cyan">OPTIMAL α = 15</span>
            </div>
            <div class="chart-h-280"><canvas id="chart-alpha"></canvas></div>
          </div>
        </div>

        <div class="bento-7-5">
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">ROBUSTNESS STRESS-TEST</div>
                <div class="panel-title">Cohort &amp; Outlier Sensitivity Matrix</div>
                <div class="panel-sub">Model stability across minute cutoffs, positional subsets, and outlier trimming.</div>
              </div>
            </div>
            <div class="table-wrap" style="border:none">
              <table>
                <thead>
                  <tr><th>Scenario</th><th>Sample (n)</th><th>CV R²</th><th>CV RMSE</th><th>Stability</th></tr>
                </thead>
                <tbody id="sens-tbody"></tbody>
              </table>
            </div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">EXTREME VALUE DIAGNOSTICS</div>
                <div class="panel-title">Tukey IQR &amp; Z-Score Fences</div>
                <div class="panel-sub">Right-skewed G+A/90 tail captured without distorting Ridge weights.</div>
              </div>
            </div>
            <div id="outlier-box" style="display:flex;flex-direction:column;gap:12px;margin-top:4px"></div>
          </div>
        </div>
      </section>

      <!-- ==================== VIEW 4: WHAT-IF ENGINE ==================== -->
      <section class="view" id="view-simulator">
        <div class="filter-dock" style="justify-content:space-between">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <span class="panel-kicker" style="margin:0;margin-right:4px">TACTICAL PRESETS</span>
            <button class="btn-ghost" onclick="applyPreset('striker')">Elite #9 Striker</button>
            <button class="btn-ghost" onclick="applyPreset('creator')">Creative #10</button>
            <button class="btn-ghost" onclick="applyPreset('b2b')">Box-to-Box #8</button>
            <button class="btn-ghost" onclick="applyPreset('cb')">Ball-Playing CB</button>
            <button class="btn-ghost" onclick="applyPreset('avg')">League Average</button>
          </div>
          <span class="tag lime">LIVE RIDGE ENGINE · α = 15</span>
        </div>

        <div class="bento-6-6">
          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">FEATURE VECTOR INPUTS</div>
                <div class="panel-title">Adjust Per-90 Performance Profile</div>
                <div class="panel-sub">Move any slider to recalculate predicted G+A/90 and real-world player twins instantly.</div>
              </div>
            </div>
            <div class="slider-grid" id="slider-grid"></div>
          </div>

          <div class="panel">
            <div class="panel-head">
              <div>
                <div class="panel-kicker">REAL-TIME MODEL OUTPUT</div>
                <div class="panel-title">Predicted Output &amp; Nearest Twins</div>
                <div class="panel-sub">Semicircular telemetry gauge + Euclidean distance search across all 2,349 players.</div>
              </div>
              <span class="tag lime" id="sim-tier">UCL STARTER</span>
            </div>

            <div class="gauge-box">
              <svg viewBox="0 0 280 155" width="270" height="150">
                <path d="M 30 135 A 110 110 0 0 1 250 135" fill="none" stroke="var(--surface-3)" stroke-width="14" stroke-linecap="round"/>
                <path id="gauge-arc" d="M 30 135 A 110 110 0 0 1 250 135" fill="none" stroke="var(--lime)" stroke-width="14" stroke-linecap="round" stroke-dasharray="345.6" stroke-dashoffset="180" style="transition:stroke-dashoffset 0.28s ease, stroke 0.25s ease"/>
                <text x="140" y="102" text-anchor="middle" fill="var(--text)" font-family="JetBrains Mono, monospace" font-size="36" font-weight="600" id="gauge-val">0.52</text>
                <text x="140" y="124" text-anchor="middle" fill="var(--text-3)" font-family="JetBrains Mono, monospace" font-size="10" letter-spacing="1.5">PREDICTED G+A / 90</text>
                <text x="140" y="144" text-anchor="middle" fill="var(--lime)" font-family="JetBrains Mono, monospace" font-size="11" id="gauge-pct">78th Percentile</text>
              </svg>
            </div>

            <div style="margin-top:6px;padding-top:12px;border-top:1px solid var(--border)">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
                <span class="panel-kicker" style="margin:0">NEAREST REAL-WORLD TWINS (CLICK TO SCOUT)</span>
                <span class="mono" style="font-size:10px;color:var(--text-3)">Z-EUCLIDEAN</span>
              </div>
              <div class="twin-list" id="twin-list"></div>
            </div>
          </div>
        </div>
      </section>

      <!-- ==================== VIEW 5: SHORTLIST STUDIO ==================== -->
      <section class="view" id="view-shortlist">
        <div class="filter-dock">
          <div class="seg" id="shortlist-presets">
            <button class="active" onclick="setShortlistPreset('all', this)">All</button>
            <button onclick="setShortlistPreset('gems', this)">Buy-Low Gems</button>
            <button onclick="setShortlistPreset('clinical', this)">Clinical</button>
            <button onclick="setShortlistPreset('u21', this)">U21 Wonderkids</button>
            <button onclick="setShortlistPreset('creators', this)">Elite Creators</button>
            <button onclick="setShortlistPreset('outliers', this)">IQR Outliers</button>
          </div>
          <input class="input" id="sl-search" type="text" placeholder="Search player, squad, league…" oninput="renderShortlist()" style="min-width:190px" />
          <select class="select" id="sl-pos" onchange="renderShortlist()">
            <option value="ALL">All Pos</option><option value="FW">FW</option><option value="MF">MF</option><option value="DF">DF</option>
          </select>
          <button class="btn-lime" style="margin-left:auto" onclick="exportCSV()">Export CSV ↓</button>
        </div>

        <div class="panel" style="padding:0;overflow:hidden">
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--border)">
            <span class="mono" style="font-size:11px;color:var(--text-2)" id="sl-count">Showing 100 of 2,349 players · Click any row to open Dossier</span>
            <span class="mono" style="font-size:10.5px;color:var(--text-3)">SORTABLE COLUMNS</span>
          </div>
          <div class="table-wrap" style="border:none;border-radius:0;max-height:560px">
            <table>
              <thead>
                <tr>
                  <th onclick="sortShortlist('n')">Player</th>
                  <th onclick="sortShortlist('s')">Club</th>
                  <th onclick="sortShortlist('l')">League</th>
                  <th onclick="sortShortlist('p')">Pos</th>
                  <th onclick="sortShortlist('age')">Age</th>
                  <th onclick="sortShortlist('min')">Min</th>
                  <th onclick="sortShortlist('ga')">G+A/90</th>
                  <th onclick="sortShortlist('pred')">Pred</th>
                  <th onclick="sortShortlist('res')">Residual</th>
                  <th onclick="sortShortlist('xg')">xG/90</th>
                  <th onclick="sortShortlist('xag')">xAG/90</th>
                  <th onclick="sortShortlist('prgp')">PrgP</th>
                </tr>
              </thead>
              <tbody id="sl-tbody"></tbody>
            </table>
          </div>
        </div>
      </section>

      <footer class="site-foot">
        <div>PITCH//INTEL · RUAS CSE431A Data Analytics · M. S. Ramaiah University of Applied Sciences, Bengaluru</div>
        <div id="foot-team">Team: Mohammed Zeeshan K S (23ETME005011) · Athul Krishna · Amogha B R · Harshith · Harry</div>
      </footer>
    </main>
  </div>
</div>

<!-- COMMAND PALETTE MODAL -->
<div class="cmd-backdrop" id="cmd-backdrop" onclick="if(event.target===this)closeCmd()">
  <div class="cmd-modal">
    <div class="cmd-input-wrap">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
      <input class="cmd-input" id="cmd-input" type="text" placeholder="Type a player name, club, or league…" oninput="renderCmdResults()" />
      <span class="kbd">ESC</span>
    </div>
    <div class="cmd-results" id="cmd-results"></div>
  </div>
</div>

<script>
const DATA = __DASHBOARD_DATA__;
const PLAYERS = DATA.players;

// ===== GLOBAL STATE =====
let currentView = 'briefing';
let studioMode = 'weights';
let selectedArchIdx = 0;
let scoutPos = 'ALL';
let scatterMode = 'fit';
let selectedPlayer = [...PLAYERS].sort((a, b) => b.ga - a.ga)[0];
let slPreset = 'all';
let slSortKey = 'ga';
let slSortDir = -1;
let charts = {};

const ARCH_COLORS = ['#c8ff3e', '#38e8ff', '#ffb648', '#ff5757'];
const ARCH_POSITIONS = [
  { x: 545, y: 170, zone: 'FINAL THIRD' },
  { x: 405, y: 105, zone: 'HALF-SPACES' },
  { x: 315, y: 230, zone: 'ENGINE ROOM' },
  { x: 165, y: 170, zone: 'BACK LINE' }
];

// ===== COMPUTE FEATURE STATS & POSITIONAL PERCENTILES =====
const FEAT_SPEC = [
  { key: 'xg', label: 'xG / 90', fname: 'xG/90', min: 0, max: 1.1, step: 0.01 },
  { key: 'xag', label: 'xAG / 90', fname: 'xAG/90', min: 0, max: 0.8, step: 0.01 },
  { key: 'sot', label: 'Shots on Target / 90', fname: 'SoT/90', min: 0, max: 3.5, step: 0.05 },
  { key: 'prgc', label: 'Prog. Carries / 90', fname: 'PrgC/90', min: 0, max: 7.5, step: 0.1 },
  { key: 'prgp', label: 'Prog. Passes / 90', fname: 'PrgP/90', min: 0, max: 12.0, step: 0.1 },
  { key: 'age', label: 'Player Age', fname: 'Age', min: 17, max: 38, step: 1 },
  { key: 'kp', label: 'Key Passes / 90', fname: 'KP/90', min: 0, max: 4.5, step: 0.05 },
  { key: 'def', label: 'Tackles + Int / 90', fname: 'Tkl+Int/90', min: 0, max: 7.5, step: 0.1 },
  { key: 'cmp', label: 'Pass Completion %', fname: 'Cmp%', min: 55, max: 96, step: 0.5 }
];

const FEAT_STATS = {};
const MEAN_GA = PLAYERS.reduce((s, p) => s + p.ga, 0) / PLAYERS.length;
const BETA_MAP = {};
DATA.feature_weights.forEach(w => { BETA_MAP[w.feature] = w.beta; });

FEAT_SPEC.forEach(f => {
  const vals = PLAYERS.map(p => p[f.key]);
  const mean = vals.reduce((a, b) => a + b, 0) / vals.length;
  const std = Math.sqrt(vals.reduce((a, b) => a + (b - mean) ** 2, 0) / vals.length) || 1;
  FEAT_STATS[f.key] = { mean, std, beta: BETA_MAP[f.fname] || 0 };
});

const POS_POOLS = { FW: [], MF: [], DF: [] };
PLAYERS.forEach(p => { if (POS_POOLS[p.p]) POS_POOLS[p.p].push(p); });
const ALL_GA_SORTED = PLAYERS.map(p => p.ga).sort((a, b) => a - b);

function percentileInPool(val, pool, key) {
  let below = 0;
  for (let i = 0; i < pool.length; i++) if (pool[i][key] <= val) below++;
  return Math.max(1, Math.min(99, Math.round((below / pool.length) * 100)));
}

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

// ===== NAVIGATION & THEME =====
const CRUMBS = {
  briefing: '01 · Executive Briefing',
  scout: '02 · Scouting Lab & Head-to-Head Dossier',
  audit: '03 · Model Audit & Stress Lab',
  simulator: '04 · What-If Scouting Engine',
  shortlist: '05 · Recruitment Shortlists & CSV Studio'
};

function switchView(view) {
  currentView = view;
  document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + view));
  document.querySelectorAll('.rail-btn[data-view]').forEach(b => b.classList.toggle('active', b.dataset.view === view));
  document.getElementById('mast-crumb').textContent = CRUMBS[view] || view;
  if (view === 'scout') { updateScout(); renderDossier(); }
  if (view === 'audit') { renderAuditCharts(); }
  if (view === 'simulator') { runSimulator(); }
  if (view === 'shortlist') { renderShortlist(); }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function toggleTheme() {
  const html = document.documentElement;
  const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  html.setAttribute('data-theme', next);
  document.getElementById('theme-btn').textContent = next === 'dark' ? 'BROADSHEET' : 'OBSIDIAN';
  renderStudioChart();
  if (currentView === 'scout') { updateScout(); renderDossier(); }
  if (currentView === 'audit') { renderAuditCharts(); }
}

// ===== VIEW 1: TACTICAL PITCH, STUDIO CHART, FUNNEL, GEMS =====
function renderPitch() {
  const g = document.getElementById('pitch-nodes');
  const archs = DATA.clustering.archetypes;
  // Sort archetypes by mean_ga90 descending so attackers sit furthest right
  const sorted = archs.map((a, idx) => ({ ...a, origIdx: idx })).sort((a, b) => b.mean_ga90 - a.mean_ga90);
  g.innerHTML = sorted.map((a, i) => {
    const pos = ARCH_POSITIONS[i] || { x: 340, y: 170, zone: 'ZONE' };
    const col = ARCH_COLORS[i % ARCH_COLORS.length];
    const active = i === selectedArchIdx;
    const r = Math.max(22, Math.min(34, 16 + Math.sqrt(a.count) * 0.6));
    return `
      <g class="pitch-node" onclick="selectArch(${i})" transform="translate(${pos.x},${pos.y})">
        ${active ? `<circle class="pulse" r="${r + 8}" fill="none" stroke="${col}" stroke-width="2"/>` : ''}
        <circle r="${r}" fill="${col}" fill-opacity="${active ? '0.26' : '0.13'}" stroke="${col}" stroke-width="${active ? '2.5' : '1.5'}"/>
        <text y="-2" text-anchor="middle" fill="#f3f2ec" font-family="JetBrains Mono, monospace" font-size="13" font-weight="600">${a.mean_ga90.toFixed(2)}</text>
        <text y="11" text-anchor="middle" fill="${col}" font-family="JetBrains Mono, monospace" font-size="8.5">n=${a.count}</text>
        <rect x="-66" y="${r + 7}" width="132" height="19" rx="4" fill="rgba(9,11,10,0.84)" stroke="${active ? col : 'rgba(255,255,255,0.16)'}" stroke-width="1"/>
        <text y="${r + 20}" text-anchor="middle" fill="#f3f2ec" font-family="Inter, sans-serif" font-size="9.5" font-weight="600">${a.archetype.length > 21 ? a.archetype.slice(0, 20) + '…' : a.archetype}</text>
      </g>`;
  }).join('');

  const cur = sorted[selectedArchIdx];
  const col = ARCH_COLORS[selectedArchIdx % ARCH_COLORS.length];
  document.getElementById('arch-readout').innerHTML = `
    <div>
      <div class="mono" style="font-size:10px;color:${col};letter-spacing:0.08em">SELECTED ARCHETYPE · ${((cur.count / PLAYERS.length) * 100).toFixed(1)}% OF COHORT</div>
      <div style="font-size:15px;font-weight:700;margin-top:2px">${cur.archetype}</div>
    </div>
    <div class="arch-metrics">
      <div class="arch-m"><span>G+A/90</span><strong style="color:${col}">${cur.mean_ga90.toFixed(2)}</strong></div>
      <div class="arch-m"><span>xG/90</span><strong>${cur.mean_xg90.toFixed(2)}</strong></div>
      <div class="arch-m"><span>xAG/90</span><strong>${cur.mean_xag90.toFixed(2)}</strong></div>
      <div class="arch-m"><span>PrgP/90</span><strong>${cur.mean_prgp90.toFixed(1)}</strong></div>
      <div class="arch-m"><span>Cmp%</span><strong>${cur.mean_cmp_pct.toFixed(1)}%</strong></div>
    </div>
    <button class="btn-lime" onclick="scoutArchetype('${cur.archetype.replace(/'/g, "\\'")}')">Scout Role →</button>
  `;
}

function selectArch(i) {
  selectedArchIdx = i;
  renderPitch();
}

function scoutArchetype(name) {
  document.getElementById('scout-arch').value = name;
  switchView('scout');
}

function setStudioMode(mode) {
  studioMode = mode;
  document.getElementById('btn-studio-weights').classList.toggle('active', mode === 'weights');
  document.getElementById('btn-studio-pos').classList.toggle('active', mode === 'pos');
  renderStudioChart();
}

function renderStudioChart() {
  const ctx = document.getElementById('chart-studio').getContext('2d');
  if (charts.studio) charts.studio.destroy();
  const txt = cssVar('--text-2');
  const grid = cssVar('--border');
  const lime = cssVar('--lime');
  const cyan = cssVar('--cyan');
  const coral = cssVar('--coral');
  const amber = cssVar('--amber');

  if (studioMode === 'weights') {
    document.getElementById('studio-kicker').textContent = 'L2 REGULARIZED · α = 15';
    document.getElementById('studio-title').textContent = 'Ridge Feature Importance';
    document.getElementById('studio-sub').textContent = 'Relative standardized |β| share driving G+A/90 (coral = negative slope).';
    document.getElementById('studio-note').innerHTML = `<strong style="color:var(--lime)">67.8%</strong> of repeatable attacking output comes from chance quality (<span class="mono">xG/90</span> + <span class="mono">xAG/90</span>); <span class="mono">Age</span> carries a mild negative slope (<span class="mono">β = -0.020</span>).`;
    const fw = DATA.feature_weights;
    charts.studio = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: fw.map(d => d.feature),
        datasets: [{
          data: fw.map(d => d.weight_pct),
          backgroundColor: fw.map((d, i) => d.beta < 0 ? coral : (i === 0 ? lime : i === 1 ? cyan : i === 2 ? amber : 'rgba(165,175,169,0.45)')),
          borderRadius: 5,
          barThickness: 18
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
              label: c => {
                const item = fw[c.dataIndex];
                return ` Weight: ${item.weight_pct.toFixed(1)}%  |  β = ${item.beta > 0 ? '+' : ''}${item.beta.toFixed(4)}`;
              }
            }
          }
        },
        scales: {
          x: { grid: { color: grid }, ticks: { color: txt, callback: v => v + '%', font: { family: 'JetBrains Mono', size: 10 } } },
          y: { grid: { display: false }, ticks: { color: cssVar('--text'), font: { family: 'JetBrains Mono', size: 11 } } }
        }
      }
    });
  } else {
    document.getElementById('studio-kicker').textContent = 'STRATIFIED COHORT · FW / MF / DF';
    document.getElementById('studio-title').textContent = 'Positional Output Profile';
    document.getElementById('studio-sub').textContent = 'Per-90 attacking, progression (÷10), and defensive (÷10) averages.';
    document.getElementById('studio-note').innerHTML = `Forwards average <strong style="color:var(--lime)">3.3×</strong> the G+A/90 of Defenders (<span class="mono">0.691</span> vs <span class="mono">0.210</span>), while Midfielders lead ball progression (<span class="mono">5.31 PrgP/90</span>).`;
    const pos = DATA.descriptive.positional;
    charts.studio = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: ['G+A/90', 'xG/90', 'xAG/90', 'PrgP÷10', 'Tkl+Int÷10'],
        datasets: [
          { label: 'FW (600)', data: [pos.FW.ga90, pos.FW.xg90, pos.FW.xag90, pos.FW.prgp90 / 10, pos.FW.tkl_int90 / 10], backgroundColor: lime, borderRadius: 4 },
          { label: 'MF (882)', data: [pos.MF.ga90, pos.MF.xg90, pos.MF.xag90, pos.MF.prgp90 / 10, pos.MF.tkl_int90 / 10], backgroundColor: cyan, borderRadius: 4 },
          { label: 'DF (867)', data: [pos.DF.ga90, pos.DF.xg90, pos.DF.xag90, pos.DF.prgp90 / 10, pos.DF.tkl_int90 / 10], backgroundColor: coral, borderRadius: 4 }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { labels: { color: txt, font: { family: 'JetBrains Mono', size: 10 }, boxWidth: 10 } } },
        scales: {
          x: { grid: { display: false }, ticks: { color: txt, font: { family: 'JetBrains Mono', size: 10 } } },
          y: { grid: { color: grid }, ticks: { color: txt, font: { family: 'JetBrains Mono', size: 10 } } }
        }
      }
    });
  }
}

function renderFunnel() {
  const c = DATA.cleaning;
  const stages = [
    { label: '1. Raw FBref Top-5 Ingestion', val: c.raw_rows, pct: 100, col: 'var(--cyan)', note: '5 leagues' },
    { label: '2. Deduplicated Unique Players', val: c.unique_players, pct: (c.unique_players / c.raw_rows) * 100, col: 'var(--violet)', note: `-${c.duplicates_removed} dupes` },
    { label: '3. Outfield Filter (Excl. GK)', val: c.unique_players - c.goalkeepers_excluded, pct: ((c.unique_players - c.goalkeepers_excluded) / c.raw_rows) * 100, col: 'var(--amber)', note: `-${c.goalkeepers_excluded} GKs` },
    { label: '4. Min-Minutes & Median Impute', val: c.clean_players, pct: (c.clean_players / c.raw_rows) * 100, col: 'var(--lime)', note: `-${c.low_minute_excluded} low min · ${c.nulls_imputed} imputed` }
  ];
  document.getElementById('funnel-list').innerHTML = stages.map(s => `
    <div class="funnel-row">
      <div class="funnel-top">
        <span>${s.label} <span class="mono" style="font-size:10px;color:var(--text-3)">(${s.note})</span></span>
        <strong>${s.val.toLocaleString()}</strong>
      </div>
      <div class="funnel-track"><div class="funnel-fill" style="width:${s.pct.toFixed(1)}%;background:${s.col}"></div></div>
    </div>
  `).join('');
}

function renderGems(mode) {
  ['under', 'over', 'u21'].forEach(m => document.getElementById('gem-tab-' + m).classList.toggle('active', m === mode));
  let list = [];
  if (mode === 'under') {
    document.getElementById('gem-title').textContent = 'Undervalued High-xG Targets';
    document.getElementById('gem-sub').textContent = 'High expected threat underperforming actual G+A/90 (prime buy-low regression candidates).';
    list = PLAYERS.filter(p => p.min >= 900 && p.xg >= 0.25 && p.res < -0.05).sort((a, b) => a.res - b.res).slice(0, 3);
  } else if (mode === 'over') {
    document.getElementById('gem-title').textContent = 'Clinical Overperformers';
    document.getElementById('gem-sub').textContent = 'Highest positive residual above Ridge expectation (elite finishing or hot streak).';
    list = PLAYERS.filter(p => p.min >= 900).sort((a, b) => b.res - a.res).slice(0, 3);
  } else {
    document.getElementById('gem-title').textContent = 'U21 Breakout Wonderkids';
    document.getElementById('gem-sub').textContent = 'Age ≤ 21 with highest predicted G+A/90 across Europe’s Top-5 leagues.';
    list = PLAYERS.filter(p => p.age <= 21 && p.min >= 600).sort((a, b) => b.pred - a.pred).slice(0, 3);
  }
  document.getElementById('gem-grid').innerHTML = list.map((p, i) => `
    <div class="gem-card" onclick="openPlayerDossier('${p.id}')">
      <div class="gem-rank"><span>#0${i + 1} · ${p.p} · AGE ${p.age}</span><span class="tag ${p.res >= 0 ? 'lime' : 'coral'}">${p.res >= 0 ? '+' : ''}${p.res.toFixed(2)}</span></div>
      <div>
        <div class="gem-name">${p.n}</div>
        <div class="gem-club">${p.s} · ${p.l}</div>
      </div>
      <div class="gem-stats">
        <div><span>G+A/90</span><strong>${p.ga.toFixed(2)}</strong></div>
        <div><span>PRED</span><strong style="color:var(--cyan)">${p.pred.toFixed(2)}</strong></div>
        <div><span>xG/90</span><strong style="color:var(--lime)">${p.xg.toFixed(2)}</strong></div>
      </div>
    </div>
  `).join('');
}

function openPlayerDossier(id) {
  const found = PLAYERS.find(p => String(p.id) === String(id));
  if (found) {
    selectedPlayer = found;
    switchView('scout');
  }
}

// ===== VIEW 2: SCOUTING LAB & DOSSIER =====
function populateScoutControls() {
  const leagues = [...new Set(PLAYERS.map(p => p.l))].sort();
  const lSel = document.getElementById('scout-league');
  leagues.forEach(l => lSel.insertAdjacentHTML('beforeend', `<option value="${l}">${l}</option>`));

  const archs = DATA.clustering.archetypes.map(a => a.archetype);
  const aSel = document.getElementById('scout-arch');
  archs.forEach(a => aSel.insertAdjacentHTML('beforeend', `<option value="${a}">${a}</option>`));

  const cSel = document.getElementById('compare-select');
  const topStars = [...PLAYERS].sort((a, b) => b.pred - a.pred).slice(0, 80);
  topStars.forEach(p => {
    cSel.insertAdjacentHTML('beforeend', `<option value="${p.id}">${p.n} (${p.s} · ${p.p})</option>`);
  });
}

function setScoutPos(pos, btn) {
  scoutPos = pos;
  document.querySelectorAll('#scout-pos-seg button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  updateScout();
}

function setScatterMode(mode, btn) {
  scatterMode = mode;
  ['smode-fit', 'smode-res', 'smode-tac'].forEach(id => document.getElementById(id).classList.remove('active'));
  btn.classList.add('active');
  updateScout();
}

function updateScout() {
  const q = document.getElementById('scout-search').value.trim().toLowerCase();
  const lg = document.getElementById('scout-league').value;
  const ar = document.getElementById('scout-arch').value;

  const filtered = PLAYERS.filter(p => {
    if (scoutPos !== 'ALL' && p.p !== scoutPos) return false;
    if (lg !== 'ALL' && p.l !== lg) return false;
    if (ar !== 'ALL' && p.arch !== ar) return false;
    if (q && !p.n.toLowerCase().includes(q) && !p.s.toLowerCase().includes(q)) return false;
    return true;
  });

  document.getElementById('scatter-count').textContent = `${filtered.length.toLocaleString()} SHOWN`;
  const titles = {
    fit: ['Actual vs. Ridge Predicted G+A/90', 'Points above the diagonal overperform chance quality; below = buy-low regression value.', 'Predicted G+A/90', 'Actual G+A/90'],
    res: ['Value Residual Finder (Predicted vs. Residual)', 'Bottom-right quadrant surfaces high-xG targets currently underperforming actual returns.', 'Predicted G+A/90', 'Residual (Actual - Pred)'],
    tac: ['Tactical Profile Map (xG/90 vs. Prog. Passes/90)', 'Separates box finishers (right) from deep-lying progressors (top).', 'xG / 90', 'Progressive Passes / 90']
  }[scatterMode];

  document.getElementById('scatter-title').textContent = titles[0];
  document.getElementById('scatter-sub').textContent = titles[1];

  const posColor = { FW: cssVar('--lime'), MF: cssVar('--cyan'), DF: cssVar('--coral') };
  const pts = filtered.map(p => ({
    x: scatterMode === 'tac' ? p.xg : p.pred,
    y: scatterMode === 'fit' ? p.ga : (scatterMode === 'res' ? p.res : p.prgp),
    p
  }));

  const ctx = document.getElementById('chart-scatter').getContext('2d');
  if (charts.scatter) charts.scatter.destroy();

  charts.scatter = new Chart(ctx, {
    type: 'scatter',
    data: {
      datasets: [{
        data: pts,
        pointBackgroundColor: pts.map(d => d.p.id === selectedPlayer.id ? '#ffffff' : posColor[d.p.p]),
        pointBorderColor: pts.map(d => d.p.id === selectedPlayer.id ? cssVar('--lime') : 'transparent'),
        pointBorderWidth: pts.map(d => d.p.id === selectedPlayer.id ? 3 : 0),
        pointRadius: pts.map(d => d.p.id === selectedPlayer.id ? 7 : 3.2),
        pointHoverRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      onClick: (_, els) => {
        if (els.length) {
          selectedPlayer = pts[els[0].index].p;
          renderDossier();
          updateScout();
        }
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: c => {
              const p = c.raw.p;
              return `${p.n} (${p.s}, ${p.p}) · G+A ${p.ga.toFixed(2)} | Pred ${p.pred.toFixed(2)} | Res ${p.res >= 0 ? '+' : ''}${p.res.toFixed(2)}`;
            }
          }
        }
      },
      scales: {
        x: { title: { display: true, text: titles[2], color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 } }, grid: { color: cssVar('--border') }, ticks: { color: cssVar('--text-3'), font: { family: 'JetBrains Mono', size: 10 } } },
        y: { title: { display: true, text: titles[3], color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 } }, grid: { color: cssVar('--border') }, ticks: { color: cssVar('--text-3'), font: { family: 'JetBrains Mono', size: 10 } } }
      }
    }
  });
}

function renderDossier() {
  const p = selectedPlayer;
  const cmpId = document.getElementById('compare-select').value;
  const cmp = cmpId ? PLAYERS.find(x => String(x.id) === String(cmpId)) : null;

  document.getElementById('dos-arch').textContent = p.arch.toUpperCase();
  document.getElementById('dos-name').textContent = p.n;
  document.getElementById('dos-sub').textContent = `${p.s} · ${p.l} · Age ${p.age} · ${p.min.toLocaleString()} min`;
  document.getElementById('dos-pos').textContent = p.p;
  document.getElementById('dos-ga').textContent = p.ga.toFixed(2);
  document.getElementById('dos-pred').textContent = p.pred.toFixed(2);
  const resEl = document.getElementById('dos-res');
  resEl.textContent = (p.res >= 0 ? '+' : '') + p.res.toFixed(2);
  resEl.style.color = p.res >= 0 ? cssVar('--lime') : cssVar('--coral');

  const pool = POS_POOLS[p.p] || PLAYERS;
  const radarKeys = [
    { k: 'xg', l: 'xG/90' }, { k: 'xag', l: 'xAG/90' }, { k: 'sot', l: 'SoT/90' },
    { k: 'prgp', l: 'PrgP/90' }, { k: 'prgc', l: 'PrgC/90' }, { k: 'def', l: 'Tkl+Int' }
  ];
  const pPcts = radarKeys.map(r => percentileInPool(p[r.k], pool, r.k));
  const datasets = [{
    label: p.n,
    data: pPcts,
    borderColor: cssVar('--lime'),
    backgroundColor: cssVar('--lime-dim'),
    borderWidth: 2,
    pointRadius: 3
  }];
  if (cmp) {
    const cmpPool = POS_POOLS[cmp.p] || PLAYERS;
    datasets.push({
      label: cmp.n,
      data: radarKeys.map(r => percentileInPool(cmp[r.k], cmpPool, r.k)),
      borderColor: cssVar('--coral'),
      backgroundColor: cssVar('--coral-dim'),
      borderWidth: 2,
      pointRadius: 3
    });
  }

  const ctx = document.getElementById('chart-radar').getContext('2d');
  if (charts.radar) charts.radar.destroy();
  charts.radar = new Chart(ctx, {
    type: 'radar',
    data: { labels: radarKeys.map(r => r.l), datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: Boolean(cmp), labels: { color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 }, boxWidth: 10 } } },
      scales: {
        r: {
          min: 0, max: 100,
          grid: { color: cssVar('--border') },
          angleLines: { color: cssVar('--border') },
          pointLabels: { color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 } },
          ticks: { display: false, stepSize: 25 }
        }
      }
    }
  });

  // FBref-style positional percentile bars
  const barMetrics = [
    { k: 'ga', l: 'G+A/90', fmt: v => v.toFixed(2) },
    { k: 'xg', l: 'xG/90', fmt: v => v.toFixed(2) },
    { k: 'xag', l: 'xAG/90', fmt: v => v.toFixed(2) },
    { k: 'sot', l: 'SoT/90', fmt: v => v.toFixed(2) },
    { k: 'prgp', l: 'PrgP/90', fmt: v => v.toFixed(1) },
    { k: 'prgc', l: 'PrgC/90', fmt: v => v.toFixed(1) },
    { k: 'def', l: 'Tkl+Int', fmt: v => v.toFixed(1) },
    { k: 'cmp', l: 'Cmp%', fmt: v => v.toFixed(1) + '%' }
  ];
  document.getElementById('dos-pcts').innerHTML = barMetrics.map(m => {
    const pct = percentileInPool(p[m.k], pool, m.k);
    const col = pct >= 80 ? cssVar('--lime') : pct >= 55 ? cssVar('--cyan') : pct >= 30 ? cssVar('--amber') : cssVar('--coral');
    return `
      <div class="pct-row">
        <span class="pct-label">${m.l}</span>
        <div class="pct-track"><div class="pct-bar" style="width:${pct}%;background:${col}"></div></div>
        <span class="pct-raw">${m.fmt(p[m.k])}</span>
        <span class="pct-num" style="background:${col}22;color:${col}">${pct}</span>
      </div>`;
  }).join('');
}

// ===== VIEW 3: MODEL AUDIT =====
function renderAuditStatic() {
  const b = DATA.benchmarks;
  document.getElementById('ablation-grid').innerHTML = `
    <div class="ablation-card">
      <div class="panel-kicker">01 · NAIVE BASELINE</div>
      <div style="font-size:15px;font-weight:700;margin-bottom:8px">Mean Predictor</div>
      <div class="mono" style="font-size:24px;font-weight:600;color:var(--text-2)">RMSE ${b.baseline.test.rmse.toFixed(3)}</div>
      <div style="font-size:11.5px;color:var(--text-3);margin-top:4px">Test R² ${b.baseline.test.r2.toFixed(3)} · MAE ${b.baseline.test.mae.toFixed(3)}</div>
    </div>
    <div class="ablation-card">
      <div class="panel-kicker">02 · UNREGULARIZED</div>
      <div style="font-size:15px;font-weight:700;margin-bottom:8px">Ordinary Least Squares</div>
      <div class="mono" style="font-size:24px;font-weight:600;color:var(--cyan)">RMSE ${b.ols.test.rmse.toFixed(3)}</div>
      <div style="font-size:11.5px;color:var(--text-2);margin-top:4px">Test R² ${b.ols.test.r2.toFixed(3)} · CV R² ${b.ols.cv_r2.toFixed(3)}</div>
    </div>
    <div class="ablation-card winner">
      <div class="panel-kicker" style="color:var(--lime)">03 · PRODUCTION MODEL (α = ${b.ridge.alpha})</div>
      <div style="font-size:15px;font-weight:700;margin-bottom:8px">L2 Ridge Regression</div>
      <div class="mono" style="font-size:24px;font-weight:600;color:var(--lime)">RMSE ${b.ridge.test.rmse.toFixed(3)}</div>
      <div style="font-size:11.5px;color:var(--text-2);margin-top:4px">CV R² ${b.ridge.cv_r2.toFixed(3)} (±${b.ridge.cv_std.toFixed(3)}) · -${b.ridge.rmse_reduction_pct.toFixed(1)}% vs Baseline</div>
    </div>
  `;

  document.getElementById('sens-tbody').innerHTML = DATA.sensitivity.map(s => `
    <tr>
      <td style="font-weight:600">${s.scenario}</td>
      <td class="mono">${s.n.toLocaleString()}</td>
      <td class="mono" style="color:var(--lime)">${s.cv_r2.toFixed(3)}</td>
      <td class="mono">${s.cv_rmse.toFixed(3)}</td>
      <td><div style="width:90px;height:6px;background:var(--surface-3);border-radius:3px;overflow:hidden"><div style="width:${(s.cv_r2 * 100).toFixed(0)}%;height:100%;background:var(--lime)"></div></div></td>
    </tr>
  `).join('');

  const o = DATA.outliers;
  document.getElementById('outlier-box').innerHTML = `
    <div class="trio-box"><span>Quartile Spread (Q1 · Med · Q3)</span><strong style="font-size:15px">${o.q1.toFixed(3)} · ${o.median.toFixed(3)} · ${o.q3.toFixed(3)}</strong></div>
    <div class="trio-box"><span>Tukey IQR Upper Fence (1.5×IQR)</span><strong style="color:var(--amber)">${o.iqr_upper_fence.toFixed(3)} <span style="font-size:12px;color:var(--text-2)">(${o.iqr_flagged_count} flagged)</span></strong></div>
    <div class="trio-box"><span>3σ Z-Score Extreme Cutoff</span><strong style="color:var(--coral)">${o.z_upper_cutoff.toFixed(3)} <span style="font-size:12px;color:var(--text-2)">(${o.z_flagged_count} elite outliers)</span></strong></div>
  `;
}

function renderAuditCharts() {
  const folds = DATA.benchmarks.ridge.fold_r2;
  const ctx1 = document.getElementById('chart-cv').getContext('2d');
  if (charts.cv) charts.cv.destroy();
  charts.cv = new Chart(ctx1, {
    type: 'bar',
    data: {
      labels: folds.map((_, i) => 'Fold ' + (i + 1)),
      datasets: [{
        label: 'Fold R²',
        data: folds,
        backgroundColor: cssVar('--lime'),
        borderRadius: 6,
        barThickness: 32
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { min: 0.78, max: 0.94, grid: { color: cssVar('--border') }, ticks: { color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 } } },
        x: { grid: { display: false }, ticks: { color: cssVar('--text'), font: { family: 'JetBrains Mono', size: 11 } } }
      }
    }
  });

  const sw = DATA.alpha_sweep;
  const ctx2 = document.getElementById('chart-alpha').getContext('2d');
  if (charts.alpha) charts.alpha.destroy();
  charts.alpha = new Chart(ctx2, {
    type: 'line',
    data: {
      labels: sw.map(d => 'α=' + d.alpha),
      datasets: [
        { label: 'CV R²', data: sw.map(d => d.cv_r2), borderColor: cssVar('--lime'), backgroundColor: cssVar('--lime-dim'), tension: 0.3, yAxisID: 'y', pointRadius: 4 },
        { label: 'CV RMSE', data: sw.map(d => d.cv_rmse), borderColor: cssVar('--cyan'), backgroundColor: cssVar('--cyan-dim'), tension: 0.3, yAxisID: 'y1', pointRadius: 4 }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { color: cssVar('--text-2'), font: { family: 'JetBrains Mono', size: 10 }, boxWidth: 10 } } },
      scales: {
        x: { grid: { display: false }, ticks: { color: cssVar('--text'), font: { family: 'JetBrains Mono', size: 11 } } },
        y: { position: 'left', grid: { color: cssVar('--border') }, ticks: { color: cssVar('--lime'), font: { family: 'JetBrains Mono', size: 10 } } },
        y1: { position: 'right', grid: { display: false }, ticks: { color: cssVar('--cyan'), font: { family: 'JetBrains Mono', size: 10 } } }
      }
    }
  });
}

// ===== VIEW 4: WHAT-IF SIMULATOR + NEAREST TWINS =====
const SIM_PRESETS = {
  striker: { xg: 0.68, xag: 0.16, sot: 1.85, prgc: 2.3, prgp: 2.2, age: 25, kp: 1.1, def: 0.8, cmp: 75.5 },
  creator: { xg: 0.28, xag: 0.42, sot: 1.05, prgc: 3.6, prgp: 7.4, age: 24, kp: 2.9, def: 1.6, cmp: 83.5 },
  b2b: { xg: 0.16, xag: 0.18, sot: 0.65, prgc: 2.4, prgp: 5.8, age: 25, kp: 1.4, def: 3.4, cmp: 85.0 },
  cb: { xg: 0.06, xag: 0.04, sot: 0.20, prgc: 1.1, prgp: 4.5, age: 26, kp: 0.4, def: 3.5, cmp: 89.5 },
  avg: null
};

function buildSliders() {
  const wrap = document.getElementById('slider-grid');
  wrap.innerHTML = FEAT_SPEC.map(f => {
    const defVal = Number(FEAT_STATS[f.key].mean.toFixed(f.step >= 1 ? 0 : 2));
    return `
      <div class="slider-item">
        <div class="slider-top">
          <label for="sim-${f.key}">${f.label}</label>
          <output id="out-${f.key}">${defVal}</output>
        </div>
        <input type="range" id="sim-${f.key}" min="${f.min}" max="${f.max}" step="${f.step}" value="${defVal}" oninput="runSimulator()" />
      </div>`;
  }).join('');
}

function applyPreset(name) {
  const p = SIM_PRESETS[name];
  FEAT_SPEC.forEach(f => {
    const el = document.getElementById('sim-' + f.key);
    el.value = p ? p[f.key] : Number(FEAT_STATS[f.key].mean.toFixed(f.step >= 1 ? 0 : 2));
  });
  runSimulator();
}

function runSimulator() {
  const vec = {};
  let pred = MEAN_GA;
  FEAT_SPEC.forEach(f => {
    const v = parseFloat(document.getElementById('sim-' + f.key).value);
    vec[f.key] = v;
    document.getElementById('out-' + f.key).textContent = f.key === 'cmp' ? v.toFixed(1) + '%' : (f.step >= 1 ? v.toFixed(0) : v.toFixed(2));
    const st = FEAT_STATS[f.key];
    pred += st.beta * ((v - st.mean) / st.std);
  });
  pred = Math.max(0, pred);

  // Update SVG Semicircular Gauge (arc length = pi * 110 ≈ 345.6)
  const ratio = Math.min(1, pred / 1.25);
  const arc = document.getElementById('gauge-arc');
  arc.setAttribute('stroke-dashoffset', (345.6 * (1 - ratio)).toFixed(1));
  const col = pred >= 0.80 ? cssVar('--lime') : pred >= 0.45 ? cssVar('--cyan') : pred >= 0.25 ? cssVar('--amber') : cssVar('--coral');
  arc.setAttribute('stroke', col);
  document.getElementById('gauge-val').textContent = pred.toFixed(2);

  // Percentile across all 2,349 players
  let below = 0;
  for (let i = 0; i < ALL_GA_SORTED.length; i++) if (ALL_GA_SORTED[i] <= pred) below++;
  const pct = Math.max(1, Math.min(99, Math.round((below / ALL_GA_SORTED.length) * 100)));
  document.getElementById('gauge-pct').textContent = `${pct}th Percentile · Europe Top-5`;

  const tier = pred >= 0.85 ? 'WORLD-CLASS' : pred >= 0.60 ? 'UCL STARTER' : pred >= 0.38 ? 'TOP-5 REGULAR' : pred >= 0.20 ? 'ROTATION / DEEP' : 'DEFENSIVE ANCHOR';
  document.getElementById('sim-tier').textContent = tier;

  // Live Nearest Real-World Twins (Standardized Euclidean across 9 features)
  const scored = PLAYERS.map(p => {
    let d2 = 0;
    for (let i = 0; i < FEAT_SPEC.length; i++) {
      const k = FEAT_SPEC[i].key;
      const z = (p[k] - vec[k]) / FEAT_STATS[k].std;
      d2 += z * z;
    }
    return { p, dist: Math.sqrt(d2) };
  }).sort((a, b) => a.dist - b.dist).slice(0, 3);

  document.getElementById('twin-list').innerHTML = scored.map(item => {
    const simPct = Math.max(40, Math.min(99, Math.round(100 * Math.exp(-item.dist / 5.5))));
    const p = item.p;
    return `
      <div class="twin-row" onclick="openPlayerDossier('${p.id}')">
        <div>
          <div style="font-weight:700;font-size:13.5px">${p.n} <span class="mono" style="font-size:10.5px;color:var(--text-3)">· ${p.p} · ${p.age}y</span></div>
          <div style="font-size:11.5px;color:var(--text-2)">${p.s} · ${p.l}</div>
        </div>
        <div class="mono" style="text-align:right;font-size:12px">
          <div>G+A ${p.ga.toFixed(2)}</div>
          <div style="font-size:10px;color:var(--text-3)">xG ${p.xg.toFixed(2)}</div>
        </div>
        <span class="tag lime">${simPct}% MATCH</span>
      </div>`;
  }).join('');
}

// ===== VIEW 5: SHORTLIST TABLE & CSV =====
let currentShortlist = [];

function setShortlistPreset(preset, btn) {
  slPreset = preset;
  document.querySelectorAll('#shortlist-presets button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  renderShortlist();
}

function sortShortlist(key) {
  if (slSortKey === key) slSortDir *= -1;
  else { slSortKey = key; slSortDir = (key === 'n' || key === 's' || key === 'l' || key === 'p') ? 1 : -1; }
  renderShortlist();
}

function renderShortlist() {
  const q = document.getElementById('sl-search').value.trim().toLowerCase();
  const pos = document.getElementById('sl-pos').value;

  let list = PLAYERS.filter(p => {
    if (pos !== 'ALL' && p.p !== pos) return false;
    if (q && !p.n.toLowerCase().includes(q) && !p.s.toLowerCase().includes(q) && !p.l.toLowerCase().includes(q)) return false;
    if (slPreset === 'gems') return p.min >= 900 && p.xg >= 0.22 && p.res <= -0.05;
    if (slPreset === 'clinical') return p.min >= 900 && p.res >= 0.12;
    if (slPreset === 'u21') return p.age <= 21 && p.min >= 600;
    if (slPreset === 'creators') return p.xag >= 0.25 && p.min >= 800;
    if (slPreset === 'outliers') return Boolean(p.iqr);
    return true;
  });

  list.sort((a, b) => {
    const va = a[slSortKey], vb = b[slSortKey];
    if (typeof va === 'string') return va.localeCompare(vb) * slSortDir;
    return (va - vb) * slSortDir;
  });
  currentShortlist = list;
  const shown = list.slice(0, 120);
  document.getElementById('sl-count').textContent = `Showing ${shown.length} of ${list.length.toLocaleString()} matching players · Click any row to open Dossier`;

  document.getElementById('sl-tbody').innerHTML = shown.map(p => {
    const w = Math.min(50, Math.abs(p.res) * 130);
    const barStyle = p.res >= 0
      ? `left:50%;width:${w}%;background:var(--lime)`
      : `left:${50 - w}%;width:${w}%;background:var(--coral)`;
    return `
      <tr onclick="openPlayerDossier('${p.id}')">
        <td style="font-weight:600">${p.n}</td>
        <td style="color:var(--text-2)">${p.s}</td>
        <td style="color:var(--text-3)">${p.l}</td>
        <td><span class="tag">${p.p}</span></td>
        <td class="mono">${p.age}</td>
        <td class="mono">${p.min.toLocaleString()}</td>
        <td class="mono" style="font-weight:600">${p.ga.toFixed(2)}</td>
        <td class="mono" style="color:var(--cyan)">${p.pred.toFixed(2)}</td>
        <td>
          <span class="res-cell">
            <span class="res-track"><span class="res-mid"></span><span class="res-fill" style="${barStyle}"></span></span>
            <span style="color:${p.res >= 0 ? 'var(--lime)' : 'var(--coral)'}">${p.res >= 0 ? '+' : ''}${p.res.toFixed(2)}</span>
          </span>
        </td>
        <td class="mono">${p.xg.toFixed(2)}</td>
        <td class="mono">${p.xag.toFixed(2)}</td>
        <td class="mono">${p.prgp.toFixed(1)}</td>
      </tr>`;
  }).join('');
}

function exportCSV() {
  const headers = ['Player','Club','League','Pos','Age','Minutes','GA_per90','Pred_GA_per90','Residual','xG_per90','xAG_per90','PrgP_per90','Archetype'];
  const rows = currentShortlist.map(p => [
    `"${p.n.replace(/"/g, '""')}"`, `"${p.s.replace(/"/g, '""')}"`, `"${p.l}"`, p.p, p.age, p.min,
    p.ga.toFixed(3), p.pred.toFixed(3), p.res.toFixed(3), p.xg.toFixed(3), p.xag.toFixed(3), p.prgp.toFixed(2), `"${p.arch}"`
  ].join(','));
  const blob = new Blob([[headers.join(','), ...rows].join('\n')], { type: 'text/csv' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `pitch_intel_${slPreset}_shortlist.csv`;
  a.click();
}

// ===== GLOBAL COMMAND PALETTE (⌘K) =====
function openCmd() {
  document.getElementById('cmd-backdrop').classList.add('open');
  const inp = document.getElementById('cmd-input');
  inp.value = '';
  inp.focus();
  renderCmdResults();
}
function closeCmd() {
  document.getElementById('cmd-backdrop').classList.remove('open');
}
function renderCmdResults() {
  const q = document.getElementById('cmd-input').value.trim().toLowerCase();
  const matches = q
    ? PLAYERS.filter(p => p.n.toLowerCase().includes(q) || p.s.toLowerCase().includes(q) || p.l.toLowerCase().includes(q)).slice(0, 12)
    : [...PLAYERS].sort((a, b) => b.ga - a.ga).slice(0, 8);
  document.getElementById('cmd-results').innerHTML = matches.map(p => `
    <div class="cmd-item" onclick="closeCmd();openPlayerDossier('${p.id}')">
      <div>
        <div style="font-weight:600;font-size:13.5px">${p.n} <span class="tag" style="margin-left:6px">${p.p}</span></div>
        <div style="font-size:11.5px;color:var(--text-2)">${p.s} · ${p.l} · Age ${p.age}</div>
      </div>
      <div class="mono" style="font-size:12px;text-align:right">
        <span style="color:var(--lime)">${p.ga.toFixed(2)} G+A</span>
        <div style="font-size:10px;color:var(--text-3)">Pred ${p.pred.toFixed(2)}</div>
      </div>
    </div>
  `).join('') || `<div style="padding:18px;text-align:center;color:var(--text-3);font-size:12.5px">No matching players found.</div>`;
}

document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    openCmd();
  } else if (e.key === 'Escape') {
    closeCmd();
  }
});

// ===== BOOTSTRAP =====
renderPitch();
renderStudioChart();
renderFunnel();
renderGems('under');
populateScoutControls();
renderAuditStatic();
buildSliders();
</script>
</body>
</html>
"""

ROOT_REDIRECT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url=dashboard/index.html" />
  <title>PITCH//INTEL — Football Performance Analytics</title>
</head>
<body>
  <p>Redirecting to <a href="dashboard/index.html">PITCH//INTEL Dashboard</a>…</p>
</body>
</html>
"""


def main() -> None:
    if not DATA_JSON.exists():
        raise FileNotFoundError(f"Missing dataset payload: {DATA_JSON}")
    raw_json = DATA_JSON.read_text(encoding="utf-8")
    # Validate JSON integrity before embedding
    parsed = json.loads(raw_json)
    compiled = DASHBOARD_TEMPLATE.replace("__DASHBOARD_DATA__", raw_json)
    OUT_HTML.write_text(compiled, encoding="utf-8")
    ROOT_INDEX.write_text(ROOT_REDIRECT_HTML, encoding="utf-8")
    print(
        f"Built {OUT_HTML.name} ({OUT_HTML.stat().st_size:,} bytes) for "
        f"{len(parsed['players']):,} players + root {ROOT_INDEX.name}"
    )


if __name__ == "__main__":
    main()
