# Model Quota Panel

A lightweight MCP App plugin for Antigravity that displays your remaining model quotas (5-hour and weekly limits) and live reset countdowns directly inside the Antigravity UI.

## Features

- **Native Antigravity UI integration**:
  - **Side Pane (`aux_pane`)**: Open from the `+` menu in the right auxiliary pane to keep quota status docked alongside your conversation.
  - **Sidebar (`global`)**: Open as a full-page dashboard from the left sidebar.
  - Automatic light/dark host theme synchronization.
- **Official data source only**: Reads quota strictly from the documented Antigravity CLI command `agy usage --json`. No undocumented local RPC probing or credential scraping.
- **Live local countdowns**: Reset timers tick every second locally in the UI with zero extra network calls.
- **Gentle refresh controls**: Manual **Refresh** button plus configurable low-frequency auto-refresh (`Off` / `2m` / `5m` / `10m`, default `5m`) with a 15-second server-side debounce cache.

## Prerequisites

1. **Node.js 18+** available on your system `PATH` (pre-bundled single-file MCP server — no `npm install` required).
2. **Antigravity CLI (`agy` v1.5.22+)** installed and signed in with your account (`agy usage --json` works in your terminal).
   - Note: `agy usage` is unavailable when signed in with a raw Gemini API key; it applies to account-based plans.
   - Local stdio MCP plugin (not supported on Remote Agents cloud sessions).

## Installation

### From GitHub
```bash
agy plugin install https://github.com/Akomnenin/FashionTrash/tree/main/plugins/model-quota-panel
```

### From a local clone
```bash
agy plugin install ./plugins/model-quota-panel
```

## Privacy & Security

- Runs 100% locally on your machine.
- Does not store, log, or transmit your account credentials or usage data to any third-party server.
- Only invokes `agy usage --json` locally and renders the returned quota percentages and reset timestamps.
