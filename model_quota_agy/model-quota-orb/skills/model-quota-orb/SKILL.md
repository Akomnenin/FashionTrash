---
name: model-quota-orb
description: Launch, stop, or troubleshoot the always-on-top desktop Model Quota Orb widget that displays live 5-hour and weekly model quotas from the official agy CLI. Use when the user asks to start, restart, stop, or configure the floating quota orb widget.
---

# Model Quota Orb

This skill manages the standalone desktop floating dual-ring orb widget bundled with the `model-quota-orb` plugin.

## Prerequisites Check

Before launching for the first time, verify:
1. Python 3.10+ with `tkinter` and `Pillow` (`python -c "import tkinter, PIL"`). If `Pillow` is missing, install it from `scripts/requirements.txt` (`pip install -r <plugin-root>/scripts/requirements.txt`).
2. Antigravity CLI (`agy` v1.5.22+) is installed and signed in (`agy usage --json` returns `SUCCESS`).

## Launch the Floating Orb

Run the cross-platform launcher script located in the plugin's `scripts/` directory (two levels up from this `SKILL.md` file):

```bash
python <plugin-root>/scripts/launch_widget.py
```

On Windows, the launcher automatically prefers `pythonw.exe` when available so no console window flashes. If the agent runs inside a managed command environment that terminates detached children when a shell exits, launch `<plugin-root>/scripts/quota_widget.py` directly as a background daemon process instead.

## Stop the Floating Orb

Users can right-click the orb and choose **Exit**, or you can stop it via:

```bash
python <plugin-root>/scripts/stop_widget.py
```

## Self-Test (Non-Interactive)

To verify `agy usage --json` parsing and orb rendering without opening a persistent window:

```bash
python <plugin-root>/scripts/quota_widget.py --test-render
```
