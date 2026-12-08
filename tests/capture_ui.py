"""Capture the actual local gateway monitor during a simulated broker outage."""
import subprocess
import sys
import sqlite3
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
processes = []
try:
    for command in ([sys.executable, "simulator.py"], ["build/gateway"], [sys.executable, "-m", "streamlit", "run", "monitor.py", "--server.headless", "true", "--server.port", "8501"]):
        processes.append(subprocess.Popen(command, cwd=root))
    for _ in range(60):
        try:
            with sqlite3.connect(root/"queue.db") as db:
                if db.execute("SELECT COUNT(*) FROM queue").fetchone()[0] >= 3:
                    break
        except sqlite3.Error:
            pass
        time.sleep(1)
    else:
        raise RuntimeError("Gateway did not buffer telemetry")
    (root/"results").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width":1440,"height":1000})
        page.goto("http://127.0.0.1:8501")
        page.get_by_text("Pending messages", exact=True).wait_for(timeout=60000)
        page.screenshot(path=str(root/"results/gateway-ui.png"), full_page=True)
        browser.close()
finally:
    for process in reversed(processes):
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
