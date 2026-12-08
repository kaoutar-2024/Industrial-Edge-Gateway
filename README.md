# Industrial Edge Gateway

A small industrial telemetry gateway built around a simulated PLC. The goal is to separate field acquisition from upstream messaging and retain measurements locally when the broker is unavailable.

## Architecture
```mermaid
flowchart LR
 PLC[Python Modbus simulator] -->|TCP 1502| G[C++17 gateway]
 G --> Q[(SQLite queue)]
 Q -->|MQTT 1883| B[Mosquitto]
 B --> S[Subscriber]
```

The simulator exposes temperature and pressure registers scaled by ten. The gateway polls them, converts the values into JSON and stores each message in SQLite before attempting publication.

## Repository layout
```
src/main.cpp       Gateway
simulator.py       Virtual PLC
CMakeLists.txt     Build configuration
requirements.txt  Simulator dependencies
```

## Run on Ubuntu or WSL2
```bash
sudo apt update
sudo apt install build-essential cmake pkg-config libmodbus-dev libmosquitto-dev libsqlite3-dev mosquitto mosquitto-clients python3-venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cmake -S . -B build
cmake --build build
```

Start the simulator with `python simulator.py`. In separate terminals, start a local broker (if not already running), run `mosquitto_sub -h localhost -t lab/telemetry -v`, and launch `./build/gateway`.

## Validation plan

Check that register changes appear in the subscriber. Stop the broker and inspect the SQLite queue, then restart it and observe publication. The current prototype uses QoS 0 and does not guarantee acknowledged delivery; backlog draining and error handling need improvement.

## Scope

Software simulation on a local computer. No Siemens PLC or ARM64 hardware deployment has been verified. Integration tests are pending.
