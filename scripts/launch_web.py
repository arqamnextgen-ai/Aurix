"""AURIX Unified Web Portal & Mission Control Launcher.

Boots:
  1. AURIX FastAPI Telemetry & Core Engine Bridge (http://localhost:8000)
  2. AURIX React + TypeScript Editorial Luxury Web Interface (http://localhost:5173)
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
import webbrowser

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    frontend_dir = os.path.join(root_dir, "frontend")

    print("=" * 80)
    print("AURIX PLANETARY OPERATING INTELLIGENCE — LAUNCHING WEB PORTAL")
    print("=" * 80)
    print("\n[1/2] Starting AURIX FastAPI Telemetry Bridge on http://localhost:8000 ...")

    # Start FastAPI daemon
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "aurix.server:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
        cwd=root_dir,
    )

    print("[2/2] Starting AURIX React + TypeScript Frontend on http://localhost:5173 ...")

    # Start Vite dev server
    frontend_proc = subprocess.Popen(
        ["npm.cmd" if sys.platform == "win32" else "npm", "run", "dev", "--", "--host", "127.0.0.1", "--port", "5173"],
        cwd=frontend_dir,
    )

    time.sleep(3)
    target_url = "http://localhost:5173"
    print(f"\n[OK] Web Portal is LIVE at: {target_url}")
    print("[*] Opening in your default browser...")
    webbrowser.open(target_url)

    print("\nPress Ctrl+C to terminate both servers.")
    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("\n[*] Shutting down AURIX Web Portal servers...")
        backend_proc.terminate()
        frontend_proc.terminate()
        print("[OK] Stopped.")

if __name__ == "__main__":
    main()
