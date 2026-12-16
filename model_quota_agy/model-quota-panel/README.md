# Model Quota Panel

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="../README.zh-CN.md">简体中文</a> ·
  <a href="../README.ja.md">日本語</a> ·
  <a href="../README.ko.md">한국어</a>
</p>

A lightweight MCP App plugin for **Google Antigravity** that displays remaining **5-hour** and **weekly** model quotas and live reset countdowns directly inside the Antigravity UI (Right Side Pane `+` tab & Left Sidebar).

## Features

- **Native UI integration**: Opens from the side pane `+` menu (`aux_pane`) or left sidebar (`global`), automatically syncing light/dark theme variables.
- **Zero `npm install`**: Pre-bundled single-file Node.js MCP server (`scripts/server.cjs`) + self-contained HTML UI (`dist/app.html`).
- **Official data source only**: Calls `agy usage --json` locally. No undocumented API probing or credential scraping.
- **Live local countdowns**: Reset timers tick every second locally with zero extra requests; auto-refresh defaults to a gentle 5-minute interval.

## Prerequisites

1. **Node.js 18+** on `PATH`.
2. **Antigravity CLI (`agy` v1.5.22+)** installed and signed in (`agy usage --json` works in your terminal).

## Installation

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel
```

Or download `model-quota-panel-v1.0.0.zip` from [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) and extract into `~/.gemini/config/plugins/` (Windows: `%USERPROFILE%\.gemini\config\plugins\`).

## Verify Before Installing

```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-panel --strict
```
