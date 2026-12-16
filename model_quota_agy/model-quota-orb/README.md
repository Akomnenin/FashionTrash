# Model Quota Orb

<p align="center">
  <a href="../README.md">English</a> ·
  <a href="../README.zh-CN.md">简体中文</a> ·
  <a href="../README.ja.md">日本語</a> ·
  <a href="../README.ko.md">한국어</a>
</p>

An always-on-top desktop floating dual-ring orb widget packaged as an **Antigravity** plugin. Park it in any screen corner (such as the bottom-left of Antigravity) to glance at your remaining **5-hour** and **weekly** model quotas without switching tabs.

## Features

- **4× Anti-Aliased Dual-Ring Orb**: Outer ring = 5-hour remaining quota (green `≥50%`, amber `20–49%`, red `<20%`); inner ring = weekly remaining quota.
- **Hover Tooltip**: Shows exact 1-decimal remaining `%` and live 1-second local reset countdowns.
- **Click-to-Expand Panel**: Left-click opens all model groups with progress bars, pinned-group switcher, manual refresh, and configurable auto-refresh (`Off / 2m / 5m / 10m`, default `5m`).
- **Official Data Source Only**: Calls `agy usage --json` locally; zero undocumented API probing or external transmission.

## Prerequisites

1. **Python 3.10+** with `tkinter` and `Pillow`:
   ```bash
   pip install -r scripts/requirements.txt
   ```
2. **Antigravity CLI (`agy` v1.5.22+)** installed and signed in (`agy usage --json` works in your terminal).

## Installation

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

Or download `model-quota-orb-v1.0.0.zip` from [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases), install `Pillow`, and extract into `~/.gemini/config/plugins/` (or run `python scripts/launch_widget.py` directly).

## Verify Before Installing

```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-orb --strict
```
