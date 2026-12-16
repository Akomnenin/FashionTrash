#!/usr/bin/env python3
"""Cross-platform detached launcher for Model Quota Orb."""

import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
WIDGET_SCRIPT = SCRIPT_DIR / "quota_widget.py"


def resolve_gui_python() -> str:
    if sys.platform == "win32":
        sibling = Path(sys.executable).with_name("pythonw.exe")
        if sibling.exists():
            return str(sibling)
        found = shutil.which("pythonw")
        if found:
            return found
    return sys.executable


def main():
    py = resolve_gui_python()
    kwargs = {"cwd": str(SCRIPT_DIR)}
    if sys.platform == "win32":
        kwargs["creationflags"] = (
            getattr(subprocess, "DETACHED_PROCESS", 0)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
    else:
        kwargs["start_new_session"] = True
        kwargs["stdout"] = subprocess.DEVNULL
        kwargs["stderr"] = subprocess.DEVNULL

    subprocess.Popen([py, str(WIDGET_SCRIPT)], **kwargs)
    print(f"Launched Model Quota Orb using {py}")


if __name__ == "__main__":
    main()
