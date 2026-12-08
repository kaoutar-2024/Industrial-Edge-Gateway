<h1 align="center">Industrial Edge Gateway</h1>
<p align="center"><strong>Reliable industrial telemetry with offline buffering</strong></p>
<p align="center">C++17 · Modbus TCP · MQTT · SQLite</p>
<p align="center"><a href="https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions/runs/48156296457"><img alt="Verified workflow" src="https://img.shields.io/badge/verified%20workflow-passed-brightgreen"></a> <a href="https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions"><img alt="CI" src="https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions/workflows/checks.yml/badge.svg"></a> <img alt="Scope" src="https://img.shields.io/badge/scope-software%20prototype-blue"></p>

## Highlights

- Virtual PLC acquisition and JSON telemetry
- SQLite store-and-forward with MQTT QoS 1
- Streamlit queue monitor
- Automated broker outage and recovery test

## Visual overview

![Architecture](docs/architecture.svg)

![Illustrative animation](docs/demo-cycle.svg)

[Verified test results](https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions/runs/48156296457) · [Demo export workflow](https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions/runs/48157174796) · [Validation scope and limitations](docs/validation.md)

The demo export workflow passed and its artifact is available: **[Download demonstration archive (GIF / MP4)](https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions/runs/48157174796/artifacts/16214920844)**. GitHub sign-in may be required. This archive expires on March 8, 2027; rerun the workflow to regenerate it. These are generated simulations, not recordings of a physical installation.

## Generated demonstration

![Illustrative gateway outage and recovery](docs/media/demo.gif)

[View MP4 demonstration](docs/media/demo.mp4)

This animation uses illustrative queue values; measured integration results are documented separately in the linked successful workflow.

## Project details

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

Software simulation on a local computer. No Siemens PLC or ARM64 hardware deployment has been verified. The virtual integration test passed in GitHub Actions.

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

The automated outage and recovery scenario passed in GitHub Actions. Queue capacity, retry backoff, duplicate handling and secure transport remain limitations. Use only the isolated local simulation.

## Automated checks

[View GitHub Actions runs](https://github.com/kaoutar-2024/Industrial-Edge-Gateway/actions). The workflow performs selected prototype checks; a successful run does not establish full runtime integration or hardware validation.

## Animated concept demonstration

![Concept demonstration](docs/demo-cycle.svg)

This animation explains the intended workflow; it is not a runtime recording. Some viewers may display a static frame.

## Actual browser capture

![Running local simulation interface](docs/media/gateway-ui.png)

Captured automatically in Chromium during the local software integration lab.
