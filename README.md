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

Check that register changes appear in the subscriber. Stop the broker and inspect the SQLite queue, then restart it and observe publication. The updated prototype requests QoS 1 and removes a queued message only after its publish callback. It attempts to drain up to 20 messages per cycle. Duplicate delivery remains possible; this is not exactly-once delivery.

## Scope

Software simulation on a local computer. No Siemens PLC or ARM64 hardware deployment has been verified. Integration tests are pending.

## Gateway architecture

![Gateway architecture](docs/architecture.svg)

## Queue monitor

In the activated Python environment, install and start the local monitor from the same working directory as the gateway:

```bash
pip install -r requirements-monitor.txt
streamlit run monitor.py
```

## Outage demonstration

1. Start the PLC simulator, broker, subscriber and gateway.
2. Observe incoming JSON messages.
3. Stop the local test broker and observe the pending queue count increasing.
4. Restart the broker and subscriber. Observe acknowledged messages and the pending count decreasing.

Expected behavior is documented, not measured. The gateway has not yet been compiled or integration-tested here. Queue capacity, retry backoff, duplicate handling and secure transport remain limitations. Use only the isolated local simulation.

## Automated checks

[View GitHub Actions runs](https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions). The workflow performs selected prototype checks; a successful run does not establish full runtime integration or hardware validation.

## Animated concept demonstration

![Concept demonstration](docs/demo-cycle.svg)

This animation explains the intended workflow; it is not a runtime recording. Some viewers may display a static frame.
