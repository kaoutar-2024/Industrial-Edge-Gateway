"""Run only in a disposable local lab with ports 1502 and 1883 free."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
processes = []
def start(args, cwd):
    p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    processes.append(p)
    return p
def wait_for(predicate, timeout=35):
    deadline = time.monotonic()+timeout
    while time.monotonic()<deadline:
        if predicate():
            return
        time.sleep(.25)
    raise AssertionError("Timed out waiting for expected state")
def count(folder):
    try:
        with sqlite3.connect(folder/"queue.db") as db:
            return db.execute("SELECT COUNT(*) FROM queue").fetchone()[0]
    except sqlite3.Error:
        return -1
with tempfile.TemporaryDirectory() as directory:
    folder=Path(directory)
    try:
        start([sys.executable,str(root/"simulator.py")],folder)
        start([str(root/"build/gateway")],folder)
        wait_for(lambda: count(folder)>=3)
        print("Offline buffering verified")
        broker=start(["mosquitto","-p","1883"],folder)
        time.sleep(1)
        subscriber=subprocess.Popen(["mosquitto_sub","-h","127.0.0.1","-t","lab/telemetry","-C","1","-W","20"],stdout=subprocess.PIPE,text=True)
        processes.append(subscriber)
        output,_=subscriber.communicate(timeout=25)
        assert subscriber.returncode==0
        payload=json.loads(output)
        assert "temperature" in payload and "pressure" in payload
        wait_for(lambda: count(folder)==0)
        print("MQTT delivery and backlog drain verified")
    finally:
        for p in reversed(processes):
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=5)
                except subprocess.TimeoutExpired: p.kill(); p.wait()
