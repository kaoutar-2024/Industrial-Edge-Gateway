# Industrial Edge Gateway

Academic prototype for industrial telemetry acquisition using a simulated Modbus TCP device, a C++ gateway, SQLite buffering and MQTT.

```mermaid
flowchart LR
 A[Simulated PLC] -->|Modbus TCP| B[C++ gateway]
 B --> C[(SQLite queue)]
 C -->|MQTT| D[Broker]
```

Development status: initial design. Hardware deployment and integration tests are not yet completed.
