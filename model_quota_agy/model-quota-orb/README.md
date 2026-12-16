# Model Quota Orb

A lightweight, always-on-top desktop floating orb widget packaged as an Antigravity plugin. Park it at the bottom-left corner of your screen (or anywhere you like) to monitor your remaining 5-hour and weekly model quotas at a glance without switching tabs.

## Features

- **Dual-Ring Graphical Orb (4× supersampled anti-aliased)**:
  - **Outer ring**: 5-hour remaining quota (green `≥50%`, amber `20–49%`, red `<20%`).
  - **Inner ring**: Weekly remaining quota.
  - **Draggable**: Drag anywhere with the left mouse button; position and preferences persist locally.
- **Hover Tooltip**: Hover over the orb to see exact 1-decimal percentages and live 1-second local reset countdowns.
- **Click-to-Expand Dashboard**: Left-click the orb to open the full multi-model panel showing all model groups, per-bucket progress bars, manual refresh, configurable auto-refresh (`Off` / `2m` / `5m` / `10m`, default `5m`), and one-click switching of which model group is pinned to the orb.
- **Official Data Source Only**: Calls `agy usage --json` directly with zero undocumented internal RPC probing or credential scraping.

## Prerequisites

1. **Python 3.10+** with `tkinter` (bundled with standard Windows/macOS Python) and `Pillow`:
   ```bash
   pip install -r scripts/requirements.txt
   ```
2. **Antigravity CLI (`agy` v1.5.22+)** installed and signed in (`agy usage --json` works in your terminal).
3. **Desktop OS** (optimized for Windows High-DPI; works on macOS/Linux desktop sessions).

## Installation

### From GitHub
```bash
agy plugin install https://github.com/Akomnenin/FashionTrash/tree/main/plugins/model-quota-orb
```

### Usage
Once installed, either ask Antigravity directly:
- *"Launch the floating Model Quota Orb widget on my desktop"*
- *"Stop the running Model Quota Orb desktop widget"*

Or run the launcher script directly:
```bash
python scripts/launch_widget.py
```

## Privacy & Security

- Runs 100% locally on your machine.
- Stores only window coordinates, pinned model group name, and refresh interval in `~/.gemini/antigravity/plugin_data/model-quota-orb/widget_state.json`.
- Never stores, logs, or transmits credentials or quota history outside your computer.
