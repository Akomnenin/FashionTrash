#!/usr/bin/env python3
"""Cross-platform stop helper for Model Quota Orb."""

import os
import signal
import subprocess
import sys
from pathlib import Path

PID_FILE = Path.home() / ".gemini" / "antigravity" / "plugin_data" / "model-quota-orb" / "widget.pid"


def main():
    if not PID_FILE.exists():
        print("Model Quota Orb is not running (PID file not found).")
        return
    raw = PID_FILE.read_text(encoding="utf-8").strip()
    if raw.isdigit():
        pid = int(raw)
        try:
            if sys.platform == "win32":
                subprocess.run(
                    ["taskkill", "/PID", str(pid), "/F"],
                    capture_output=True,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
            else:
                os.kill(pid, signal.SIGTERM)
            print(f"Stopped Model Quota Orb (PID {pid}).")
        except Exception as exc:
            print(f"Unable to stop PID {pid}: {exc}")
    try:
        PID_FILE.unlink()
    except Exception:
        pass


if __name__ == "__main__":
    main()
